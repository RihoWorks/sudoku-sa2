"""Certify a conditional-test stall by lifting each candidate to one in the base LP."""

from sudoku_lp.paths import artifact, artifact_glob
from fractions import Fraction
import json

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.lp_benchmark_external import ROOT, SYMBOLS
from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS, build_matrix, verify_point
from sudoku_lp.lp_experiment_quadratic_9x9 import build_quadratic_lift, candidate_list, project_by_conditioning
from sudoku_lp.lp_experiment_rules_9x9 import decode, stronger_domains


def verify_stall(case):
    givens = decode(case["givens"])
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    initial = propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS)
    domains, passes = project_by_conditioning(stronger_domains(initial, use_matching=True))
    if sum(len(domain) > 1 for domain in domains) != case["open_after_conditioning"]:
        raise RuntimeError("The stalled domain count changed")
    if [len(item["strict_upper_bounds_in_current_linear_relaxation"]) for item in passes] != (
        case["conditioning_eliminations_by_pass"]
    ):
        raise RuntimeError("The stalled elimination counts changed")
    candidates = candidate_list(domains)
    matrix, constraints = build_matrix(candidates)
    rhs = np.ones(matrix.shape[0])
    objective = np.zeros(len(candidates))
    bounds = [(0, None)] * len(candidates)
    count = 0
    for index, (cell, _) in enumerate(candidates):
        if len(domains[cell]) == 1:
            continue
        bounds[index] = (1, 1)
        result = linprog(objective, A_eq=matrix, b_eq=rhs, bounds=bounds, method="highs")
        bounds[index] = (0, None)
        if not result.success or verify_point(result.x, constraints)[index] != 1:
            raise RuntimeError(f"{case['dataset']} #{case['line']}, {candidates[index]}: {result.message}")
        count += 1
    return {"dataset": case["dataset"], "line": case["line"], "unresolved_cells": case["open_after_conditioning"],
            "candidates_with_exact_witness_at_one": count}


def main():
    cases = []
    for dataset in ("hardest", "forum"):
        report = json.loads(artifact(f"lp_external_{dataset}.json").read_text(encoding="utf-8"))
        cases.extend(case for case in report["results"] if case["open_after_conditioning"])
    stalls = [verify_stall(case) for case in cases]
    certified = []
    for path in sorted(artifact_glob("lp_external_*_reduced.json")):
        case = json.loads(path.read_text(encoding="utf-8"))["results"][0]
        if "exact_zero_dual_nonzeros" in case["lift"]:
            certified.append(verify_saved_dual(case))
    print(json.dumps({"conditional_stalls": stalls, "verified_saved_lift_certificates": certified}, indent=2))


def verify_saved_dual(case):
    clues = {cell: digit for cell, digit in enumerate(decode(case["givens"])) if digit >= 0}
    initial = propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS)
    domains, _ = project_by_conditioning(stronger_domains(initial, use_matching=True))
    stored = case["lift"]["domains_after_certified_zeros"]
    if stored != ["".join(SYMBOLS[digit] for digit in sorted(domain)) for domain in domains]:
        raise RuntimeError("Stored dual certificate uses different domains")
    candidates, pairs, matrix, rhs = build_quadratic_lift(domains)
    solution = decode(case["reference_solution"])
    primal = [int(solution[cell] == digit) for cell, digit in candidates]
    rank_one = np.array(primal + [primal[a] * primal[b] for a, b in pairs], dtype=np.int64)
    if not np.array_equal(matrix @ rank_one, rhs):
        raise RuntimeError("Saved exact lift is infeasible")
    cost = [value - 1 for value in primal] + [0] * len(pairs)
    saved = case["lift"]["exact_zero_dual_nonzeros"]
    dual = {row: Fraction(value) for row, value in saved}
    if len(dual) != len(saved) or any(not 0 <= row < len(rhs) for row in dual):
        raise RuntimeError("Saved dual has invalid row indices")
    if sum(value * int(rhs[row]) for row, value in dual.items()) != 0:
        raise RuntimeError("Saved dual objective is nonzero")
    columns = matrix.tocsc()
    for start, end, target in zip(columns.indptr[:-1], columns.indptr[1:], cost):
        value = sum(int(weight) * dual.get(row, 0) for row, weight in
                    zip(columns.indices[start:end].tolist(), columns.data[start:end].tolist()))
        if value > target:
            raise RuntimeError("Saved dual is infeasible")
    return {"dataset": case["dataset"], "line": case["line"], "dual_nonzeros": len(dual)}


if __name__ == "__main__":
    main()
