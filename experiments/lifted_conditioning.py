"""Step 42c: move the conditional eliminations into the lifted LP (no integer rounding).

Pre-registered before any experiment package was built (step 42c of RESEARCH_LOG.md).

Background (external audit, 2026-12-01). A conditional pass proves x_t <= u < 1 on the base LP and
removes t because x_t is 0/1: a rounding step. The packages then build M on the reduced domains,
so the verifier checks "base LP + rounding + lifted LP => count", not that the lifted LP alone
decides. In full SA-2 the step is valid without rounding (conditioning lemma: if x_t > 0, the
vector y_{t,.}/x_t satisfies the base LP of the round with coordinate t equal to 1, contradicting
u < 1; the anchor rows of t over all groups are what make this work). This step makes that
argument part of the checked LP instead of a paper lemma.

Method (decided before the run):
  - Boards: every exported package with conditional eliminations (measured from the packages
    before this registration): the 5 format 1 packages in certificates/ (adaptive, geometry_20,
    three lookahead) and the 4 COUNT boards with eliminations, taken from their step 41e
    lowvar_mid packages (187-64, 218-41, 343-68, 97-37). The other 13 COUNT boards have no
    conditional eliminations: their packages already use no rounding.
  - Lifted package: domains = strong-propagation domains (strong dual unchanged, conditional
    passes empty); anchors = the package's anchors plus every conditional target, each with its
    anchor rows over all groups; checks = hull_checks (support and facets; COUNT(1) for the
    unique boards: one support check); exact duals as in the 42a exporter (strict-slack dual,
    lifted support, then interior-point support). Format 2, written to certificates/lifted/
    (format 1 boards) or certificates/forum_sample/count/ (COUNT boards), stem <name>_lifted.
  - The unchanged standard-library verifier (42b) checks every package; with empty conditional
    passes it builds M on the strong domains, so no rounding is used anywhere in the chain.
  - Control: the same without the target anchor rows (original anchors only, strong domains).
    A control package is written and verified only if every check gets an exact dual.
  - Negative controls: verifier/check_verifier_tamper.py on every lifted package.
  - 5 workers, one board per job (lifted, then control), incremental JSONL, per-job try/except.

Hypotheses:
  H1 (primary): all 9 boards get a lifted package that the verifier accepts with the reference
      count (1 for the format 1 boards).
  H2: every tamper of every lifted package is rejected and the unaltered copies pass.
  Descriptive (no direction registered): for which boards the control also succeeds, i.e. the
      target anchor rows were not needed; package sizes; times; interior-support checks.
"""

from sudoku_lp.paths import CERTIFICATES, ROOT, step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402

import export_count_certificates as export  # noqa: E402
import lp_multi_solution as ms  # noqa: E402
from sudoku_lp.export_adaptive_certificate import write_matrix  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import DIGITS, build_matrix, completions  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import candidate_list  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

COUNT = CERTIFICATES / "forum_sample" / "count"
SOURCES = {
    "adaptive": CERTIFICATES / "adaptive_certificate.json",
    "geometry_20": CERTIFICATES / "geometry_20_certificate.json",
    "lookahead_norvig_hardest_2": CERTIFICATES / "lookahead_norvig_hardest_2_certificate.json",
    "lookahead_norvig_hardest_6": CERTIFICATES / "lookahead_norvig_hardest_6_certificate.json",
    "lookahead_tdoku_1106_2": CERTIFICATES / "lookahead_tdoku_1106_2_certificate.json",
    "forum1106_187_minus_64": COUNT / "forum1106_187_minus_64_lowvar_mid_count_certificate.json",
    "forum1106_218_minus_41": COUNT / "forum1106_218_minus_41_lowvar_mid_count_certificate.json",
    "forum1106_343_minus_68": COUNT / "forum1106_343_minus_68_lowvar_mid_count_certificate.json",
    "forum1106_97_minus_37": COUNT / "forum1106_97_minus_37_lowvar_mid_count_certificate.json",
}
OUTPUT = step_dir(42) / "lifted_conditioning.json"
VERIFIER = ROOT / "verifier" / "verify_adaptive_certificate.py"
TAMPER = ROOT / "verifier" / "check_verifier_tamper.py"
WORKERS = 5


def run(script, package):
    started = perf_counter()
    done = subprocess.run([sys.executable, "-I", "-S", str(script), str(package)], capture_output=True, text=True)
    return {"returncode": done.returncode, "stdout": done.stdout.strip()[-2000:], "stderr": done.stderr.strip()[-2000:],
            "seconds": perf_counter() - started}


