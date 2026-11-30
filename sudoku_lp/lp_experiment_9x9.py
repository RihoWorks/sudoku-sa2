"""Compare LP bounds with singles on a seeded sample of unique 9×9 Sudokus."""

from collections import Counter
from fractions import Fraction
import json
from random import Random
from statistics import median

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix

from sudoku_lp.lp_experiment import TOLERANCE, propagate


SIZE = 9
DIGITS = range(SIZE)
CELLS = range(SIZE**2)
FULL = (1 << SIZE) - 1
SEED = 291128
TARGET = {"stalled": 30, "solved": 10}
MAX_GRIDS = 200
ROWS = [tuple(row * SIZE + col for col in DIGITS) for row in DIGITS]
COLS = list(zip(*ROWS))
BOXES = [tuple((row + dr) * SIZE + col + dc for dr in range(3) for dc in range(3))
         for row in range(0, SIZE, 3) for col in range(0, SIZE, 3)]
UNITS = ROWS + COLS + BOXES
CELL_UNITS = [tuple(index for index, unit in enumerate(UNITS) if cell in unit) for cell in CELLS]
PEERS = [set().union(*(UNITS[index] for index in indices)) - {cell}
         for cell, indices in enumerate(CELL_UNITS)]
CONSTRAINT_COUNT = len(CELLS) + len(UNITS) * SIZE


def completions(givens, limit, rng=None):
    """Enumerate up to limit completions by exact bit-mask backtracking."""
    board = list(givens)
    used = [0] * len(UNITS)
    blanks = [cell for cell in CELLS if board[cell] < 0]
    for cell in CELLS:
        if board[cell] < 0:
            continue
        bit = 1 << board[cell]
        for unit in CELL_UNITS[cell]:
            if used[unit] & bit:
                return []
            used[unit] |= bit
    found = []

    def search():
        if not blanks:
            found.append(tuple(board))
            return
        best_count = SIZE + 1
        for index, cell in enumerate(blanks):
            row, col, box = CELL_UNITS[cell]
            options = FULL & ~(used[row] | used[col] | used[box])
            count = options.bit_count()
            if count == 0:
                return
            if count < best_count:
                best_index, best_options, best_count = index, options, count
        blanks[best_index], blanks[-1] = blanks[-1], blanks[best_index]
        cell = blanks.pop()
        digits = [digit for digit in DIGITS if best_options & (1 << digit)]
        if rng is not None:
            rng.shuffle(digits)
        for digit in digits:
            board[cell] = digit
            bit = 1 << digit
            for unit in CELL_UNITS[cell]:
                used[unit] |= bit
            search()
            for unit in CELL_UNITS[cell]:
                used[unit] ^= bit
            if len(found) == limit:
                break
        board[cell] = -1
        blanks.append(cell)
        blanks[best_index], blanks[-1] = blanks[-1], blanks[best_index]

    search()
    return found


def sample_puzzles():
    rng = Random(SEED)
    counts = Counter()
    seen = set()
    for attempt in range(1, MAX_GRIDS + 1):
        (solution,) = completions([-1] * len(CELLS), limit=1, rng=rng)
        givens = list(solution)
        for cell in rng.sample(CELLS, len(CELLS)):
            givens[cell] = -1
            if len(completions(givens, limit=2)) != 1:
                givens[cell] = solution[cell]
        if tuple(givens) in seen:
            continue
        seen.add(tuple(givens))
        if completions(givens, limit=2) != [solution]:
            raise RuntimeError("Generated puzzle lost its unique solution")
        domains = propagate({cell: digit for cell, digit in enumerate(givens) if digit >= 0},
                            units=UNITS, peers=PEERS, digits=DIGITS)
        if domains is None or any(solution[cell] not in domains[cell] for cell in CELLS):
            raise RuntimeError("Singles removed a known completion")
        group = "stalled" if any(len(domain) > 1 for domain in domains) else "solved"
        if counts[group] < TARGET[group]:
            counts[group] += 1
            yield attempt, group, givens, solution, domains
        if counts == TARGET:
            return
    raise RuntimeError(f"Sampling limit reached with counts {counts}")


def build_matrix(candidates, *, size=SIZE, cell_units=CELL_UNITS):
    constraints = [(cell, *(size**2 + unit * size + digit for unit in cell_units[cell]))
                   for cell, digit in candidates]
    row_indices = np.array(constraints).ravel()
    column_offsets = np.arange(0, len(row_indices) + 1, 4)
    matrix = csc_matrix((np.ones(len(row_indices)), row_indices, column_offsets),
                        shape=(4 * size**2, len(candidates)))
    return matrix, constraints


def rationalize(values):
    return [Fraction(float(value)).limit_denominator(100_000) for value in values]


def verify_point(values, constraints):
    point = rationalize(values)
    totals = [Fraction(0)] * CONSTRAINT_COUNT
    for value, rows in zip(point, constraints):
        if value < 0:
            raise RuntimeError("Negative coordinate in reconstructed LP point")
        if value:
            for row in rows:
                totals[row] += value
    if any(total != 1 for total in totals):
        raise RuntimeError("Reconstructed LP point does not satisfy the equalities")
    return point


