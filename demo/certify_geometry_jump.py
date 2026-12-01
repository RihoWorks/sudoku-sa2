"""Certify the jump from 19 to 20 anchors in the measured Tdoku #1 ordering."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sudoku_lp.export_adaptive_certificate import write_matrix
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible, exact_zero_dual
from verifier.verify_adaptive_certificate import check_preprocessing, verify

CERTS = ROOT / "certificates"
ORIGINAL = CERTS / "adaptive_certificate.json"
PREFIX = CERTS / "geometry_20_certificate.json"
WITNESS = ROOT / "demo/geometry-jump.js"


def prefix(rows, original, count):
    groups = {g: i for i, g in enumerate(rows.original_groups)}
    original_rows = original["rows"]
    anchors = list(dict.fromkeys(a for a, _ in original_rows if a is not None))
    selected = set(anchors[:count])
    subset = [(a, g) for a, g in original_rows if a is None or a in selected]
    return subset, rows.assemble([(a, groups[g]) for a, g in subset])


def check_witness(matrix, rhs, cost, entries):
    point = {i: Fraction(value) for i, value in entries}
    assert len(point) == len(entries) and all(0 <= i < matrix.shape[1] and x > 0 for i, x in point.items())
    coordinate = matrix.tocoo()
    sums = [0] * len(rhs)
    for row, col, coefficient in zip(coordinate.row, coordinate.col, coordinate.data, strict=True):
        sums[row] += int(coefficient) * point.get(col, 0)
    assert sums == rhs.tolist()
    mass = -sum(int(cost[i]) * x for i, x in point.items())
    assert mass > 0
    return mass


def minimize(model, cost):
    matrix, rhs, _ = model
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs-ipm", options={"time_limit": 60})
    if not result.success:
        raise RuntimeError(result.message)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    original = json.loads(ORIGINAL.read_bytes())
    domains, _, _ = check_preprocessing(original, CERTS / original["base_matrix"])
    rows = Rows.from_domains(domains)
    solution = [int(ch) - 1 for ch in original["solution"]]
    selected, model = prefix(rows, original, 20)
    matrix, rhs, pairs = model
    cost = exact_feasible(rows, model, solution)
    if not args.verify_only:
        result = minimize(model, cost)
        dual = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost)
        if not dual:
            raise RuntimeError("Could not verify an exact 20-anchor dual")
        proof = dict(original, matrix="geometry_20_certificate.mtx", rows=selected,
                     rhs=rhs.tolist(), pair_columns=list(pairs), objective=cost.tolist(), dual=dual)
        write_matrix(PREFIX.with_name(proof["matrix"]), matrix)
        PREFIX.write_bytes((json.dumps(proof, separators=(",", ":")) + "\n").encode())
    verify(PREFIX)
    proof = json.loads(PREFIX.read_bytes())
    assert [list(pair) for pair in selected] == proof["rows"]
    assert proof["givens"] == original["givens"] and proof["solution"] == original["solution"]

    _, model19 = prefix(rows, original, 19)
    cost19 = exact_feasible(rows, model19, solution)
    declaration = "globalThis.SUDOKU_GEOMETRY_JUMP = "
    if args.verify_only:
        data = json.loads(WITNESS.read_text(encoding="utf-8").strip().removeprefix(declaration).removesuffix(";"))
    else:
        result = minimize(model19, cost19)
        entries = [[i, str(Fraction(float(x)).limit_denominator(10000))] for i, x in enumerate(result.x) if x > 1e-8]
        mass = check_witness(*model19[:2], cost19, entries)
        data = {"firstExact": 20, "certificate": PREFIX.name, "wrongMass": str(mass), "witness19": entries}
        WITNESS.write_bytes((declaration + json.dumps(data, separators=(",", ":")) + ";\n").encode())
    assert data["firstExact"] == 20 and data["certificate"] == PREFIX.name
    assert check_witness(*model19[:2], cost19, data["witness19"]) == Fraction(data["wrongMass"])
    print("19-anchor exact wrong mass:", data["wrongMass"], "· 20-anchor exact zero", flush=True)


if __name__ == "__main__":
    main()
