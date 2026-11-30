"""Check that warm-started lookahead makes the same choices as step 14 and measure its speed.

Pre-registered before the first full run (step 17 of RESEARCH_LOG.md):

* H1 (identity): with ``warm=True`` the blind ``lookahead`` selects the same anchor sequence and ends
  in the same outcome as the archived step 14 runs on all 30 main-set runs (six boards, seeds 0-4)
  and on the three exploratory hard boards (seed 0).
* H2 (speed): on the three exploratory hard boards the summed wall time of the cold selector,
  re-run now in the same process and sequence, is at least twice that of the warm selector.
* Cold and warm runs alternate board by board in a single process with no other experiment running.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from lp_blind_lookahead_experiment import exploratory_boards, main_boards, run
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows


def trajectory(result):
    return [step.get("added") for step in result["rounds"]], result["exact_dual"], result["solution_found"]


def archived(name):
    report = json.loads(artifact(name).read_text(encoding="utf-8"))
    return {(case["dataset"], case["line"], r["seed"]): r for case in report["cases"] for r in case["runs"]
            if r["selector"] == "lookahead"}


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
            warm = run(rows, reference, "lookahead", seed, warm=True)
            old = main_archive[dataset, line, seed]
            same = trajectory(warm) == trajectory(old)
            report["main"].append({"dataset": dataset, "line": line, "seed": seed, "identical": same,
                                   "anchors": warm["anchors"], "warm_seconds": warm["seconds"],
                                   "archived_cold_seconds": old["seconds"]})
            print(f"main {dataset} #{line} seed {seed}: identical={same} warm {warm['seconds']:.1f}s "
                  f"(archived cold {old['seconds']:.1f}s)", file=sys.stderr, flush=True)
    for dataset, line, domains, reference in exploratory_boards():
        rows = Rows.from_domains(domains)
        cold = run(rows, reference, "lookahead", 0)
        warm = run(rows, reference, "lookahead", 0, warm=True)
        old = hard_archive[dataset, line, 0]
        entry = {"dataset": dataset, "line": line, "identical_to_archive": trajectory(warm) == trajectory(old),
                 "cold_identical_to_archive": trajectory(cold) == trajectory(old), "anchors": warm["anchors"],
                 "cold_seconds": cold["seconds"], "warm_seconds": warm["seconds"],
                 "cold_lp_solves": cold["lp_solves"], "warm_lp_solves": warm["lp_solves"]}
        report["hard"].append(entry)
        print(f"hard {dataset} #{line}: {entry}", file=sys.stderr, flush=True)
    cold_total = sum(e["cold_seconds"] for e in report["hard"])
    warm_total = sum(e["warm_seconds"] for e in report["hard"])
    report["summary"] = {
        "H1_all_identical": all(e["identical"] for e in report["main"]) and all(e["identical_to_archive"] for e in report["hard"]),
        "hard_cold_seconds": cold_total, "hard_warm_seconds": warm_total, "hard_speedup": cold_total / warm_total,
        "main_warm_seconds": sum(e["warm_seconds"] for e in report["main"]),
        "main_archived_cold_seconds": sum(e["archived_cold_seconds"] for e in report["main"]),
    }
    report["summary"]["H2_speedup_at_least_2"] = report["summary"]["hard_speedup"] >= 2
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report["summary"], indent=1))


if __name__ == "__main__":
    main()
