"""Exhaustive 4×4 Sudoku LP experiment (requires NumPy and SciPy)."""

from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from random import Random

import numpy as np
from scipy.optimize import linprog


SIZE = 4
CELLS = range(SIZE**2)
DIGITS = range(SIZE)
FULL = (1 << len(CELLS)) - 1
TOLERANCE = 1e-8
UNIQUE_METRICS = (
    "unique", "solved_by_singles", "solved_by_lp_only", "fractional_relaxation",
    "singles_eliminations", "additional_lp_eliminations",
)
ROWS = [tuple(4 * row + col for col in DIGITS) for row in DIGITS]
COLS = list(zip(*ROWS))
BOXES = [
    tuple(4 * (row + dr) + col + dc for dr, dc in product(range(2), repeat=2))
    for row, col in product((0, 2), repeat=2)
]
UNITS = ROWS + COLS + BOXES
PEERS = [set().union(*(unit for unit in UNITS if cell in unit)) - {cell} for cell in CELLS]
VARIABLES = list(product(CELLS, DIGITS))
A = np.array(
    [[cell == target for cell, digit in VARIABLES] for target in CELLS]
    + [[cell in unit and digit == target for cell, digit in VARIABLES]
       for unit in UNITS for target in DIGITS],
    dtype=float,
)
B = np.ones(len(A))


def complete_grids():
    row_options = list(permutations(DIGITS))
    for rows in product(row_options, repeat=SIZE):
        grid = sum(rows, ())
        if all(len({grid[cell] for cell in unit}) == SIZE for unit in COLS + BOXES):
            yield grid


