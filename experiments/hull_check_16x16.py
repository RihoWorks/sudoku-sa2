"""Step 43c: is the fractional SA-2 scout point of a multi-solution 16 × 16 board inside conv(S)?

Board: results/step43/scaled16_minus_r7c15.sdk.txt (step 43b, >= 10 completions). Steps, each
written as one JSONL line to results/step43/hull_check.jsonl when it finishes:
  1. preprocessing exactly as in the pipeline (propagation, strong rules, LP conditioning);
  2. all completions S by MILP with no-good cuts (classification only, not part of any proof);
  3. the var_low ordering from the 128 base points, then the full lift (all anchors) and its
     seed-0 scout LP, as in the step 43b pipeline run;
  4. comparison: the scout cost c is minimized by the LP over the lift; min over S of c . x is
     exact (integers). LP value < min_S c . x  =>  the scout point is outside conv(S), i.e. the
     SA-2 projection is strictly larger than the convex hull of the completions;
  5. if S is complete: the L1 distance of the scout point from conv(S) (an LP over the weights).

Usage from the repository root (one process, nothing heavy alongside):
    python experiments/hull_check_16x16.py [--limit 5000]
"""

from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from time import perf_counter, strftime

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csr_matrix, hstack, identity, vstack

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lp_doubling import lp, scout_cost  # noqa: E402
from lp_lowvar_pipeline import base_points, make_order  # noqa: E402
from sudoku_lp.board import Board  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_experiment import propagate  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains  # noqa: E402

BOARD_FILE = Path("results/step43/scaled16_minus_r7c15.sdk.txt")
LOG = Path("results/step43/hull_check.jsonl")


def note(**event):
    line = json.dumps({"time": strftime("%Y-%m-%d %H:%M:%S"), **event})
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(line + "\n")


def enumerate_completions(rows, limit):
    """All 0/1 points of the base model (one equality per active group), up to ``limit``."""
    matrix, rhs, _ = rows.assemble(keys_for(rows, []))
    size = matrix.shape[1]
    constraints = [LinearConstraint(matrix, rhs, rhs)]
    found = []
    while len(found) < limit:
        result = milp(np.zeros(size), constraints=constraints, integrality=np.ones(size), bounds=Bounds(0, 1))
        if result.status == 2:
            break
        if result.status != 0:
            raise RuntimeError(f"MILP status {result.status}: {result.message}")
        x = np.round(result.x).astype(int)
        if not np.array_equal(matrix @ x, rhs):
            raise RuntimeError("MILP point violates a group equation")
        found.append(x)
        constraints.append(LinearConstraint(csr_matrix(x.reshape(1, -1)), -np.inf, int(x.sum()) - 1))
    return np.array(found)


def hull_distance(points, target):
    """min ||sum_s w_s s - target||_1 over weights w >= 0 with sum w = 1 (an LP)."""
    k, n = points.shape
    # variables: w (k), plus (n), minus (n);  S^T w + plus - minus = target, sum w = 1
    a_eq = vstack([hstack([csr_matrix(points.T), identity(n), -identity(n)]),
                   hstack([csr_matrix(np.ones((1, k))), csr_matrix((1, 2 * n))])])
    b_eq = np.concatenate([target, [1.0]])
    cost = np.concatenate([np.zeros(k), np.ones(2 * n)])
    result = linprog(cost, A_eq=a_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    if result.status != 0:
        raise RuntimeError(f"Hull LP status {result.status}: {result.message}")
    return float(result.fun)


def main():
    parser = ArgumentParser()
    parser.add_argument("--limit", type=int, default=5000)
    args = parser.parse_args()
    board = Board(16)
    lines = BOARD_FILE.read_text(encoding="utf-8").splitlines()
    givens = board.decode("".join(line.strip() for line in lines if not line.startswith("#")))
    started = perf_counter()
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    singles = propagate(clues, units=board.units, peers=board.peers, digits=board.digits)
    strong = stronger_domains(singles, use_matching=True, units=board.units, peers=board.peers,
                              digits=board.digits, overlaps=board.overlaps)
    domains, _ = project_by_conditioning(strong, matrix_builder=board.build_matrix, label=board.label)
    rows = Rows.from_domains(domains, matrix_builder=board.build_matrix)
    size = len(rows.candidates)
    note(event="preprocessing", open_cells=sum(len(d) > 1 for d in domains), candidates=size,
         seconds=round(perf_counter() - started, 1))

    t = perf_counter()
    completions = enumerate_completions(rows, args.limit)
    complete = len(completions) < args.limit
    note(event="completions", count=len(completions), complete=complete, seconds=round(perf_counter() - t, 1))

    t = perf_counter()
    order = make_order(base_points(rows), "var_low")
    keys = keys_for(rows, order)
    model = rows.assemble(keys)
    cost = scout_cost(size, len(model[2]))
    note(event="lift_built", rows=model[0].shape[0], columns=model[0].shape[1], seconds=round(perf_counter() - t, 1))

    t = perf_counter()
    result = lp(cost, model)
    point = result.x[:size]
    fractional = int(np.sum((point > 1e-6) & (point < 1 - 1e-6)))
    note(event="scout_lp", value=float(result.fun), fractional_candidates=fractional,
         seconds=round(perf_counter() - t, 1))

    values = completions @ cost[:size]
    best = int(values.min())
    note(event="comparison", lp_value=float(result.fun), min_over_completions=best,
         gap=best - float(result.fun), completions_at_min=int(np.sum(values == best)),
         outside_hull=bool(float(result.fun) < best - 1e-6))
    if complete:
        distance = hull_distance(completions.astype(float), point)
        note(event="hull_distance", l1=distance)
    np.save(LOG.with_name("hull_check_point.npy"), point)


if __name__ == "__main__":
    main()
