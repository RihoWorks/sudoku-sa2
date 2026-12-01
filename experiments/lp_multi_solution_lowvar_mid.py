"""Step 41e: lowvar_mid versus var_low on all 17 multi-solution boards.

Pre-registered before any result of this script was seen (step 41e of RESEARCH_LOG.md).

Steps 39 and 41 counted the solutions of 17 multi-solution boards with the var_low anchor order.
Step 40b made lowvar_mid the default order for unique boards (24 vs 12 of 48 proved at 64 anchors).
In step 41d lowvar_mid reached the hull of #219-59 at 64 anchors (var_low never did), and in that
step's smoke test #284-4 at 64 (var_low: 96). These two boards are therefore already known; the
other 15 have never been run with lowvar_mid.

Method: for every board, the step 41d pipeline (lp_219_diagnosis.part_c): preprocessing,
lowvar_mid order from the 128 base points, sizes 64, 96, 128, 192, all; 16 integer Gaussian sample
LPs per size (stop at the first fractional vertex); hull checks with the duplicate-vertex rule of
41a; solver as in step 39 (IPM with crossover, dual-simplex fallback 3600 s); 5 h board budget;
export of a format 2 package (42a exporter, lifted support with interior-point fallback) to
certificates/forum_sample/count/<board>_lowvar_mid_count_*; standard-library verifier (42b).
5 workers, boards with the largest var_low size first.

Baseline (var_low, fixed now from the committed results): the size at which the numerical hull was
reached in step 39 (results/step39/lp_multi_solution.json) or step 41a (339-62, 257-68):
  96: 187-64, nasty-7, 218-41, 284-4, 311-56;  128: 101-20, 97-37, 318-34, 284-45, 318-54;
  192: 343-42, 197-0, 343-68, 371-28, 257-68, 339-62;  never: 219-59 (ranked above every size).

Hypotheses:
  H1 (primary): lowvar_mid reaches the hull at a smaller size than var_low on more boards than the
      reverse; one-sided sign test over the 17 boards (ties dropped), p < 0.05. Also reported on
      the 15 boards not seen before.
  H2: every board gets a count equal to the reference count, verified by the standalone verifier,
      within the budget.
  H3 (never expected, checked): no verified count differs from the reference count.
  Descriptive: board times against steps 39/41a (those ran with 5 and 3 workers under other load,
  so times are only indicative); hull dimension (a property of S, so it must equal var_low's);
  interior-support checks; LP counts.
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
from math import comb  # noqa: E402
from pathlib import Path  # noqa: E402
import sys  # noqa: E402

import export_count_certificates as export  # noqa: E402
from lp_219_diagnosis import part_c, safe  # noqa: E402
import lp_multi_solution as ms  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

BASELINE = {
    "forum1106_187_minus_64": 96, "nasty_minus_top_left_7": 96, "forum1106_218_minus_41": 96,
    "forum1106_284_minus_4": 96, "forum1106_311_minus_56": 96,
    "forum1106_101_minus_20": 128, "forum1106_97_minus_37": 128, "forum1106_318_minus_34": 128,
    "forum1106_284_minus_45": 128, "forum1106_318_minus_54": 128,
    "forum1106_343_minus_42": 192, "forum1106_197_minus_0": 192, "forum1106_343_minus_68": 192,
    "forum1106_371_minus_28": 192, "forum1106_257_minus_68": 192, "forum1106_339_minus_62": 192,
    "forum1106_219_minus_59": None,  # never reached: ranked above every size
}
SEEN = {"forum1106_219_minus_59", "forum1106_284_minus_4"}
BUDGET = 5 * 3600
WORKERS = 5
OUTPUT = step_dir(41) / "lp_multi_solution_lowvar_mid.json"


def rank(size):
    return float("inf") if size is None else size


def sign_test(results, boards):
    better = worse = 0
    for board in boards:
        r = results.get(board)
        size = r.get("anchors") if r and r.get("outcome", "").endswith("verified") else None
        a, b = rank(size), rank(BASELINE[board])
        better += a < b
        worse += a > b
    n = better + worse
    p = sum(comb(n, i) for i in range(better, n + 1)) / 2 ** n if n else 1.0
    return {"boards": len(boards), "lowvar_mid_smaller": better, "var_low_smaller": worse, "ties": len(boards) - n,
            "p_one_sided": p}


def job(board):
    return safe(part_c, board, BUDGET, export.FOLDER, f"{board}_lowvar_mid_count") | {"board": board}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="print the tasks and the baseline, run nothing")
    args = parser.parse_args()
    boards = dict(ms.boards())
    if set(boards) != set(BASELINE):
        raise SystemExit(f"Board list differs from the baseline: {sorted(set(boards) ^ set(BASELINE))}")
    tasks = sorted(BASELINE, key=lambda b: -rank(BASELINE[b]))
    if args.list:
        for board in tasks:
            print(board, BASELINE[board])
        return
    partial = OUTPUT.with_suffix(".jsonl")
    progress = OUTPUT.with_name(OUTPUT.stem + "_progress.log")
    key = lambda r: r["board"]  # noqa: E731
    _, done = resume_load(partial, key, lambda r: "error" not in r)
    todo = [b for b in tasks if b not in done]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        futures = [pool.submit(job, b) for b in todo]
        for count, future in enumerate(as_completed(futures), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            log.write(f"{count}/{len(todo)} {item['board']} {item.get('outcome', item.get('error'))} "
                      f"anchors={item.get('anchors')} var_low={BASELINE[item['board']]} "
                      f"count={item.get('count')} ref={item.get('reference_count')} {item.get('seconds', 0):.0f}s\n")
            log.flush()
    results = {r["board"]: r for r in resume_latest(resume_load(partial, key, lambda r: True)[0], key)}
    verified = [b for b, r in results.items() if r.get("outcome", "").endswith("verified")]
    wrong = [b for b in verified if results[b]["count"] != results[b].get("reference_count")]
    report = {
        "H1_all": sign_test(results, list(BASELINE)),
        "H1_unseen": sign_test(results, [b for b in BASELINE if b not in SEEN]),
        "verified": len(verified), "verified_with_reference_count": len(verified) - len(wrong), "wrong": wrong,
        "results": list(results.values()),
    }
    report["verdict"] = {"H1": report["H1_all"]["p_one_sided"] < 0.05,
                         "H2": report["verified_with_reference_count"] == len(BASELINE), "H3": not wrong}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