def build(source, strong, ordinary, anchors, solutions, folder, stem, record):
    """Lifted model on the strong domains with the given anchors; package written only if all duals exist."""
    rows = ms.Rows.from_domains(strong)
    index = {tuple(c): i for i, c in enumerate(rows.candidates)}
    keys = keys_for(rows, [index[a] for a in anchors])
    matrix, rhs, pairs = rows.assemble(keys)
    n = len(rows.candidates)
    S = []
    for text in solutions:
        digits = [int(c) - 1 for c in text]
        S.append(np.array([int(digits[cell] == digit) for cell, digit in rows.candidates]))
    checks, shape = ms.hull_checks(rows, S)
    record.update(shape, candidates=n, anchors=len(anchors), rows=int(matrix.shape[0]), columns=int(matrix.shape[1]),
                  checks=len(checks))
    group_row = next(i for i in range(matrix.shape[0]) if rhs[i] == 1)
    g_cols = matrix[group_row].indices
    exported, records = [], []
    for cost_c, beta, kind in checks:
        t = perf_counter()
        check_record = {"kind": kind}
        dual = export.check_dual(matrix, rhs, pairs, n, S, cost_c, beta, group_row, g_cols, check_record)
        check_record["seconds"] = perf_counter() - t
        check_record["exact"] = dual is not None
        records.append(check_record)
        if dual is not None:
            exported.append({"kind": kind, "beta": int(beta), "cost": [[j, int(v)] for j, v in enumerate(cost_c) if v],
                             "dual": [[r, str(v)] for r, v in sorted(dual.items())]})
    record["check_records"] = records
    record["interior_checks"] = sum(r.get("support") == "interior" for r in records)
    record["all_exact"] = len(exported) == len(checks)
    if not record["all_exact"]:
        return None
    folder.mkdir(parents=True, exist_ok=True)
    write_matrix(folder / f"{stem}_base_matrix.mtx", ordinary)
    write_matrix(folder / f"{stem}_certificate.mtx", matrix)
    package = {
        "format_version": 2, "claim": "count", "matrix": f"{stem}_certificate.mtx",
        "base_matrix": f"{stem}_base_matrix.mtx", "givens": source["givens"], "solutions": solutions,
        "strong_domains": source["strong_domains"], "strong_dual": source["strong_dual"], "conditional_passes": [],
        "projection_columns": rows.candidates, "pair_columns": list(pairs),
        "rows": [[anchor, rows.original_groups[group]] for anchor, group in keys], "rhs": rhs.tolist(),
        "checks": exported,
    }
    path = folder / f"{stem}_certificate.json"
    path.write_text(json.dumps(package, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    record["package"] = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)
    record["package_bytes"] = sum((folder / f).stat().st_size for f in (path.name, package["matrix"], package["base_matrix"]))
    return path


def job(name, source_path=None, folder=None, tamper=True):
    source_path = Path(source_path or SOURCES[name])
    folder = Path(folder) if folder else (COUNT if source_path.parent == COUNT else CERTIFICATES / "lifted")
    started = perf_counter()
    out = {"board": name, "source": source_path.relative_to(ROOT).as_posix() if source_path.is_relative_to(ROOT)
           else str(source_path)}
    try:
        raw = source_path.read_bytes()
        out["source_sha256"] = hashlib.sha256(raw).hexdigest()
        source_check = run(VERIFIER, source_path)
        out["source_verify"] = source_check
        if source_check["returncode"] != 0:
            raise RuntimeError(f"Source package did not verify: {source_check['stdout']}")
        source = json.loads(raw)
        solutions = source["solutions"] if source["format_version"] == 2 else [source["solution"]]
        givens = decode(source["givens"])
        initial = [{digit} if digit >= 0 else set(DIGITS) for digit in givens]
        ordinary, _ = build_matrix(candidate_list(initial))
        strong = [set(digits) for digits in source["strong_domains"]]
        targets = [tuple(step["candidate"]) for batch in source["conditional_passes"] for step in batch]
        columns = [tuple(c) for c in source["projection_columns"]]
        anchors = list(dict.fromkeys(columns[a] for a, _ in source["rows"] if a is not None))
        out.update(targets=[list(t) for t in targets], source_anchors=len(anchors), count=len(solutions),
                   reference_count=len(completions(decode(source["givens"]), limit=1000)))
        for variant, chosen in (("lifted", anchors + [t for t in targets if t not in anchors]), ("control", anchors)):
            record = out[variant] = {}
            t = perf_counter()
            stem = f"{name}_lifted" if variant == "lifted" else f"{name}_lifted_control"
            path = build(source, strong, ordinary, chosen, solutions, folder, stem, record)
            record["build_seconds"] = perf_counter() - t
            if path is not None:
                record["verify"] = run(VERIFIER, path)
                if variant == "lifted" and tamper:
                    record["tamper"] = run(TAMPER, path)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def accepted(record):
    return bool(record) and record.get("verify", {}).get("returncode") == 0


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", nargs=2, metavar=("PACKAGE", "FOLDER"),
                        help="run one source package into FOLDER (not an experiment board)")
    args = parser.parse_args()
    if args.smoke:
        record = job("smoke", args.smoke[0], args.smoke[1])
        print(json.dumps(record, indent=1))
        lifted = record.get("lifted", {})
        return int("error" in record or not accepted(lifted) or lifted.get("tamper", {}).get("returncode") != 0)
    partial = OUTPUT.with_suffix(".jsonl")
    progress = OUTPUT.with_name(OUTPUT.stem + "_progress.log")
    key = lambda r: r["board"]  # noqa: E731
    _, done = resume_load(partial, key, lambda r: "error" not in r)
    todo = [b for b in SOURCES if b not in done]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        futures = [pool.submit(job, b) for b in todo]
        for count, future in enumerate(as_completed(futures), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            lifted, control = item.get("lifted", {}), item.get("control", {})
            log.write(f"{count}/{len(todo)} {item['board']} {item.get('error', '')} targets={len(item.get('targets', []))} "
                      f"lifted={accepted(lifted)} tamper={lifted.get('tamper', {}).get('returncode')} "
                      f"control={accepted(control)} {item['seconds']:.0f}s\n")
            log.flush()
    results = resume_latest(resume_load(partial, key, lambda r: True)[0], key)
    h1 = [r["board"] for r in results if accepted(r.get("lifted")) and r["count"] == r.get("reference_count")]
    h2 = [r["board"] for r in results if r.get("lifted", {}).get("tamper", {}).get("returncode") == 0]
    report = {"boards": len(results), "H1_accepted": h1, "H2_tamper_pass": h2,
              "control_accepted": [r["board"] for r in results if accepted(r.get("control"))],
              "verdict": {"H1": len(h1) == len(SOURCES), "H2": len(h2) == len(SOURCES)}, "results": results}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
