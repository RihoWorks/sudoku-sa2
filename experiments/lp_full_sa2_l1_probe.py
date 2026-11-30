"""Step 27a probe: l1-minimal dual of the full lift with b.y >= -SLACK, then its anchor support.

Usage: python lp_full_sa2_l1_probe.py BOARD SLACK (exploratory, run once on #196 with 1e-9)
"""
import sys
sys.path.insert(0, ".")
from time import perf_counter
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import hstack, vstack, csr_matrix
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible
from sudoku_lp.lp_experiment_rules_9x9 import decode
from lp_full_sa2_check import records
n = int(sys.argv[1]); slack = float(sys.argv[2])
rec = records()[n]
rows = Rows.from_domains([{int(d) - 1 for d in x} for x in rec["domains_after_certified_zeros"]])
sol = decode(rec["solution"])
keys = keys_for(rows, range(len(rows.candidates)))
model = rows.assemble(keys); A, b, pairs = model
c = exact_feasible(rows, model, sol)
m = A.shape[0]
AT = A.T.tocsr()
ub = vstack([hstack([AT, -AT]), csr_matrix(np.concatenate([-b, b]).reshape(1, -1))]).tocsr()
rhs = np.concatenate([c, [slack]])
t = perf_counter()
r = linprog(np.ones(2 * m), A_ub=ub, b_ub=rhs, method="highs-ipm", options={"time_limit": 3000})
print("l1 status", r.status, r.message[:50], round(perf_counter() - t, 1), flush=True)
y = r.x[:m] - r.x[m:]
S = np.flatnonzero(np.abs(y) > 1e-7)
anchors = sorted({keys[i][0] for i in S if keys[i][0] is not None})
print("support rows", len(S), "anchors", len(anchors), "b.y", float(b @ y), "max|y|", float(np.abs(y).max()), flush=True)
sub = keys_for(rows, anchors); model2 = rows.assemble(sub); A2, b2, p2 = model2
c2 = exact_feasible(rows, model2, sol)
r2 = linprog(c2, A_eq=A2, b_eq=b2, method="highs-ds")
ex = exact_zero_dual(r2.eqlin.marginals, A2, b2, c2)
print("sub", A2.shape, "wrong", -r2.fun, "exact", ex is not None, flush=True)
