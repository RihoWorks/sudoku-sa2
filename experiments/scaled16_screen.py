"""Step 44: screen the hardest Scaled Sudoku 16 × 16 boards (pre-registered before any result).

Source: github.com/zayenz/scaled-sudoku-instances at commit a8596cc (MIT), folder base/16x16:
10,000 minimal boards with one solution each. Boards are taken in path order from the hardness
bucket UNSOLVED (no propagation setup of the dataset solves them without search), the first
--count of them. No selection by our own method.

Per board, one JSONL line in results/step44/scaled16_screen.jsonl (resumable):
  - the published solution checked against the givens and all units;
  - completions by MILP (up to 2; classification only, not part of any proof);
  - open cells after strong propagation and after LP conditioning, as in the pipeline.
Boards still open after conditioning are the candidates for the SA-2 pipeline (step 44b).

Usage from the repository root:
    python experiments/scaled16_screen.py PATH_TO/scaled-sudoku-instances [--count 30]
"""

from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from count_solutions_milp import completions  # noqa: E402
from sudoku_lp.board import Board  # noqa: E402
from sudoku_lp.lp_experiment import propagate  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains  # noqa: E402
from sudoku_lp.paths import step_dir  # noqa: E402

BOARD = Board(16)


def main():
    parser = ArgumentParser()
    parser.add_argument("corpus")
    parser.add_argument("--count", type=int, default=30)
    args = parser.parse_args()
    corpus = Path(args.corpus)
    sidecars = sorted((corpus / "base" / "16x16").glob("chunk-*/puzzle-*.sdk.json"))
    chosen = [path for path in sidecars if json.loads(path.read_text(encoding="utf-8"))["hardness"]["level"] == "UNSOLVED"]
    chosen = chosen[:args.count]
    log = step_dir(44) / "scaled16_screen.jsonl"
    done = set()
    if log.exists():
        done = {json.loads(line)["id"] for line in log.read_text(encoding="utf-8").splitlines()}
    for sidecar in chosen:
        meta = json.loads(sidecar.read_text(encoding="utf-8"))
        name = sidecar.relative_to(corpus).as_posix().removesuffix(".sdk.json")
        if name in done:
            continue
        started = perf_counter()
        lines = sidecar.with_name(sidecar.name.replace(".sdk.json", ".sdk.txt")).read_text(encoding="utf-8").splitlines()
        text = "".join(line.strip() for line in lines if not line.startswith("#"))
        givens = BOARD.decode(text)
        solution = [value - 1 for value in meta["solution_grid"]]
        valid = (all(g < 0 or g == s for g, s in zip(givens, solution))
                 and all(sorted(solution[cell] for cell in unit) == list(BOARD.digits) for unit in BOARD.units))
        count = len(completions(BOARD, givens, 2))
        clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
        singles = propagate(clues, units=BOARD.units, peers=BOARD.peers, digits=BOARD.digits)
        strong = stronger_domains(singles, use_matching=True, units=BOARD.units, peers=BOARD.peers,
                                  digits=BOARD.digits, overlaps=BOARD.overlaps)
        after_propagation = sum(len(d) > 1 for d in strong)
        t = perf_counter()
        domains, _ = project_by_conditioning(strong, matrix_builder=BOARD.build_matrix, label=BOARD.label)
        record = {"id": name, "clues": meta["clues_count"], "hardness": meta["hardness"]["level"],
                  "published_solution_valid": valid, "milp_completions": count if count < 2 else ">=2",
                  "open_after_propagation": after_propagation,
                  "open_after_conditioning": sum(len(d) > 1 for d in domains),
                  "candidates_after_conditioning": sum(len(d) for d in domains if len(d) > 1),
                  "conditioning_seconds": round(perf_counter() - t, 1), "seconds": round(perf_counter() - started, 1),
                  "givens": BOARD.encode(givens)}
        with log.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(record) + "\n")
        print(json.dumps({k: v for k, v in record.items() if k != "givens"}), flush=True)


if __name__ == "__main__":
    main()
