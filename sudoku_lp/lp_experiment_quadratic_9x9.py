"""Try the pair-variable lift and certify its projections by conditional LPs."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from sudoku_lp.lp_experiment import TOLERANCE
from sudoku_lp.lp_experiment_9x9 import CONSTRAINT_COUNT, build_matrix, candidate_label, puzzle_string, rationalize
from sudoku_lp.lp_experiment_rules_9x9 import BASELINE, decode


CONTROLS = artifact("representation_controls_9x9.json")
PILOT = (12, 42, 28)
DIRECT_LIMIT_SECONDS = 20


def candidate_list(domains):
    return [(cell, digit) for cell, domain in enumerate(domains) for digit in sorted(domain)]


def exact_conditional_bound(marginals, constraints, index):
    dual = rationalize(marginals)
    bound = -sum(dual)
    if bound >= 1 or any(sum(dual[row] for row in rows) > (-1 if column == index else 0)
                         for column, rows in enumerate(constraints)):
        raise RuntimeError("Conditional elimination has no verified strict upper bound")
    return bound


def project_by_conditioning(initial, *, matrix_builder=build_matrix, label=candidate_label, certificate_sink=None):
    """Use implications of the lift without building its pair columns.

    If x[a] > 0, y[a, :] / x[a] satisfies the original equalities and has
    coordinate a equal to one. If x[b] = 0, symmetry and nonnegativity force
    every y[a, b] to zero, so certified eliminations can be reused in later passes.
    """
    domains = [set(domain) for domain in initial]
    passes = []
    while any(len(domain) > 1 for domain in domains):
        candidates = candidate_list(domains)
        matrix, constraints = matrix_builder(candidates)
        rhs = np.ones(matrix.shape[0])
        objective = np.zeros(len(candidates))
        eliminated = {}
        evidence = []
        calls = 0
        for index, (cell, digit) in enumerate(candidates):
            if len(domains[cell]) == 1:
                continue
            objective[index] = -1
            result = linprog(objective, A_eq=matrix, b_eq=rhs, bounds=(0, None), method="highs")
            objective[index] = 0
            calls += 1
            if not result.success:
                raise RuntimeError(f"Conditional LP failed: {result.message}")
            if -result.fun < 1 - TOLERANCE:
                eliminated[cell, digit] = exact_conditional_bound(result.eqlin.marginals, constraints, index)
                if certificate_sink is not None:
                    evidence.append({"candidate": [cell, digit], "dual": [
                        [row, str(value)] for row, value in enumerate(rationalize(result.eqlin.marginals)) if value
                    ]})
        for cell, digit in eliminated:
            domains[cell].remove(digit)
        if any(not domain for domain in domains):
            raise RuntimeError("Conditional elimination removed all candidates from a cell")
        passes.append({"lp_calls": calls, "unresolved_cells": sum(len(domain) > 1 for domain in domains),
                       "strict_upper_bounds_in_current_linear_relaxation": {
                           label(*candidate): str(bound) for candidate, bound in eliminated.items()
                       }})
        if certificate_sink is not None and evidence:
            certificate_sink(evidence)
        if not eliminated:
            break
    return domains, passes


def build_quadratic_lift(domains, *, matrix_builder=build_matrix):
    active = [(cell, digit) for cell, digit in candidate_list(domains) if len(domains[cell]) > 1]
    fixed = [(cell, digit) for cell, digit in candidate_list(domains) if len(domains[cell]) == 1]
    fixed_matrix, _ = matrix_builder(fixed)
    active_matrix, _ = matrix_builder(active)
    fixed_rows = np.asarray(fixed_matrix.sum(axis=1)).ravel()
    active_rows = active_matrix.getnnz(axis=1) > 0
    if np.any(fixed_rows + active_rows != 1):
        raise RuntimeError("Cannot eliminate fixed variables from the lifted formulation")
    base = active_matrix[active_rows, :].tocoo()
    row_count, size = base.shape
    columns = [set() for _ in active]
    for row, col in zip(base.row.tolist(), base.col.tolist()):
        columns[col].add(row)

    pairs = [(a, b) for a, b in combinations(range(size), 2) if columns[a].isdisjoint(columns[b])]
    pair_column = np.full((size, size), -1)
    np.fill_diagonal(pair_column, np.arange(size))
    for index, (a, b) in enumerate(pairs, start=size):
        pair_column[a, b] = pair_column[b, a] = index

    rows, cols, values = base.row.tolist(), base.col.tolist(), [1] * base.nnz
    for a in range(size):
        offset = (a + 1) * row_count
        for b, column in enumerate(pair_column[a]):
            if column >= 0:
                for row in sorted(columns[b]):
                    rows.append(offset + row)
                    cols.append(column)
                    values.append(1)
        rows.extend(range(offset, offset + row_count))
        cols.extend([a] * row_count)
        values.extend([-1] * row_count)
    matrix = coo_matrix((np.array(values, dtype=np.int64), (np.array(rows, dtype=int), np.array(cols, dtype=int))),
                        shape=(row_count * (size + 1), size + len(pairs))).tocsr()
    matrix.eliminate_zeros()
    nonempty_rows = matrix.getnnz(axis=1) > 0
    rhs = np.zeros(matrix.shape[0], dtype=np.int64)
    rhs[:row_count] = 1
    return active, pairs, matrix[nonempty_rows, :], rhs[nonempty_rows]


def existing_witness(report, initial):
    saved = report["fractional_point_on_unresolved_cells"]
    if not saved:
        return {}
    reference = decode(report["unique_solution"])
    represented = {label[:4] for label in saved}
    candidates = candidate_list(initial)
    _, constraints = build_matrix(candidates)
    witness = {}
    totals = [Fraction(0)] * CONSTRAINT_COUNT
    for (cell, digit), rows in zip(candidates, constraints):
        label = candidate_label(cell, digit)
        default = int(label[:4] not in represented and reference[cell] == digit)
        value = Fraction(saved.get(label, default))
        if value:
            witness[cell, digit] = value
            for row in rows:
                totals[row] += value
    if any(total != 1 for total in totals) or any(value <= 0 for value in witness.values()):
        raise RuntimeError("Saved point is not feasible for the original LP on these domains")
    return witness


def analyze(control, report):
    attempt = control["generation_attempt"]
    initial = [{int(digit) - 1 for digit in domain} for domain in control["candidate_domains"]]
    domains, passes = project_by_conditioning(initial)
    unresolved = sum(len(domain) > 1 for domain in domains)
    blocked = {candidate_label(cell, digit): str(value)
               for (cell, digit), value in existing_witness(report, initial).items() if digit not in domains[cell]}

    candidates, pairs, matrix, rhs = build_quadratic_lift(initial)
    lifted_check = {}
    solution = None
    if unresolved == 0:
        solution = tuple(next(iter(domain)) for domain in domains)
        if puzzle_string(solution) != report["unique_solution"]:
            raise RuntimeError(f"Lift-derived solution disagrees with the exact cover for {attempt}")
        x = np.array([int(solution[cell] == digit) for cell, digit in candidates], dtype=np.int64)
        rank_one = np.concatenate((x, np.array([x[a] * x[b] for a, b in pairs], dtype=np.int64)))
        if not np.array_equal(matrix @ rank_one, rhs):
            raise RuntimeError(f"Lift-derived solution does not satisfy the constructed model for {attempt}")
        lifted_check["exact_rank_one_solution"] = True
        objective = np.zeros(matrix.shape[1])
        objective[:len(x)] = x - 1
        result = linprog(objective, A_eq=matrix, b_eq=rhs, bounds=(0, None), method="highs",
                         options={"time_limit": DIRECT_LIMIT_SECONDS})
        if result.status == 1:
            lifted_check["direct_solver"] = "limit_reached"
        elif not result.success or abs(result.fun) > TOLERANCE:
            raise RuntimeError(f"Direct lifted LP disagrees on puzzle {attempt}: {result.message}")
        else:
            lifted_check["direct_solver"] = "singleton_confirmed_within_tolerance"

    removed = sum(len(before) - len(after) for before, after in zip(initial, domains))
    return {
        "generation_attempt": attempt,
        "unresolved_before": control["unresolved_cells"],
        "unresolved_after": unresolved,
        "baseline_lp_eliminations": control["baseline_lp_eliminations"],
        "certified_eliminations": removed,
        "new_eliminations_over_baseline": removed - control["baseline_lp_eliminations"],
        "excluded_baseline_witness_coordinates": blocked,
        "derived_solution": puzzle_string(solution) if solution is not None else None,
        "passes": passes,
        "explicit_lift": {"projection_variables": len(candidates), "pair_variables": len(pairs),
                          "equalities": matrix.shape[0], "nonzeros": matrix.nnz, **lifted_check},
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="Run only the three pilot boards.")
    args = parser.parse_args()
    controls = json.loads(CONTROLS.read_text(encoding="utf-8"))
    reports = {report["generation_attempt"]: report
               for report in json.loads(BASELINE.read_text(encoding="utf-8"))["puzzles"]}
    boards = [controls["positive_lp_control"], *controls["control_sets"]["unresolved_with_no_lp_eliminations"]]
    by_attempt = {board["generation_attempt"]: board for board in boards}
    order = list(PILOT) if args.pilot else [*PILOT, *(attempt for attempt in sorted(by_attempt) if attempt not in PILOT)]
    puzzles = [analyze(by_attempt[attempt], reports[attempt]) for attempt in order]
    stalled = [puzzle for puzzle in puzzles if puzzle["generation_attempt"] != PILOT[0]]
    summary = {
        "previously_unresolved_boards": len(stalled),
        "fully_determined_by_lift": sum(puzzle["unresolved_after"] == 0 for puzzle in stalled),
        "newly_fixed_cells_over_baseline": sum(puzzle["unresolved_before"] - puzzle["unresolved_after"]
                                               for puzzle in stalled),
        "new_eliminations_over_baseline": sum(puzzle["new_eliminations_over_baseline"] for puzzle in stalled),
        "archived_fractional_points_excluded": sum(bool(puzzle["excluded_baseline_witness_coordinates"])
                                                    for puzzle in stalled),
        "projection_round_counts": [len(puzzle["passes"]) for puzzle in stalled],
    }
    print(json.dumps({"controls": CONTROLS.name, "direct_limit_seconds": DIRECT_LIMIT_SECONDS,
                      "summary": summary, "puzzles": puzzles}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
