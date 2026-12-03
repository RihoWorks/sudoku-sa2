"""Step 45b diagnostic: why does group_sparse_dual report Infeasible on the 000146 96-anchor model?

Checks the strict-slack dual against the group-sparse constraints, then reruns group_sparse_dual
with IPM without presolve and with simplex (time limit 3600 s each).
Usage from the repository root: python experiments/group_sparse_diag_000146.py
"""
import sys, json
from time import perf_counter
from pathlib import Path
sys.path.insert(0, r"C:\stuff\sudoku_solver\experiments")
import anchor_minimal_000146 as m
import numpy as np
import lp_group_sparse_dual as g
from sudoku_lp.lp_strict_dual import solution_support, strict_slack_dual_robust
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible
from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning
from lp_lowvar_pipeline import base_points, make_order
B = m.BOARD
corpus = Path(r"C:\stuff\scaled-sudoku-instances")
sidecar = next((corpus / "base" / "16x16").glob(f"chunk-*/{m.NAME}.sdk.json"))
lines = sidecar.with_name(f"{m.NAME}.sdk.txt").read_text(encoding="utf-8").splitlines()
givens = B.decode("".join(l.strip() for l in lines if not l.startswith("#")))
solution = [v - 1 for v in json.loads(sidecar.read_text(encoding="utf-8"))["solution_grid"]]
clues = {c: d for c, d in enumerate(givens) if d >= 0}
singles = propagate(clues, units=B.units, peers=B.peers, digits=B.digits)
strong = stronger_domains(singles, use_matching=True, units=B.units, peers=B.peers, digits=B.digits, overlaps=B.overlaps)
domains, _ = project_by_conditioning(strong, matrix_builder=B.build_matrix, label=B.label)
rows = Rows.from_domains(domains, matrix_builder=B.build_matrix)
order = make_order(base_points(rows), "lowvar_mid")
first = order[:96]
keys = keys_for(rows, first)
model = rows.assemble(keys)
cost = exact_feasible(rows, model, solution)
size = len(rows.candidates)
support = solution_support(cost, model[2], size)
A = model[0]
print("A", A.shape, "nnz", A.nnz, "tight", int(support.sum()), "cost range", float(np.abs(cost).max()), flush=True)
# 1) strict slack y: is it feasible for the group-sparse system?
t0 = perf_counter()
y, info = strict_slack_dual_robust(A, cost, support, time_limit=3600)
print("strict slack", info.get("status"), "delta", info.get("delta"), round(perf_counter() - t0, 1), "s", flush=True)
if y is not None:
    r = A.T @ y - cost
    tight = support.astype(bool)
    print("eq residual max", float(np.abs(r[tight]).max()), "ineq viol max", float(max(r[~tight].max(), 0)), flush=True)
# 2) group sparse with simplex / ipm without presolve
import highspy
orig = highspy.Highs.setOptionValue
for label, extra in (("ipm_nopresolve", {"presolve": "off"}), ("simplex", {"solver": "simplex"})):
    def patched(self, name, value, extra=extra):
        if name == "solver" and "solver" in extra:
            value = extra["solver"]
        r = orig(self, name, value)
        if name == "time_limit":
            for k, v in extra.items():
                if k != "solver":
                    orig(self, k, v)
        return r
    highspy.Highs.setOptionValue = patched
    t0 = perf_counter()
    yy, t, status = g.group_sparse_dual(A, cost, support, keys, size, np.ones(size), 3600)
    n = None if t is None else int((t > 1e-6).sum())
    print(label, status, "anchors", n, round(perf_counter() - t0, 1), "s", flush=True)
    highspy.Highs.setOptionValue = orig
