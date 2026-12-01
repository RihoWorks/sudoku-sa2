"""Negative controls: the standard-library verifier must reject altered certificate packages.

Each package is copied to a temporary folder, changed in one place, and verified again. Three
outcomes: VALID (accepted), INVALID (the verifier raised ValueError, i.e. rejected the package) and
ERROR (any other exception: a verifier bug). The unaltered copy must be VALID and every altered copy
INVALID; an ERROR is a failure even though nothing was accepted. Standard library only.
"""

from fractions import Fraction
import json
from pathlib import Path
import shutil
import sys
import tempfile
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))  # works under python -I
from verify_adaptive_certificate import verify  # noqa: E402


def bump_dual(proof):
    row, value = proof["dual"][0]
    proof["dual"][0] = [row, str(Fraction(value) + Fraction(1, 1000))]


def drop_dual_row(proof):
    proof["dual"].pop(len(proof["dual"]) // 2)


def swap_solution(proof):
    digits = list(proof["solution"])
    first, second = swap_cells(proof["givens"], digits)
    digits[first], digits[second] = digits[second], digits[first]
    proof["solution"] = "".join(digits)


def zero_wrong_objective(proof):
    proof["objective"][proof["objective"].index(-1)] = 0


def bump_strong_dual(proof):
    row, value = proof["strong_dual"][0]
    proof["strong_dual"][0] = [row, str(Fraction(value) + 1)]


def drop_conditional_dual(proof):
    next(step["dual"] for batch in proof["conditional_passes"] for step in batch if step["dual"]).pop()


def flip_matrix_entry(folder, proof):
    path = folder / proof["matrix"]
    lines = path.read_text(encoding="ascii").splitlines()
    for index, line in enumerate(lines[2:], start=2):
        if int(line.split()[1]) > len(proof["projection_columns"]):
            break
    else:
        index = 2 if len(lines) > 2 else 1
    first, second, value = lines[index].split()
    lines[index] = f"{first} {second} {-int(value) if index > 1 else int(value) + 1}"
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")


# Malformed input (external audit, 2026-12-01): these crashed with KeyError, ZeroDivisionError and
# TypeError before the verifier validated the package schema.
def unsorted_pair(proof):
    proof["pair_columns"][0] = proof["pair_columns"][0][::-1]


def missing_pair_column(proof):
    proof["pair_columns"].pop()


def unsafe_matrix_name(proof):
    proof["matrix"] = "matrix\0.mtx"


def zero_denominator_dual(proof):
    proof["strong_dual"][0][1] = "1/0"


def float_anchor(proof):
    row = next(r for r in proof["rows"] if r[0] is not None)
    row[0] = row[0] + 0.5


def missing_field(proof):
    del proof["rhs"]


SCHEMA_TAMPERS = (unsorted_pair, missing_pair_column, unsafe_matrix_name,
                  zero_denominator_dual, float_anchor, missing_field)
JSON_TAMPERS = (bump_dual, drop_dual_row, swap_solution, zero_wrong_objective, bump_strong_dual,
                drop_conditional_dual) + SCHEMA_TAMPERS


# ---------- format 2 (COUNT) packages ----------

def first_check(proof, kind):
    return next((c for c in proof["checks"] if c.get("kind") == kind), None)


def bump_check_dual(proof):
    check = max(proof["checks"], key=lambda c: len(c["dual"]))
    row, value = check["dual"][0]
    check["dual"][0] = [row, str(Fraction(value) + Fraction(1, 1000))]


def raise_check_bound(proof):
    first_check(proof, "facet")["beta"] += 1


def drop_solution(proof):
    proof["solutions"].pop()


def repeat_solution(proof):
    proof["solutions"][-1] = proof["solutions"][0]


def swap_count_solution(proof):
    digits = list(proof["solutions"][0])
    first, second = swap_cells(proof["givens"], digits)
    digits[first], digits[second] = digits[second], digits[first]
    proof["solutions"][0] = "".join(digits)


def drop_support_check(proof):
    proof["checks"].remove(first_check(proof, "support"))


def drop_facet_check(proof):
    proof["checks"].remove(first_check(proof, "facet"))


def drop_affine_side(proof):
    proof["checks"].remove(first_check(proof, "affine_max"))


def swap_cells(givens, digits):
    open_cells = [cell for cell, symbol in enumerate(givens) if symbol == "."]
    if not open_cells:
        return None
    first, *rest = open_cells
    return next(((first, other) for other in rest if digits[first] != digits[other]), None)


def applicable(name, proof):
    """A tamper needs the part it changes; otherwise it is reported as not applicable."""
    if name == "drop_support_check":
        support = first_check(proof, "support")
        return support is not None and bool(support["cost"])
    if name in ("drop_facet_check", "raise_check_bound"):
        return first_check(proof, "facet") is not None
    if name == "drop_affine_side":
        return first_check(proof, "affine_max") is not None
    if name in ("drop_solution", "repeat_solution"):
        return len(proof["solutions"]) > 1
    if name == "drop_conditional_dual":
        return any(step["dual"] for batch in proof["conditional_passes"] for step in batch)
    if name in ("unsorted_pair", "missing_pair_column"):
        return bool(proof["pair_columns"])
    if name in ("bump_strong_dual", "zero_denominator_dual"):
        return bool(proof["strong_dual"])
    if name == "float_anchor":
        return any(r[0] is not None for r in proof["rows"])
    if name in ("bump_dual", "drop_dual_row"):
        return bool(proof["dual"])
    if name == "bump_check_dual":
        return any(check["dual"] for check in proof["checks"])
    if name == "zero_wrong_objective":
        return -1 in proof["objective"]
    if name in ("swap_solution", "swap_count_solution"):
        solution = proof["solution"] if name == "swap_solution" else proof["solutions"][0]
        return swap_cells(proof["givens"], solution) is not None
    return True


COUNT_TAMPERS = (bump_check_dual, raise_check_bound, drop_solution, repeat_solution, swap_count_solution,
                 drop_support_check, drop_facet_check, drop_affine_side, bump_strong_dual,
                 drop_conditional_dual) + SCHEMA_TAMPERS


def run(package):
    original = json.loads(package.read_text(encoding="utf-8"))
    files = [package.name, original["matrix"], original["base_matrix"]]
    outcomes = {}
    tampers = COUNT_TAMPERS if original["format_version"] == 2 else JSON_TAMPERS
    for name in ("unchanged",) + tuple(t.__name__ for t in tampers) + ("flip_matrix_entry", "missing_matrix_file"):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for item in files:
                shutil.copy(package.with_name(item), folder / item)
            proof = json.loads(json.dumps(original))
            if name not in ("unchanged", "flip_matrix_entry", "missing_matrix_file") and not applicable(name, proof):
                outcomes[name] = "not applicable"
                continue
            if name == "flip_matrix_entry":
                flip_matrix_entry(folder, proof)
            elif name == "missing_matrix_file":
                (folder / proof["matrix"]).unlink()
            elif name != "unchanged":
                globals()[name](proof)
            (folder / package.name).write_text(json.dumps(proof), encoding="utf-8")
            try:
                verify(folder / package.name)
                outcomes[name] = "VALID"
            except ValueError as error:
                outcomes[name] = f"INVALID: {error}"
            except Exception:  # a verifier bug, never counted as a rejection
                outcomes[name] = "ERROR: " + traceback.format_exc().strip().splitlines()[-1]
    ok = outcomes["unchanged"] == "VALID" and all(v.startswith(("INVALID", "not applicable"))
                                                  for k, v in outcomes.items() if k != "unchanged")
    return ok, outcomes


def main():
    packages = [Path(arg) for arg in sys.argv[1:]] or sorted((Path(__file__).resolve().parents[1] / "certificates").glob("*certificate.json"))
    failures = 0
    for package in packages:
        ok, outcomes = run(package)
        failures += not ok
        print(f"{package.name}: {'PASS' if ok else 'FAIL'}")
        for name, outcome in outcomes.items():
            print(f"  {name}: {outcome}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
