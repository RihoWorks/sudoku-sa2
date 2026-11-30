"""Look for an exact fractional point by pinning one false candidate."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.analyze_adaptive_structure import domains_for, load
from sudoku_lp.lp_benchmark_external import exact_witness
from sudoku_lp.lp_experiment_9x9 import build_matrix, candidate_label, completions
from sudoku_lp.lp_experiment_quadratic_9x9 import build_quadratic_lift, candidate_list, project_by_conditioning
from sudoku_lp.lp_experiment_rules_9x9 import decode


def probe(dataset, line, limit):
    case = next(puzzle for puzzle in load(f"lp_external_{dataset}.json")["results"] if puzzle["line"] == line)
    givens = decode(case["givens"])
    solutions = completions(givens, limit=2)
    if solutions != [decode(case["reference_solution"])]:
        raise RuntimeError("The case did not have the expected unique solution")
    solution, = solutions
    domains, passes = project_by_conditioning(domains_for(givens))
    candidates = candidate_list(domains)
    ordinary, _ = build_matrix(candidates)
    cost = np.array([-int(solution[cell] != digit) for cell, digit in candidates])
    ordinary_point = linprog(cost, A_eq=ordinary, b_eq=np.ones(ordinary.shape[0]), method="highs")
    if not ordinary_point.success:
        raise RuntimeError("The base LP did not return a point")
    target = max((index for index, value in enumerate(cost) if value < 0), key=ordinary_point.x.__getitem__)
    active, pairs, matrix, rhs = build_quadratic_lift(domains)
    index = active.index(candidates[target])
    bounds = [(0, None)] * matrix.shape[1]
    bounds[index] = (1 / 16, None)
    lifted = linprog(np.zeros(matrix.shape[1]), A_eq=matrix, b_eq=rhs, bounds=bounds, method="highs",
                     options={"time_limit": limit})
    witness = None
    if lifted.success:
        wrong = [col for col, (cell, digit) in enumerate(active) if digit != solution[cell]]
        witness = exact_witness(lifted.x, matrix, rhs, wrong)
    return {"dataset": dataset, "line": line, "unique_solution_rechecked": True,
            "conditional_passes": len(passes), "target": candidate_label(*candidates[target]),
            "target_base_lp_weight": float(ordinary_point.x[target]), "target_lower_bound": "1/16",
            "lift_rows": matrix.shape[0], "lift_pairs": len(pairs), "status": int(lifted.status),
            "message": lifted.message, "exact_fractional_witness": witness}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--time-limit", type=float, default=15)
    parser.add_argument("--output", type=artifact)
    args = parser.parse_args()
    if args.time_limit <= 0:
        parser.error("Time limit must be positive")
    results = [probe(dataset, line, args.time_limit) for dataset, line in (("hardest", 6), ("forum", 2))]
    output = json.dumps({"time_limit_seconds_per_probe": args.time_limit, "results": results}, indent=2)
    if args.output is None:
        print(output)
    else:
        args.output.write_text(output + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
