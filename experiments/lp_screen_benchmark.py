"""Check that the zero-gain screen keeps step 14 choices and measure its speed-up over warm trials.

Pre-registered before the first full run (step 18 of RESEARCH_LOG.md), after the exploratory
profile in lp_lookahead_profile.json:

* H1 (identity): ``warm=True, screen=True`` selects the same anchor sequence and ends in the same
  outcome as the archived step 14 runs on all 30 main-set runs and on the three hard boards.
* H2 (speed): on the three hard boards the summed wall time of warm trials without the screen,
  re-run now in the same process and alternating board by board, is at least 1.5 times that of
  warm trials with the screen.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from lp_blind_lookahead_experiment import exploratory_boards, main_boards, run
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows
from lp_warm_benchmark import archived, trajectory


def screened_total(result):
    return sum(step.get("screened_zero", 0) for step in result["rounds"])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    main_archive = archived("lp_blind_lookahead_main.json")
    hard_archive = archived("lp_blind_lookahead_exploratory.json")
    report = {"main": [], "hard": []}
    for dataset, line, domains, reference in main_boards():
        rows = Rows.from_domains(domains)
        for seed in range(5):
            fast = run(rows, reference, "lookahead", seed, warm=True, screen=True)
            same = trajectory(fast) == trajectory(main_archive[dataset, line, seed])
            report["main"].append({"dataset": dataset, "line": line, "seed": seed, "identical": same,
                                   "seconds": fast["seconds"], "lp_solves": fast["lp_solves"],
                                   "screened": screened_total(fast)})
            print(f"main {dataset} #{line} seed {seed}: identical={same} {fast['seconds']:.1f}s", file=sys.stderr,
                  flush=True)
    for dataset, line, domains, reference in exploratory_boards():
        rows = Rows.from_domains(domains)
        warm = run(rows, reference, "lookahead", 0, warm=True)
        fast = run(rows, reference, "lookahead", 0, warm=True, screen=True)
        old = hard_archive[dataset, line, 0]
        entry = {"dataset": dataset, "line": line, "identical_to_archive": trajectory(fast) == trajectory(old),
                 "warm_identical_to_archive": trajectory(warm) == trajectory(old),
                 "warm_seconds": warm["seconds"], "screen_seconds": fast["seconds"],
                 "warm_lp_solves": warm["lp_solves"], "screen_lp_solves": fast["lp_solves"],
                 "screened": screened_total(fast)}
        report["hard"].append(entry)
        print(f"hard {dataset} #{line}: {entry}", file=sys.stderr, flush=True)
    warm_total = sum(e["warm_seconds"] for e in report["hard"])
    screen_total = sum(e["screen_seconds"] for e in report["hard"])
    report["summary"] = {
        "H1_all_identical": all(e["identical"] for e in report["main"]) and all(e["identical_to_archive"] for e in report["hard"]),
        "hard_warm_seconds": warm_total, "hard_screen_seconds": screen_total, "hard_speedup": warm_total / screen_total,
        "main_screen_seconds": sum(e["seconds"] for e in report["main"]),
    }
    report["summary"]["H2_speedup_at_least_1_5"] = report["summary"]["hard_speedup"] >= 1.5
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report["summary"], indent=1))


if __name__ == "__main__":
    main()
