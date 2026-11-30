"""Exploratory follow-up of step 32 (not pre-registered): low-variance coverage of each 128-anchor set.

For every (board, ordering) of lp_ordering_diagnostic_solve.json: how many of the board's 40
lowest-variance candidates (same 128 base-model points) the first 128 anchors contain, next to
whether the set was sufficient.
"""

from sudoku_lp.paths import artifact
import json
from random import Random

import numpy as np

from lp_ordering_diagnostic import BOARDS, SIZE, base_points, board_rows, orderings
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT


def main():
    solve = {(r["line"], r["ordering"]): r for r in
             json.loads(artifact("lp_ordering_diagnostic_solve.json").read_text(encoding="utf-8"))["results"]}
    out = []
    for board in BOARDS:
        rows, _ = board_rows(board)
        points = base_points(rows)
        variance = points.var(axis=0)
        low = set(np.argsort(variance)[:40].tolist())
        for name, order in orderings(rows, points).items():
            hits = len(low & set(order[:SIZE]))
            out.append({"line": board, "ordering": name, "lowest40_included": hits,
                        "sufficient": solve[(board, name)]["sufficient"]})
            print(board, name, hits, solve[(board, name)]["sufficient"], flush=True)
    ok = [r["lowest40_included"] for r in out if r["sufficient"]]
    bad = [r["lowest40_included"] for r in out if not r["sufficient"]]
    summary = {"sufficient_mean": float(np.mean(ok)), "insufficient_mean": float(np.mean(bad)),
               "insufficient_without_variance": [r for r in out if not r["sufficient"] and r["ordering"] != "variance"]}
    print(summary)
    artifact("lp_ordering_lowvar_check.json").write_text(json.dumps({"note": __doc__.strip(), "sets": out,
                                                                    "summary": summary}, indent=1) + "\n",
                                                        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
