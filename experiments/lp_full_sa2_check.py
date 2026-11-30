"""Full degree-2 lift on every budget board that no lookahead variant has proved (step 27a).

Pre-registered before the full run (step 27 of RESEARCH_LOG.md); one smoke run on board #103
measured the model (54 060 x 25 759, built in 0.2 s) and the solvers (HiGHS IPM with crossover
373 s and wrong mass -1.2e-8; dual simplex hit 900 s), and nothing else was run.

Question: is the information for a uniqueness proof present at all (sufficiency), separately from
whether the lookahead search finds it (search)? The full lift uses every candidate as an anchor,
i.e. all product rows of steps 9-26, so a zero here bounds every adaptive model from below.
The known solution is used only as the objective of this diagnostic (maximum wrong mass).

Boards: the 30 step 16 budget boards minus the 8 with exact proofs (33, 62, 88 from steps 24-25;
219, 239, 274, 311, 343 from step 26) = 22 boards, including #371 (zero wrong mass, no exact dual).
Per board: assemble the full lift, solve with HiGHS IPM + crossover (time limit 3600 s), and
  - wrong mass <= 1e-6: rationalize the dual (l1 recovery of step 10 as fallback), check it with
    exact fractions, package it and check the package with the standard-library verifier;
  - wrong mass > 1e-6: counterexample candidate; the primal point is stored for an exact follow-up.
H1: every one of the 22 boards has numerical maximum wrong mass <= 1e-6 in the full lift.
H2: every board of H1 yields an exact rational dual that the standard-library verifier accepts.
Jobs run in 11 single-threaded processes; each finished board is appended to a JSONL file.
"""

from sudoku_lp.paths import FORUM_PACKAGES, artifact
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
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, exact_feasible  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402
from verifier.verify_adaptive_certificate import verify  # noqa: E402

PROVED = (33, 62, 88, 219, 239, 274, 311, 343)
ZERO = 1e-6
TIME_LIMIT = 3600
WORKERS = 11
PACKAGE_DIR = FORUM_PACKAGES


def records():
    return {r["number"]: r for r in map(json.loads, artifact("lp_forum_sweep.jsonl").read_text().splitlines())}


def boards():
    chosen = sorted(n for n, r in records().items() if r["outcome"] == "unresolved_budget" and n not in PROVED)
    if len(chosen) != 22:
        raise RuntimeError(f"Expected 22 boards, found {len(chosen)}")
    return chosen


def job(number):
    started = perf_counter()
    record = records()[number]
    out = {"line": number}
    try:
        rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        solution = decode(record["solution"])
        keys = keys_for(rows, range(len(rows.candidates)))
        model = rows.assemble(keys)
        matrix, rhs, pairs = model
        cost = exact_feasible(rows, model, solution)
        out.update(candidates=len(rows.candidates), rows=matrix.shape[0], columns=matrix.shape[1],
                   pair_variables=len(pairs))
        t = perf_counter()
        result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs-ipm", options={"time_limit": TIME_LIMIT})
        out.update(status=int(result.status), message=result.message, lp_seconds=perf_counter() - t,
                   iterations=int(getattr(result, "nit", 0) or 0))
        if result.status != 0:
            return {**out, "seconds": perf_counter() - started}
        wrong = float(-result.fun)
        out["wrong_mass"] = wrong
        # Keep the floating-point solve so the exact stage can be redone without re-solving.
        np.savez_compressed(PACKAGE_DIR / f"forum1106_{number}_full_solve.npz", x=result.x,
                            dual=result.eqlin.marginals)
        if wrong > ZERO:
            size = len(rows.candidates)
            out["counterexample_candidate"] = True
            out["point"] = [[i, float(v)] for i, v in enumerate(result.x[:size]) if v > 1e-9]
            return {**out, "seconds": perf_counter() - started}
        t = perf_counter()
        certificate, method = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost), "rationalized_highs_dual"
        if certificate is None:
            x = (cost[:len(rows.candidates)] == 0).astype(int)
            rank_one = np.concatenate((x, [x[a] * x[b] for a, b in pairs]))
            diagnostic = recover(matrix, rhs, cost, result.eqlin.marginals, rank_one)
            for attempt in ("l1_recovery", "l1_with_known_tight_columns"):
                found = diagnostic.get(attempt, {}).get("exact_certificate")
                if certificate is None and found:
                    certificate, method = found, attempt
        out["certificate_seconds"] = perf_counter() - t
        if certificate is None:
            return {**out, "exact_dual": False, "seconds": perf_counter() - started}
        support = verify_and_select(rows, keys, certificate, solution)
        labels = [candidate_label(*c) for c in rows.candidates]
        stem = f"forum1106_{number}_full"
        source = {"givens": record["givens"],
                  "lift": {"domains_after_certified_zeros": record["domains_after_certified_zeros"]}}
        export(source, labels, record["solution"], certificate, folder=PACKAGE_DIR,
               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
               base_name=f"{stem}_base_matrix.mtx")
        verify(PACKAGE_DIR / f"{stem}_certificate.json")
        out.update(exact_dual=True, method=method, nonzero_dual_rows=len(certificate),
                   verified_support_rows=len(support), package=f"{stem}_certificate.json",
                   support_anchors=len({keys[row][0] for row, _ in certificate if keys[row][0] is not None}))
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    return {**out, "seconds": perf_counter() - started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    PACKAGE_DIR.mkdir(exist_ok=True)
    partial = args.output.with_suffix(".jsonl")
    key, complete = lambda r: r["line"], lambda r: "error" not in r and r.get("status") == 0
    done, finished = resume_load(partial, key, complete)  # unfinished jobs are run again
    results = list(done)
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(job, n) for n in boards() if n not in finished]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            summary = item.get("error") or (item.get("wrong_mass"), item.get("exact_dual"), round(item["seconds"]))
            print(f"#{item['line']}: {summary}", file=sys.stderr, flush=True)
    results = resume_latest(results, key)
    results.sort(key=lambda r: r["line"])
    args.output.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
