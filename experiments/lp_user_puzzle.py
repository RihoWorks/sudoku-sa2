"""Run the step 34 pipeline on single puzzles given by the user (step 37).

"nasty": the "Nasty" Sudoku of Aragon Artacho, Borwein and Tam (arXiv 1305.2657), as given by the
user; "nasty_minus_top_left_7": the same without the top-left clue 7 (also studied there).

Same code path as the Norvig and Tdoku stages of lp_lowvar_pipeline.py (collection_job): uniqueness
check, propagation, LP conditioning and, if the board is still open, var_low and lowvar_mid
doubling with an exact strict-slack certificate that is exported and verified. One process; run
only when no heavy job is running.
"""

from sudoku_lp.paths import artifact
import json
import sys

from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT
from lp_lowvar_pipeline import collection_job

PUZZLES = {
    "nasty": "7....9.5..1.....3...23..7....45...7.8.....2.......64...9..1.....8..6......54....7",
    "nasty_minus_top_left_7": ".....9.5..1.....3...23..7....45...7.8.....2.......64...9..1.....8..6......54....7",
}
OUTPUT = artifact("lp_user_puzzle.json")


def main():
    names = sys.argv[1:] or list(PUZZLES)
    results = []
    for name in names:
        for kind in ("var_low", "lowvar_mid"):
            result = collection_job(("user", name, PUZZLES[name], kind))
            print(json.dumps({k: v for k, v in result.items() if k != "stages"}), flush=True)
            results.append(result)
            if result.get("outcome") in ("propagation", "conditioning"):
                break
    OUTPUT.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
