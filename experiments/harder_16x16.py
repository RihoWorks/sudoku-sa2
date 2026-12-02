"""Step 43: harder 16 × 16 boards by clue removal (no new data).

Start from data/scaled_16x16_000001.sdk.txt and try the givens in a seeded random order. A removal
is kept when propagation and LP conditioning still fix every cell: conditioning never removes a
candidate that some completion uses, so a fully fixed board that is a valid Sudoku solution has
exactly one completion. The result is a board where no single further removal is decided by
conditioning ("conditioning-minimal"). Its one-clue-smaller children are the boards for the SA-2
pipeline; their uniqueness is then up to the certificate.

One process, one line per try in results/step43/harder16.jsonl (resumable: tries already in the
file are skipped). Usage from the repository root:  python experiments/harder_16x16.py [--seed 43]
"""

from argparse import ArgumentParser
import json
import random
from time import perf_counter

from sudoku_lp.board import Board
from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains
from sudoku_lp.paths import artifact, step_dir

BOARD = Board(16)


def read_board(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return "".join(line.strip() for line in lines if not line.startswith("#"))


def decided(givens):
    """(fixed solution or None, open cells after propagation, open cells after conditioning)."""
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    singles = propagate(clues, units=BOARD.units, peers=BOARD.peers, digits=BOARD.digits)
    if singles is None:
        raise RuntimeError("Propagation found a contradiction")
    strong = stronger_domains(singles, use_matching=True, units=BOARD.units, peers=BOARD.peers,
                              digits=BOARD.digits, overlaps=BOARD.overlaps)
    after_propagation = sum(len(d) > 1 for d in strong)
    domains = strong
    if after_propagation:
        domains, _ = project_by_conditioning(strong, matrix_builder=BOARD.build_matrix, label=BOARD.label)
    after_conditioning = sum(len(d) > 1 for d in domains)
    if after_conditioning:
        return None, after_propagation, after_conditioning
    solution = [next(iter(d)) for d in domains]
    for unit in BOARD.units:
        if sorted(solution[cell] for cell in unit) != list(BOARD.digits):
            raise RuntimeError("Fixed cells do not form a Sudoku solution")
    return BOARD.encode(solution), after_propagation, 0


def main():
    parser = ArgumentParser()
    parser.add_argument("--seed", type=int, default=43)
    args = parser.parse_args()
    folder = step_dir(43)
    log = folder / f"harder16_seed{args.seed}.jsonl"
    done = {}
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            done[record["try"]] = record
    givens = list(BOARD.decode(read_board(artifact("scaled_16x16_000001.sdk.txt"))))
    order = [cell for cell in BOARD.cells if givens[cell] >= 0]
    random.Random(args.seed).shuffle(order)
    reference, *_ = decided(givens)
    with log.open("a", encoding="utf-8", newline="\n") as stream:
        for index, cell in enumerate(order):
            if index in done:
                record = done[index]
            else:
                trial = givens.copy()
                trial[cell] = -1
                started = perf_counter()
                solution, after_propagation, after_conditioning = decided(trial)
                if solution is not None and solution != reference:
                    raise RuntimeError("A decided board has a different solution")
                record = {"try": index, "cell": cell, "label": BOARD.label(cell, givens[cell]),
                          "kept": solution is not None, "givens_before": sum(g >= 0 for g in givens),
                          "open_after_propagation": after_propagation, "open_after_conditioning": after_conditioning,
                          "seconds": round(perf_counter() - started, 2)}
                stream.write(json.dumps(record) + "\n")
                stream.flush()
                print(json.dumps(record), flush=True)
            if record["kept"]:
                givens[cell] = -1
    minimal = BOARD.encode(givens)
    rows = [minimal[16 * row:16 * row + 16] for row in range(16)]
    (folder / f"harder16_seed{args.seed}_minimal.sdk.txt").write_text(
        f"# size=16 box=4x4; conditioning-minimal by clue removal from scaled_16x16_000001, seed {args.seed}\n"
        + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"{sum(g >= 0 for g in givens)} givens left; the board is unique (decided by conditioning)")


if __name__ == "__main__":
    main()
