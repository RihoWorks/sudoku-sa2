"""How small can a proof be on a board that the lookahead search could not prove? (step 30)

Pre-registered before the first run (step 30 of RESEARCH_LOG.md). Board #196, whose full degree-2
lift has an exact proof (step 29) while every lookahead variant failed (steps 16, 19, 26).

Group-sparse dual: among all optimal duals of the full-lift uniqueness LP, minimise a weighted sum
of per-anchor magnitudes, a convex surrogate of the number of anchors a proof uses:
    min sum_a w_a t_a  s.t.  A_T'y = c_T,  A_N'y <= c_N,  |y_r| <= t_anchor(r)  for anchor rows r
(base rows are not penalised). Any feasible y is an optimal dual (dual objective b'y = c'x* = 0).
HiGHS IPM with crossover (a vertex is sparser than an interior point). Reweighting: round 0 uses
w_a = 1, later rounds w_a = 1 / (t_a + 1e-3) from the previous round (at most three rounds).
After each round the anchors with t_a > 1e-6 form the set S; the model keys_for(rows, S) is solved
for the maximum wrong mass, and if it is numerically zero its dual is made exact (rationalisation,
else the strict-slack method of step 29) and checked with verify_and_select.
H1: some round yields an S with at most 48 anchors (the lookahead anchor limit) whose model has an
    exact zero proof.
Reported descriptively: |S| per round, wrong mass of each S model, size of the exact proof.
If |S| stays near the 232 candidates, a short proof is not found by this surrogate (which does not
show that none exists).

Amendment 1 (after round 0 gave 220 anchors in 2 171 s and the run was stopped on the user's
request during the subset check): the subset check, which for 220 anchors is nearly the full lift
and was running without a time limit, is skipped when |S| > 48 (H1 only concerns |S| <= 48) and has
a 3600 s limit otherwise; y and t are saved after every round. Round 0 is rerun from scratch.

Amendment 2 (step 31b, after rounds 0-2 gave 220, 172, 135 anchors): on the user's request the
reweighting continues from the round-2 weights for rounds 3-5 (--continue-from, --first-round 3,
--rounds 3), and the last set is checked exactly whatever its size (--certify-last), giving an
exact upper bound on the number of anchors a proof of #196 needs.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402
from scipy.sparse import csr_matrix, hstack, vstack  # noqa: E402

from sudoku_lp.analyze_adaptive_structure import verify_and_select  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_benchmark_external import exact_zero_dual  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402
from lp_full_sa2_check import records  # noqa: E402
from sudoku_lp.lp_strict_dual import exact_certificate, solution_support, strict_slack_dual_robust  # noqa: E402

THRESHOLD = 1e-6
ROUNDS = 3
LIMIT = 48


def group_sparse_dual(matrix, cost, support, keys, size, weights, time_limit):
    import highspy
    transposed = matrix.T.tocsr()
    tight, loose = np.flatnonzero(support), np.flatnonzero(support == 0)
    m = matrix.shape[0]
    anchor_rows = np.array([r for r, key in enumerate(keys) if key[0] is not None])
    anchor_of = np.array([keys[r][0] for r in anchor_rows])
    zeros_t = csr_matrix((len(tight), size))
    zeros_n = csr_matrix((len(loose), size))
    k = len(anchor_rows)
    pick = csr_matrix((np.ones(k), (np.arange(k), anchor_rows)), shape=(k, m))
    group = csr_matrix((np.ones(k), (np.arange(k), anchor_of)), shape=(k, size))
    blocks = vstack([hstack([transposed[tight], zeros_t]), hstack([transposed[loose], zeros_n]),
                     hstack([pick, -group]), hstack([-pick, -group])], format="csr")
    inf = highspy.kHighsInf
    lower = np.concatenate((cost[tight], np.full(len(loose) + 2 * k, -inf))).astype(float)
    upper = np.concatenate((cost[tight], cost[loose], np.zeros(2 * k))).astype(float)
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("solver", "ipm")
    h.setOptionValue("run_crossover", "on")
    h.setOptionValue("time_limit", float(time_limit))
    h.addVars(m + size, np.concatenate((np.full(m, -inf), np.zeros(size))), np.full(m + size, inf))
    h.changeColsCost(m + size, np.arange(m + size, dtype=np.int32), np.concatenate((np.zeros(m), weights)).astype(float))
    h.addRows(blocks.shape[0], lower, upper, blocks.nnz, blocks.indptr.astype(np.int32),
              blocks.indices.astype(np.int32), blocks.data.astype(float))
    h.run()
    status = h.modelStatusToString(h.getModelStatus())
    values = np.array(h.getSolution().col_value)
    if len(values) != m + size:
        return None, None, status
    return values[:m], values[m:], status


def check_subset(rows, solution, anchors):
    keys = keys_for(rows, anchors)
    matrix, rhs, pairs = rows.assemble(keys)
    cost = exact_feasible(rows, (matrix, rhs, pairs), solution)
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": 3600})
    out = {"rows": matrix.shape[0], "pair_variables": len(pairs), "status": int(result.status),
           "wrong_mass": None if result.fun is None else float(-result.fun)}
    if result.status != 0 or -result.fun > 1e-7:
        return out, None
    certificate, method = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost), "rationalized_highs_dual"
    if certificate is None:
        support = solution_support(cost, pairs, len(rows.candidates))
        y, info = strict_slack_dual_robust(matrix, cost, support, time_limit=3600)
        out["strict_slack"] = info
        if y is not None and info["delta"] > 1e-9:
            certificate, diagnostics = exact_certificate(matrix, cost, support, y)
            out["exact_step"], method = diagnostics, "strict_slack"
    if certificate is None:
        return out, None
    verify_and_select(rows, keys, certificate, solution)
    out.update(exact=True, method=method, nonzero_dual_rows=len(certificate))
    return out, certificate


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--board", type=int, default=196)
    parser.add_argument("--output", type=artifact, required=True)
    parser.add_argument("--time-limit", type=float, default=7200)
    parser.add_argument("--continue-from", type=Path, help="round npz whose t gives the next weights")
    parser.add_argument("--first-round", type=int, default=0)
    parser.add_argument("--rounds", type=int, default=ROUNDS)
    parser.add_argument("--certify-last", action="store_true", help="exact check of the last set whatever its size")
    args = parser.parse_args()
    record = records()[args.board]
    rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
    solution = decode(record["solution"])
    size = len(rows.candidates)
    keys = keys_for(rows, range(size))
    matrix, rhs, pairs = rows.assemble(keys)
    cost = exact_feasible(rows, (matrix, rhs, pairs), solution)
    support = solution_support(cost, pairs, size)
    weights = np.ones(size)
    if args.continue_from:
        weights = 1.0 / (np.load(args.continue_from)["t"] + 1e-3)
    report = {"board": args.board, "candidates": size, "rounds": []}
    last_round = args.first_round + args.rounds - 1
    for round_index in range(args.first_round, last_round + 1):
        started = perf_counter()
        y, t, status = group_sparse_dual(matrix, cost, support, keys, size, weights, args.time_limit)
        entry = {"round": round_index, "status": status, "lp_seconds": perf_counter() - started}
        if t is None:
            report["rounds"].append(entry)
            break
        chosen = sorted(int(a) for a in np.flatnonzero(t > THRESHOLD))
        entry.update(anchors=len(chosen), anchor_labels=[candidate_label(*rows.candidates[a]) for a in chosen],
                     objective=float(weights @ t), largest_t=float(t.max()))
        print(f"round {round_index}: {status}, {len(chosen)} anchors, {entry['lp_seconds']:.0f} s", file=sys.stderr, flush=True)
        np.savez_compressed(args.output.with_name(f"{args.output.stem}_round{round_index}.npz"), y=y, t=t)
        report["rounds"].append(entry)
        args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
        if len(chosen) > LIMIT and not (args.certify_last and round_index == last_round):
            check, certificate = {"skipped": f"more than {LIMIT} anchors"}, None
        else:
            check, certificate = check_subset(rows, solution, chosen)
        entry["subset_check"] = check
        if certificate is not None:
            entry["zero_dual"] = certificate
        args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"  subset: {check.get('wrong_mass')}, exact={check.get('exact', False)}", file=sys.stderr, flush=True)
        weights = 1.0 / (t + 1e-3)
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
