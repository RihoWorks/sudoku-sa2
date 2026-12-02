"""Run the step 34 pipeline on single puzzles given by the user (step 37).

"nasty": the "Nasty" Sudoku of Aragon Artacho, Borwein and Tam (arXiv 1305.2657), as given by the
user; "nasty_minus_top_left_7": the same without the top-left clue 7 (also studied there);
"scaled16": the 16 × 16 board of data/scaled_16x16_000001.sdk.txt. Any other argument that is a
file path is read as a board (lines starting with "#" are ignored; size from the cell count).
``--out PATH`` as the first argument writes the record there instead of the step 37 file.

Same code path as the Norvig and Tdoku stages of lp_lowvar_pipeline.py (collection_job): uniqueness
check, propagation, LP conditioning and, if the board is still open, var_low and lowvar_mid
doubling with an exact strict-slack certificate that is exported and verified. One process; run
only when no heavy job is running.
"""

from sudoku_lp.paths import artifact
import json
from pathlib import Path
import sys

import lp_lowvar_pipeline
from lp_lowvar_pipeline import collection_job

PUZZLES = {
    "nasty": "7....9.5..1.....3...23..7....45...7.8.....2.......64...9..1.....8..6......54....7",
    "nasty_minus_top_left_7": ".....9.5..1.....3...23..7....45...7.8.....2.......64...9..1.....8..6......54....7",
}
OUTPUT = artifact("lp_user_puzzle.json")


def read_board(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return "".join(line.strip() for line in lines if not line.startswith("#"))


PUZZLES["scaled16"] = read_board(artifact("scaled_16x16_000001.sdk.txt"))


def main():
    args = sys.argv[1:]
    output = OUTPUT
    if args[:1] == ["--out"]:  # keep the step 37 record when running other boards
        output, args = Path(args[1]), args[2:]
    names = args or ["nasty", "nasty_minus_top_left_7"]  # the step 37 default
    lp_lowvar_pipeline.PROGRESS = output.with_suffix(".progress.jsonl")  # stage lines while running
    output.parent.mkdir(parents=True, exist_ok=True)
    results = []
    for name in names:
        for kind in ("var_low", "lowvar_mid"):
            givens = PUZZLES[name] if name in PUZZLES else read_board(name)
            label = name if name in PUZZLES else Path(name).stem
            result = collection_job(("user", label, givens, kind))
            print(json.dumps({k: v for k, v in result.items() if k != "stages"}), flush=True)
            results.append(result)
            if result.get("outcome") in ("propagation", "conditioning"):
                break
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
