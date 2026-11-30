"""Exact uniqueness proofs from the full degree-2 lift on the 22 unproved budget boards (step 29).

Pre-registered before the full run (step 29 of RESEARCH_LOG.md). Step 27a found numerical wrong mass
<= 1e-7 in the full lift on all 22 boards but no exact dual: the duals are dense, so rounding broke
the column conditions. Prototype on board #196 (the only board tried before this commit):
  - strict-slack dual LP (lp_strict_dual.py): max delta s.t. A_T'y = c_T, A_N'y + delta <= c_N,
    |y| <= 1e4, delta <= 1; HiGHS IPM with crossover 2 700 s, without crossover 775 s; min slack
    1.0 and 9.6, equality residual 4e-7 and 5e-11;
  - exact step: round to 1/2^32, restore A_T'y = c_T on 1 711 rows by exact elimination (1.8 s);
  - the certificate passed verify_and_select and the standard-library verifier (python -I -S).

Per board: full lift, support T of the lifted solution, strict-slack dual by IPM without crossover
(time limit 3600 s; an iterate returned at the time limit is still tried), exact certificate,
verify_and_select, package, standard-library verifier. 11 workers, JSONL per board.
H1: all 22 boards get an exact certificate that the standard-library verifier accepts.
A board whose strict-slack LP gives delta <= 1e-9 is reported as "no strict dual": by strict
complementarity this means the lifted solution is not the unique optimum of the full lift, i.e. a
counterexample candidate, which would then need an exact primal point.
[Correction after the Codex review, 2026-11-29: that inference is wrong for a box-limited y. The
script now escalates the box (1e4, 1e6, 1e8, lp_strict_dual.strict_slack_dual_robust) and reports a
remaining zero as inconclusive_at_bound; a counterexample needs an exact primal point.]

Amendment 1 (after 11 of 22 boards: 8 exact proofs, 3 time limits with equality residual ~5e4):
"no strict dual" is reported only for a converged LP (status Optimal); a time-limit iterate is
inconclusive (the first run's JSONL flags those 3 boards wrongly and is corrected in the analysis).
Boards that hit the time limit are rerun afterwards with --workers 3 --time-limit 10800 into a
separate output file; nothing else changes.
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

from sudoku_lp.analyze_adaptive_structure import verify_and_select  # noqa: E402
from sudoku_lp.export_adaptive_certificate import export  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402
from lp_full_sa2_check import PACKAGE_DIR, boards, records  # noqa: E402
from sudoku_lp.lp_strict_dual import exact_certificate, solution_support, strict_slack_dual_robust  # noqa: E402
from verifier.verify_adaptive_certificate import verify  # noqa: E402

TIME_LIMIT = 3600
WORKERS = 11


def job(number, time_limit=TIME_LIMIT):
    started = perf_counter()
    out = {"line": number}
    try:
        record = records()[number]
        rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        solution = decode(record["solution"])
        keys = keys_for(rows, range(len(rows.candidates)))
        matrix, rhs, pairs = rows.assemble(keys)
        cost = exact_feasible(rows, (matrix, rhs, pairs), solution)
        support = solution_support(cost, pairs, len(rows.candidates))
        if (matrix @ support != rhs).any():
            raise RuntimeError("Lifted solution is not feasible")
        out.update(rows=matrix.shape[0], columns=matrix.shape[1], tight_columns=int(support.sum()))
        t = perf_counter()
        y, info = strict_slack_dual_robust(matrix, cost, support, time_limit=time_limit)
        out.update(slack_lp=info, slack_lp_seconds=perf_counter() - t)
        if y is None or info["delta"] <= 1e-9:
            # Only a converged LP says anything about uniqueness; a time-limit iterate is inconclusive.
            # A box-limited strict-slack LP never proves non-uniqueness: report it as inconclusive.
            return {**out, "exact_dual": False, "inconclusive_at_bound": info.get("bound"),
                    "seconds": perf_counter() - started}
        t = perf_counter()
        certificate, diagnostics = exact_certificate(matrix, cost, support, y)
        out.update(exact_step=diagnostics, exact_seconds=perf_counter() - t)
        if certificate is None:
            return {**out, "exact_dual": False, "seconds": perf_counter() - started}
        verify_and_select(rows, keys, certificate, solution)
        labels = [candidate_label(*c) for c in rows.candidates]
        stem = f"forum1106_{number}_fullstrict"
        source = {"givens": record["givens"],
                  "lift": {"domains_after_certified_zeros": record["domains_after_certified_zeros"]}}
        export(source, labels, record["solution"], certificate, folder=PACKAGE_DIR,
               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
               base_name=f"{stem}_base_matrix.mtx")
        verify(PACKAGE_DIR / f"{stem}_certificate.json")
        out.update(exact_dual=True, package=f"{stem}_certificate.json", nonzero_dual_rows=len(certificate))
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    return {**out, "seconds": perf_counter() - started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    parser.add_argument("--boards", type=int, nargs="*")
    parser.add_argument("--workers", type=int, default=WORKERS)
    parser.add_argument("--time-limit", type=float, default=TIME_LIMIT)
    args = parser.parse_args()
    todo = args.boards or boards()
    partial = args.output.with_suffix(".jsonl")
    key, complete = lambda r: r["line"], lambda r: "error" not in r and (r.get("exact_dual") or r.get("slack_lp", {}).get("status") == "Optimal")
    done, finished = resume_load(partial, key, complete)  # unfinished jobs are run again
    results = list(done)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(job, n, args.time_limit) for n in todo if n not in finished]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            summary = item.get("error") or (item.get("exact_dual"), item.get("slack_lp", {}).get("delta"),
                                            round(item["seconds"]))
            print(f"#{item['line']}: {summary}", file=sys.stderr, flush=True)
    results = resume_latest(results, key)
    results.sort(key=lambda r: r["line"])
    args.output.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
