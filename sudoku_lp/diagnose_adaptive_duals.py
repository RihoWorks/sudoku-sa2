"""Recheck the two seed runs whose numerical duals did not give a proof."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, vstack

from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, Rows, adaptive


def check_dual(matrix, rhs, cost, values):
    columns = matrix.tocsc()
    attempts = []
    for limit in (10_000, 100_000, 1_000_000):
        dual = [Fraction(float(value)).limit_denominator(limit) for value in values]
        residuals = [sum(int(value) * dual[row] for row, value in
                         zip(columns.indices[start:end], columns.data[start:end])) - int(target)
                     for start, end, target in zip(columns.indptr[:-1], columns.indptr[1:], cost)]
        attempts.append({"denominator_limit": limit,
                         "dual_objective": str(sum(dual[row] for row in np.flatnonzero(rhs))),
                         "violated_columns": sum(value > 0 for value in residuals),
                         "max_column_violation": float(max(residuals))})
    return attempts


def recover_on_support(matrix, rhs, cost, active, known_tight):
    transposed = matrix[active, :].T.tocsr()
    equality = vstack((csr_matrix(rhs[active].reshape(1, -1)), transposed[known_tight, :]), format="csr")
    remaining = np.ones(len(cost), dtype=bool)
    remaining[known_tight] = False
    inequalities = transposed[remaining, :]
    result = linprog(np.ones(2 * len(active)), A_ub=hstack((inequalities, -inequalities), format="csr"),
                     b_ub=cost[remaining], A_eq=hstack((equality, -equality), format="csr"),
                     b_eq=np.concatenate(([0], cost[known_tight])), method="highs",
                     options={"time_limit": 15})
    recovered = {"status": int(result.status), "support_rows": len(active)}
    if result.success:
        y = np.zeros(len(rhs))
        y[active] = result.x[:len(active)] - result.x[len(active):]
        exact = exact_zero_dual(y, matrix, rhs, cost)
        recovered["exact_certificate_rows"] = len(exact) if exact is not None else None
        if exact is not None:
            recovered["exact_certificate"] = exact
        recovered["rationalization"] = check_dual(matrix, rhs, cost, y)
    return recovered


def recover(matrix, rhs, cost, original_dual, rank_one):
    # Find a different dual on the same zero-objective face. The second
    # attempt explicitly fixes the columns known to be tight by slackness.
    active = np.flatnonzero(np.abs(original_dual) > 1e-8)
    l1 = recover_on_support(matrix, rhs, cost, active, np.array([], dtype=int))
    diagnostic = {"original_rationalization": check_dual(matrix, rhs, cost, original_dual), "l1_recovery": l1}
    if l1.get("exact_certificate_rows") is None:
        diagnostic["l1_with_known_tight_columns"] = recover_on_support(matrix, rhs, cost, active,
                                                                        np.flatnonzero(rank_one))
    return diagnostic


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int, choices=(2, 3))
    parser.add_argument("--output", type=artifact)
    parser.add_argument("--proof-output", type=Path)
    args = parser.parse_args()
    source = json.loads(REFERENCE.read_text(encoding="utf-8"))["results"][0]
    rows = Rows.from_domains([{int(digit) - 1 for digit in domain}
                              for domain in source["lift"]["domains_after_certified_zeros"]])
    run = adaptive(rows, None, batch=8, maximum=64, seed=args.seed, diagnostic=recover)
    last = run["rounds"][-1]
    output = json.dumps({"seed": args.seed, "last_round": last}, indent=2)
    if args.output is None:
        print(output)
    else:
        args.output.write_text(output + "\n", encoding="utf-8", newline="\n")
    if args.proof_output is not None:
        details = last.get("dual_diagnostic", {})
        certificate = run["zero_dual"]
        for attempt in ("l1_recovery", "l1_with_known_tight_columns"):
            if certificate is None:
                certificate = details.get(attempt, {}).get("exact_certificate")
        if certificate is None:
            raise RuntimeError("No exact certificate was recovered")
        proof = {**run, "zero_dual": certificate,
                 "rounds": [{key: value for key, value in step.items() if key != "dual_diagnostic"}
                            for step in run["rounds"]]}
        proof["rounds"][-1]["exact_zero_certificate"] = True
        proof["rounds"][-1]["nonzero_dual_rows"] = len(certificate)
        args.proof_output.write_text(json.dumps({"source": REFERENCE.name, "result": proof}, indent=2) + "\n",
                                     encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
