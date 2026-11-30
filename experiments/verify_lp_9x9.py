"""Cross-check the 9×9 report with exact cover and the full LP formulation."""

from fractions import Fraction
from itertools import product
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog


DIGITS = range(9)
VARIABLES = list(product(DIGITS, repeat=3))
ROWS = [[(row, col) for col in DIGITS] for row in DIGITS]
COLS = list(zip(*ROWS))
BOXES = [[(row + dr, col + dc) for dr, dc in product(range(3), repeat=2)]
         for row, col in product(range(0, 9, 3), repeat=2)]
CONSTRAINTS = np.array(
    [[(row, col) == cell for row, col, digit in VARIABLES] for cell in product(DIGITS, repeat=2)]
    + [[(row, col) in unit and digit == target for row, col, digit in VARIABLES]
       for unit in ROWS + COLS + BOXES for target in DIGITS],
    dtype=bool,
)
BY_CONSTRAINT = [set(np.flatnonzero(row).tolist()) for row in CONSTRAINTS]
BY_VARIABLE = [set(np.flatnonzero(column).tolist()) for column in CONSTRAINTS.T]
CONFLICTS = [set().union(*(BY_CONSTRAINT[row] for row in rows)) for rows in BY_VARIABLE]


def exact_cover(active, uncovered, limit):
    if not uncovered:
        yield ()
        return
    choices = min((BY_CONSTRAINT[row] & active for row in uncovered), key=len)
    for choice in choices:
        for tail in exact_cover(active - CONFLICTS[choice], uncovered - BY_VARIABLE[choice], limit):
            yield (choice, *tail)
            limit -= 1
            if limit == 0:
                return


def variable_index(label):
    return 81 * (int(label[1]) - 1) + 9 * (int(label[3]) - 1) + int(label[5]) - 1


def verify(puzzle):
    givens = puzzle["givens"]
    solution = puzzle["unique_solution"]
    active = {index for index, (row, col, digit) in enumerate(VARIABLES)
              if givens[9 * row + col] in (".", str(digit + 1))}
    expected = tuple(9 * cell + int(digit) - 1 for cell, digit in enumerate(solution))
    found = [tuple(sorted(grid)) for grid in exact_cover(active, set(range(len(CONSTRAINTS))), limit=2)]
    if found != [expected]:
        raise RuntimeError(f"Exact-cover solution mismatch for {givens}")

    weights = {variable_index(label): Fraction(value)
               for label, value in puzzle["fractional_point_on_unresolved_cells"].items()}
    if weights:
        represented = {index // 9 for index in weights}
        weights.update({index: Fraction(1) for index in expected if index // 9 not in represented})
        if not weights.keys() <= active or any(value <= 0 for value in weights.values()):
            raise RuntimeError(f"Fractional point has invalid support for {givens}")
        if any(sum(weights.get(index, 0) for index in row) != 1 for row in BY_CONSTRAINT):
            raise RuntimeError(f"Fractional point violates an equality for {givens}")
        if sum(value for index, value in weights.items() if index not in expected) != Fraction(
            puzzle["maximized_wrong_mass_at_verified_point"]
        ):
            raise RuntimeError(f"Fractional mass mismatch for {givens}")
    elif puzzle["maximized_wrong_mass_at_verified_point"] != "0":
        raise RuntimeError(f"Missing fractional point for {givens}")

    # Rebuild the full LP with givens as the only variable restrictions.
    # Maximizing the sum checks all reported eliminations together.
    eliminated = {variable_index(label) for label in puzzle["additional_lp_eliminations"]}
    if weights and not eliminated:
        return
    targets = eliminated if weights else active - set(expected)
    objective = np.array([-1 if index in targets else 0 for index in range(len(VARIABLES))])
    result = linprog(objective, A_eq=CONSTRAINTS, b_eq=np.ones(len(CONSTRAINTS)),
                     bounds=[(0, None) if index in active else (0, 0) for index in range(len(VARIABLES))],
                     method="highs")
    if not result.success or abs(result.fun) > 1e-8:
        raise RuntimeError(f"Full LP contradicts recorded conclusions for {givens}")


def main():
    report = json.loads((Path(__file__).resolve().parents[1] / "results" / "step03" / "lp_results_9x9.json").read_text(encoding="utf-8"))
    for puzzle in report["puzzles"]:
        verify(puzzle)
    print(f"Verified exact covers, recorded witnesses and full-LP bounds for {len(report['puzzles'])} puzzles.")


if __name__ == "__main__":
    main()
