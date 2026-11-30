"""Step 27a probe: rank anchors by the absolute full-lift dual mass and solve the top-k models.

Usage: python lp_full_sa2_rank_probe.py BOARD K1 K2 ... (exploratory, run once on #196)
"""
import sys
sys.path.insert(0, ".")
from time import perf_counter
import numpy as np
from scipy.optimize import linprog
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible
from sudoku_lp.lp_experiment_rules_9x9 import decode
from lp_full_sa2_check import PACKAGE_DIR, records
n = int(sys.argv[1])
rec = records()[n]
rows = Rows.from_domains([{int(d) - 1 for d in x} for x in rec["domains_after_certified_zeros"]])
sol = decode(rec["solution"])
full = keys_for(rows, range(len(rows.candidates)))
dual = np.load(PACKAGE_DIR / f"forum1106_{n}_full_solve.npz")["dual"]
mass = np.zeros(len(rows.candidates))
for r, v in enumerate(dual):
    a = full[r][0]
    if a is not None:
        mass[a] += abs(v)
order = list(np.argsort(-mass))
print("mass top", np.round(mass[order[:5]], 3), "nonzero anchors", int((mass > 1e-7).sum()), flush=True)
for k in map(int, sys.argv[2:]):
    t = perf_counter()
    keys = keys_for(rows, order[:k]); model = rows.assemble(keys); A, b, p = model
    c = exact_feasible(rows, model, sol)
    r = linprog(c, A_eq=A, b_eq=b, method="highs-ds")
    w = -r.fun
    ex = exact_zero_dual(r.eqlin.marginals, A, b, c) if w < 1e-9 else None
    print(k, A.shape, "wrong", w, "exact", ex is not None, round(perf_counter() - t, 1), flush=True)
    if ex is not None:
        break
