"""Count the completions of a board (any n x n) by integer programming, independent of SA-2 (step 43).

The candidates left by strong propagation (a sound reduction) form a 0/1 model with one equality
per Sudoku group. HiGHS MIP finds a completion; a no-good cut then excludes it and the search
repeats, up to --limit completions. Output: one JSON line per completion found, then the count.
With --children, every board with one given fewer is counted instead (up to 2 completions each).

Usage from the repository root:
    python experiments/count_solutions_milp.py BOARD_FILE [--limit 10] [--children]
"""

from argparse import ArgumentParser
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix

from sudoku_lp.board import board_for_givens
from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains


def read_board(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return "".join(line.strip() for line in lines if not line.startswith("#"))


def completions(board, givens, limit):
    """Up to ``limit`` completions as symbol strings (fewer means all of them)."""
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    singles = propagate(clues, units=board.units, peers=board.peers, digits=board.digits)
    if singles is None:
        return []
    domains = stronger_domains(singles, use_matching=True, units=board.units, peers=board.peers,
                               digits=board.digits, overlaps=board.overlaps)
    if domains is None or not all(domains):
        return []
    candidates = [(cell, digit) for cell in board.cells for digit in sorted(domains[cell])]
    matrix, _ = board.build_matrix(candidates)
    constraints = [LinearConstraint(csr_matrix(matrix), 1, 1)]
    open_columns = [i for i, (cell, _) in enumerate(candidates) if len(domains[cell]) > 1]
    found = []
    while len(found) < limit:
        result = milp(np.zeros(len(candidates)), constraints=constraints, integrality=np.ones(len(candidates)),
                      bounds=Bounds(0, 1))
        if result.status == 2:  # infeasible: no further completion
            break
        if result.status != 0:
            raise RuntimeError(f"MILP status {result.status}: {result.message}")
        x = np.round(result.x).astype(int)
        solution = [-1] * len(board.cells)
        for i, (cell, digit) in enumerate(candidates):
            if x[i]:
                solution[cell] = digit
        for unit in board.units:
            if sorted(solution[cell] for cell in unit) != list(board.digits):
                raise RuntimeError("MILP point is not a Sudoku solution")
        found.append(board.encode(solution))
        chosen = [i for i in open_columns if x[i]]
        cut = np.zeros(len(candidates))
        cut[chosen] = 1
        constraints.append(LinearConstraint(csr_matrix(cut), -np.inf, len(chosen) - 1))
    return found


def main():
    parser = ArgumentParser()
    parser.add_argument("board")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--children", action="store_true")
    args = parser.parse_args()
    text = read_board(args.board)
    board = board_for_givens(text)
    givens = list(board.decode(text))
    started = perf_counter()
    if args.children:
        unique = 0
        for cell in board.cells:
            if givens[cell] < 0:
                continue
            t = perf_counter()
            trial = givens.copy()
            trial[cell] = -1
            count = len(completions(board, trial, 2))
            unique += count == 1
            print(json.dumps({"removed": board.label(cell, givens[cell]), "cell": cell,
                              "completions": count if count < 2 else ">=2", "seconds": round(perf_counter() - t, 2)}),
                  flush=True)
        print(json.dumps({"board": str(args.board), "children": sum(g >= 0 for g in givens), "unique_children": unique,
                          "seconds": round(perf_counter() - started, 2)}))
        return
    found = completions(board, givens, args.limit)
    for index, solution in enumerate(found, start=1):
        differing = sum(a != b for a, b in zip(solution, found[0]))
        print(json.dumps({"completion": index, "solution": solution, "cells_differing_from_first": differing}))
    print(json.dumps({"board": str(args.board), "size": board.size, "completions": len(found),
                      "complete": len(found) < args.limit, "seconds": round(perf_counter() - started, 2)}))


if __name__ == "__main__":
    main()