def symmetry_orbit(grid):
    # A row permutation may swap bands and swap the two rows within each band.
    # Column permutations obey the analogous rule for stacks.
    orders = [order for order in permutations(DIGITS) if order[0] // 2 == order[1] // 2]
    orbit = set()
    for rows, cols in product(orders, repeat=2):
        for transposed in (False, True):
            indices = [4 * col + row if transposed else 4 * row + col for row, col in product(rows, cols)]
            for digits in permutations(DIGITS):
                orbit.add(tuple(digits[grid[cell]] for cell in indices))
    return orbit


def unique_masks(grid, all_grids):
    # A clue mask is nonunique exactly when it is contained in the agreement
    # mask of this grid and at least one other completion.
    unique = bytearray([1]) * (FULL + 1)
    agreements = {
        sum(1 << cell for cell in CELLS if grid[cell] == other[cell])
        for other in all_grids if other != grid
    }
    for agreement in agreements:
        mask = agreement
        while mask:
            unique[mask] = 0
            mask = (mask - 1) & agreement
    unique[0] = 0
    return (mask for mask, is_unique in enumerate(unique) if is_unique)


def propagate(clues, *, units=UNITS, peers=PEERS, digits=DIGITS):
    """Apply naked and hidden singles. Return None on a contradiction."""
    domains = [{clues[cell]} if cell in clues else set(digits) for cell in range(len(peers))]
    return propagate_domains(domains, units=units, peers=peers, digits=digits)


def propagate_domains(domains, *, units, peers, digits):
    """Apply singles in place to domains that may already be restricted."""
    while True:
        before = sum(map(len, domains))
        for cell, domain in enumerate(domains):
            if len(domain) == 1:
                for peer in peers[cell]:
                    domains[peer].difference_update(domain)
        if any(not domain for domain in domains):
            return None
        for unit in units:
            for digit in digits:
                positions = [cell for cell in unit if digit in domains[cell]]
                if not positions:
                    return None
                if len(positions) == 1:
                    domains[positions[0]].intersection_update({digit})
        if sum(map(len, domains)) == before:
            return domains


def solve_lp(clues, objective=None, domains=None):
    bounds = [(0, 1)] * len(VARIABLES)
    for cell, digit in clues.items():
        bounds[4 * cell + digit] = (1, 1)
    if domains is not None:
        # Every elimination by singles follows from nonnegativity and Ax = 1.
        for index, (cell, digit) in enumerate(VARIABLES):
            if digit not in domains[cell]:
                bounds[index] = (0, 0)
    result = linprog(np.zeros(len(VARIABLES)) if objective is None else objective,
                     A_eq=A, b_eq=B, bounds=bounds, method="highs")
    if result.status not in (0, 2):
        raise RuntimeError(result.message)
    return result


def display_grid(clues):
    return ["".join(str(clues[cell] + 1) if cell in clues else "." for cell in row) for row in ROWS]


def display_point(point):
    return [[round(float(value), 8) for value in point[4 * cell:4 * (cell + 1)]] for cell in CELLS]


def analyze_unique(grids):
    remaining = set(grids)
    by_clue_count = {}
    orbit_report = []
    witness = None
    lp_calls = 0
    direct_lp_checks = 0
    while remaining:
        grid = min(remaining)
        orbit = symmetry_orbit(grid)
        if not orbit <= remaining:
            raise RuntimeError("Invalid partition of the complete grids")
        remaining -= orbit
        weight = len(orbit)
        orbit_counts = Counter()
        checked_clue_counts = set()
        objective = np.array([0 if grid[cell] == digit else -1 for cell, digit in VARIABLES])
        for mask in unique_masks(grid, grids):
            clues = {cell: grid[cell] for cell in CELLS if mask & (1 << cell)}
            counts = by_clue_count.setdefault(len(clues), Counter(dict.fromkeys(UNIQUE_METRICS, 0)))
            counts["unique"] += weight
            orbit_counts["unique_masks"] += 1
            domains = propagate(clues)
            if domains is None or any(grid[cell] not in domains[cell] for cell in CELLS):
                raise RuntimeError("Propagation removed a known solution")
            candidates = [index for index, (cell, digit) in enumerate(VARIABLES)
                          if digit != grid[cell] and digit in domains[cell]]
            counts["singles_eliminations"] += weight * (3 * (len(CELLS) - len(clues)) - len(candidates))
            if not candidates:
                # The LP is already forced to this grid by the singles deductions.
                counts["solved_by_singles"] += weight
                if len(clues) not in checked_clue_counts:
                    checked_clue_counts.add(len(clues))
                    check = solve_lp(clues, objective)
                    direct_lp_checks += 1
                    if not check.success or abs(check.fun) > TOLERANCE:
                        raise RuntimeError("Direct LP check disagrees with singles")
                continue
            orbit_counts["masks_checked_by_lp"] += 1
            result = solve_lp(clues, objective, domains)
            lp_calls += 1
            if not result.success:
                raise RuntimeError("LP rejected a known solution")
            if -result.fun <= TOLERANCE:
                counts["solved_by_lp_only"] += weight
                counts["additional_lp_eliminations"] += weight * len(candidates)
                continue
            counts["fractional_relaxation"] += weight
            if witness is None or (len(clues), -result.fun) > (witness["clue_count"], witness["wrong_mass"]):
                witness = {"clue_count": len(clues), "puzzle": display_grid(clues),
                           "solution": display_grid(dict(enumerate(grid))),
                           "wrong_mass": -result.fun, "point": display_point(result.x)}
            for index in candidates:
                # A positive value in this feasible point already witnesses survival.
                if result.x[index] > TOLERANCE:
                    continue
                candidate_objective = np.zeros(len(VARIABLES))
                candidate_objective[index] = -1
                candidate_result = solve_lp(clues, candidate_objective, domains)
                lp_calls += 1
                if not candidate_result.success:
                    raise RuntimeError("LP rejected a known solution")
                if -candidate_result.fun <= TOLERANCE:
                    counts["additional_lp_eliminations"] += weight
        orbit_report.append({"size": weight, "masks_checked_by_lp": orbit_counts["masks_checked_by_lp"],
                             "unique_masks": orbit_counts["unique_masks"]})
    totals = sum(by_clue_count.values(), Counter())
    return {"orbits": orbit_report, "by_clue_count": by_clue_count,
            "totals": {metric: totals[metric] for metric in UNIQUE_METRICS},
            "lp_calls_for_unresolved_puzzles": lp_calls, "direct_lp_checks": direct_lp_checks,
            "fractional_witness": witness}


def analyze_fractional_control(grids):
    rng = Random(1)
    for clue_count in range(3, -1, -1):
        for _ in range(64):
            grid = rng.choice(grids)
            clues = {cell: grid[cell] for cell in rng.sample(list(CELLS), clue_count)}
            completions = [grid for grid in grids if all(grid[cell] == digit for cell, digit in clues.items())]
            if len(completions) < 2:
                continue
            objective = np.array([rng.randint(-100, 100) for _ in VARIABLES])
            result = solve_lp(clues, objective)
            if not result.success:
                raise RuntimeError("LP rejected a known solution")
            point = tuple(Fraction(float(value)).limit_denominator(1000) for value in result.x)
            if all(value.denominator == 1 for value in point):
                continue
            if any(value < 0 or value > 1 for value in point):
                raise RuntimeError("Rational witness is outside the variable bounds")
            if any(sum(value for value, included in zip(point, row) if included) != 1 for row in A):
                raise RuntimeError("Rational witness does not satisfy the Sudoku equations")
            if any(point[4 * cell + digit] != 1 for cell, digit in clues.items()):
                raise RuntimeError("Rational witness does not respect the clues")
            if any(all(point[4 * cell + grid[cell]] > 0 for cell in CELLS) for grid in completions):
                continue
            # Nonnegative mixtures of real completions cannot have this support.
            return {"puzzle": display_grid(clues), "integer_completions": len(completions),
                    "completions_supported_by_point": 0,
                    "point": [[str(value) for value in point[4 * cell:4 * (cell + 1)]] for cell in CELLS]}
    raise RuntimeError("Expected a fractional point outside the convex hull of true completions")


def analyze_unsatisfiable(grids):
    rng = Random(0)
    by_clue_count = {}
    for clue_count in range(5, 9):
        counts = Counter()
        seen = set()
        for _ in range(10_000):
            if len(seen) == 25:
                break
            clues = {}
            for cell in rng.sample(list(CELLS), clue_count):
                legal = sorted(set(DIGITS) - {clues[peer] for peer in PEERS[cell] if peer in clues})
                if not legal:
                    break
                clues[cell] = rng.choice(legal)
            if len(clues) != clue_count or any(all(grid[cell] == digit for cell, digit in clues.items()) for grid in grids):
                continue
            key = tuple(sorted(clues.items()))
            if key in seen:
                continue
            seen.add(key)
            singles_reject = propagate(clues) is None
            lp_reject = not solve_lp(clues).success
            if singles_reject and not lp_reject:
                raise RuntimeError("LP and singles disagree on a contradiction")
            counts["sampled"] += 1
            counts["rejected_by_singles_and_lp" if singles_reject else
                   "rejected_by_lp_only" if lp_reject else "lp_feasible"] += 1
        by_clue_count[clue_count] = counts
    return by_clue_count


def main():
    grids = tuple(complete_grids())
    if len(grids) != 288 or len(set(grids)) != len(grids):
        raise RuntimeError("Expected 288 distinct full Shidoku grids")
    print(json.dumps({"complete_grids": len(grids), "unique_puzzles": analyze_unique(grids),
                      "fractional_control": analyze_fractional_control(grids),
                      "unsatisfiable_sample": analyze_unsatisfiable(grids)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