def verify_zero_bound(marginals, constraints, objective):
    # For min c*x with Ax=1 and x>=0, a feasible dual y satisfies A.T*y<=c.
    # A dual value of zero proves the maximum of the targeted variables is zero.
    dual = rationalize(marginals)
    if sum(dual) != 0 or any(sum(dual[row] for row in rows) > cost
                             for rows, cost in zip(constraints, objective.tolist())):
        raise RuntimeError("Could not certify zero LP bound with an exact dual")


def candidate_label(cell, digit):
    row, col = divmod(cell, SIZE)
    return f"r{row + 1}c{col + 1}={digit + 1}"


def puzzle_string(board):
    return "".join(str(digit + 1) if digit >= 0 else "." for digit in board)


def analyze_puzzle(attempt, group, givens, solution, domains):
    candidates = [(cell, digit) for cell, domain in enumerate(domains) for digit in sorted(domain)]
    wrong = {index for index, (cell, digit) in enumerate(candidates) if solution[cell] != digit}
    matrix, constraints = build_matrix(candidates)
    rhs = np.ones(CONSTRAINT_COUNT)
    lp_calls = 0

    def minimize(objective):
        nonlocal lp_calls
        lp_calls += 1
        result = linprog(objective, A_eq=matrix, b_eq=rhs, bounds=(0, None), method="highs")
        if not result.success:
            raise RuntimeError(f"LP failed on puzzle {attempt}: {result.message}")
        return result

    objective = np.array([-1 if index in wrong else 0 for index in range(len(candidates))])
    optimum = minimize(objective)
    witness = verify_point(optimum.x, constraints)
    wrong_mass = sum(witness[index] for index in wrong)
    if wrong_mass == 0:
        verify_zero_bound(optimum.eqlin.marginals, constraints, objective)
    surviving = {index for index in wrong if witness[index] > 0}
    eliminated = set()
    for index in sorted(wrong):
        if index in surviving:
            continue
        if wrong_mass == 0:
            eliminated.add(index)
            continue
        objective = np.zeros(len(candidates), dtype=int)
        objective[index] = -1
        result = minimize(objective)
        if -result.fun <= TOLERANCE:
            verify_zero_bound(result.eqlin.marginals, constraints, objective)
            eliminated.add(index)
        else:
            point = verify_point(result.x, constraints)
            if point[index] <= 0 or any(point[other] > 0 for other in eliminated):
                raise RuntimeError("Primal and dual LP certificates disagree")
            surviving.update(other for other in wrong if point[other] > 0)
    unresolved_after_lp = {candidates[index][0] for index in surviving}
    unresolved_after_singles = sum(len(domain) > 1 for domain in domains)
    return {
        "generation_attempt": attempt,
        "group": group,
        "givens": puzzle_string(givens),
        "unique_solution": puzzle_string(solution),
        "clue_count": sum(digit >= 0 for digit in givens),
        "unresolved_after_singles": unresolved_after_singles,
        "wrong_candidates_after_singles": len(wrong),
        "additional_lp_eliminations": [candidate_label(*candidates[index]) for index in sorted(eliminated)],
        "extra_cells_fixed_by_lp": unresolved_after_singles - len(unresolved_after_lp),
        "wrong_candidates_still_possible_in_lp": len(surviving),
        "maximized_wrong_mass_at_verified_point": str(wrong_mass),
        "fractional_point_on_unresolved_cells": {
            candidate_label(*candidates[index]): str(value)
            for index, value in enumerate(witness) if value and wrong_mass and len(domains[candidates[index][0]]) > 1
        },
        "lp_calls": lp_calls,
    }


def main():
    puzzles = [analyze_puzzle(*puzzle) for puzzle in sample_puzzles()]
    groups = {}
    for group in TARGET:
        sample = [puzzle for puzzle in puzzles if puzzle["group"] == group]
        eliminations = [len(puzzle["additional_lp_eliminations"]) for puzzle in sample]
        clues = [puzzle["clue_count"] for puzzle in sample]
        groups[group] = {
            "puzzles": len(sample),
            "clue_range": [min(clues), max(clues)],
            "puzzles_with_lp_eliminations": sum(count > 0 for count in eliminations),
            "lp_eliminations_min_median_max": [min(eliminations), median(eliminations), max(eliminations)],
            "total_lp_eliminations": sum(eliminations),
            "wrong_candidates_after_singles": sum(puzzle["wrong_candidates_after_singles"] for puzzle in sample),
            "puzzles_with_extra_cells_fixed": sum(puzzle["extra_cells_fixed_by_lp"] > 0 for puzzle in sample),
            "extra_cells_fixed_by_lp": sum(puzzle["extra_cells_fixed_by_lp"] for puzzle in sample),
            "puzzles_with_fractional_points": sum(puzzle["maximized_wrong_mass_at_verified_point"] != "0"
                                                  for puzzle in sample),
            "puzzles_with_singleton_lp": sum(puzzle["wrong_candidates_still_possible_in_lp"] == 0
                                             for puzzle in sample),
            "wrong_candidates_still_possible_in_lp": sum(puzzle["wrong_candidates_still_possible_in_lp"]
                                                         for puzzle in sample),
            "lp_calls": sum(puzzle["lp_calls"] for puzzle in sample),
        }
    print(json.dumps({"seed": SEED, "generation_attempts": puzzles[-1]["generation_attempt"],
                      "groups": groups, "puzzles": puzzles}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
