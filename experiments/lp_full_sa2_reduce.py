"""Exact stage for full-lift zeros whose dual did not rationalize (step 27a, amendment 1).

Added after the first two full-lift boards (#177, #196) reached numerical wrong mass about -1e-9
but neither the direct rationalization nor the l1 recovery of the 54 000-row dual gave an exact
certificate. Every adaptive model is a subset of the full lift, so an exact zero on any subset is
an exact proof for the board. From the saved full-lift dual, take the anchors of the rows with
|dual| > 1e-7, assemble all product rows of those anchors, solve that smaller uniqueness LP with
HiGHS simplex, and rationalize, check, package and verify its dual as in steps 25-26.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

from sudoku_lp.analyze_adaptive_structure import verify_and_select  # noqa: E402
from sudoku_lp.diagnose_adaptive_duals import recover  # noqa: E402
from sudoku_lp.export_adaptive_certificate import export  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_benchmark_external import exact_zero_dual  # noqa: E402
from sudoku_lp.lp_experiment import TOLERANCE  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402
from lp_full_sa2_check import PACKAGE_DIR, records  # noqa: E402
from verifier.verify_adaptive_certificate import verify  # noqa: E402

THRESHOLD = 1e-7
WORKERS = 11


def job(number):
    started = perf_counter()
    out = {"line": number}
    try:
        record = records()[number]
        rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        solution = decode(record["solution"])
        full_keys = keys_for(rows, range(len(rows.candidates)))
        saved = np.load(PACKAGE_DIR / f"forum1106_{number}_full_solve.npz")
        active = np.flatnonzero(np.abs(saved["dual"]) > THRESHOLD)
        anchors = sorted({full_keys[r][0] for r in active if full_keys[r][0] is not None})
        keys = keys_for(rows, anchors)
        model = rows.assemble(keys)
        matrix, rhs, pairs = model
        cost = exact_feasible(rows, model, solution)
        out.update(active_full_rows=len(active), anchors=len(anchors), rows=matrix.shape[0], pair_variables=len(pairs))
        result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs-ds")
        out.update(status=int(result.status), wrong_mass=None if result.fun is None else float(-result.fun))
        if not result.success or -result.fun > TOLERANCE:
            return {**out, "exact_dual": False, "seconds": perf_counter() - started}
        certificate, method = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost), "rationalized_highs_dual"
        if certificate is None:
            x = (cost[:len(rows.candidates)] == 0).astype(int)
            rank_one = np.concatenate((x, [x[a] * x[b] for a, b in pairs]))
            diagnostic = recover(matrix, rhs, cost, result.eqlin.marginals, rank_one)
            for attempt in ("l1_recovery", "l1_with_known_tight_columns"):
                found = diagnostic.get(attempt, {}).get("exact_certificate")
                if certificate is None and found:
                    certificate, method = found, attempt
        if certificate is None:
            return {**out, "exact_dual": False, "seconds": perf_counter() - started}
        support = verify_and_select(rows, keys, certificate, solution)
        labels = [candidate_label(*rows.candidates[a]) for a in anchors]
        stem = f"forum1106_{number}_fullsupport"
        source = {"givens": record["givens"],
                  "lift": {"domains_after_certified_zeros": record["domains_after_certified_zeros"]}}
        export(source, labels, record["solution"], certificate, folder=PACKAGE_DIR,
               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
               base_name=f"{stem}_base_matrix.mtx")
        verify(PACKAGE_DIR / f"{stem}_certificate.json")
        out.update(exact_dual=True, method=method, nonzero_dual_rows=len(certificate),
                   verified_support_rows=len(support), package=f"{stem}_certificate.json")
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    return {**out, "seconds": perf_counter() - started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=artifact, default=artifact("lp_full_sa2_check.json"))
    parser.add_argument("--output", type=artifact, required=True)
    parser.add_argument("--boards", type=int, nargs="*")
    args = parser.parse_args()
    if args.boards:
        todo = args.boards
    else:
        full = json.loads(args.source.read_text(encoding="utf-8"))["results"]
        todo = [r["line"] for r in full if r.get("exact_dual") is False and r.get("wrong_mass", 1) <= 1e-6]
    partial = args.output.with_suffix(".jsonl")
    done = [json.loads(x) for x in partial.read_text(encoding="utf-8").splitlines()] if partial.exists() else []
    finished = {r["line"] for r in done}
    results = list(done)
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(job, n) for n in todo if n not in finished]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            summary = item.get("error") or (item.get("anchors"), item.get("exact_dual"), round(item["seconds"]))
            print(f"#{item['line']}: {summary}", file=sys.stderr, flush=True)
    results.sort(key=lambda r: r["line"])
    args.output.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
