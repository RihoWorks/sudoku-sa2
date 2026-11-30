"""Stability of covariance-derived quantities versus sample size (step 30, descriptive).

Question (committed before running): which covariance-derived quantities become stable as the
number of random-objective LP points grows? Same boards, trajectories and point generation as
lp_covariance_dimension.py; states: #219 after 0, 5, 10 anchors; #196 after 0, 10, 20 anchors.
For n = 16, 32, 64, 128 two independent samples of n points (seeds 0..n-1 and 1000..1000+n-1)
are compared:
  subspace     all five principal angles between the top-5 subspaces (degrees)
  first axis   |cos| between the first eigenvectors
  spectrum     mean relative difference of the top-10 eigenvalues
  scores       s_i = sum_{j<=5} l_j v_ij^2 and the plain variance C_ii: Spearman correlation between
               the two samples and the overlap of their top-20 candidates
Isotropic Gaussian samples of the same shape give the null for every quantity.
Descriptive only; no thresholds.
"""

from sudoku_lp.paths import artifact
import json

import numpy as np
from scipy.linalg import subspace_angles
from scipy.stats import spearmanr

from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from lp_blind_lookahead_experiment import solve
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows
from lp_full_sa2_check import records

STATES = {219: (0, 5, 10), 196: (0, 10, 20)}
SIZES = (16, 32, 64, 128)
K = 5


def decompose(points):
    centred = points - points.mean(axis=0)
    _, s, vt = np.linalg.svd(centred, full_matrices=False)
    return s ** 2 / len(points), vt


def compare(a, b):
    la, va = decompose(a)
    lb, vb = decompose(b)
    angles = np.degrees(subspace_angles(va[:K].T, vb[:K].T))
    score_a = (la[:K, None] * va[:K] ** 2).sum(axis=0)
    score_b = (lb[:K, None] * vb[:K] ** 2).sum(axis=0)
    var_a, var_b = a.var(axis=0), b.var(axis=0)
    top = lambda x: set(np.argsort(-x)[:20].tolist())  # noqa: E731
    return {"principal_angles_deg": sorted(float(x) for x in angles),
            "first_axis_abs_cos": float(abs(va[0] @ vb[0])),
            "spectrum_rel_diff_top10": float(np.mean(np.abs(la[:10] - lb[:10]) / ((la[:10] + lb[:10]) / 2))),
            "score_spearman": float(spearmanr(score_a, score_b)[0]),
            "score_top20_overlap": len(top(score_a) & top(score_b)),
            "variance_spearman": float(spearmanr(var_a, var_b)[0]),
            "variance_top20_overlap": len(top(var_a) & top(var_b))}


def points_for(model, size, seeds):
    out = []
    for seed in seeds:
        direction = np.random.default_rng(seed).standard_normal(size)
        out.append(solve(model, np.concatenate((direction, np.zeros(len(model[2])))), 1e9).x[:size])
    return np.array(out)


def main():
    runs = json.loads(artifact("lp_portfolio_benchmark.json").read_text(encoding="utf-8"))["results"]
    report = {"note": __doc__.strip(), "states": []}
    for board, steps in STATES.items():
        run = next(r for r in runs if r["line"] == board and r["variant"] == "ids")
        record = records()[board]
        rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        index = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
        order = [index[label] for step in run["sequence"] for label in step]
        size = len(rows.candidates)
        for k in steps:
            model = rows.assemble(keys_for(rows, order[:k]))
            first = points_for(model, size, range(max(SIZES)))
            second = points_for(model, size, range(1000, 1000 + max(SIZES)))
            for n in SIZES:
                rng = np.random.default_rng(n)
                entry = {"board": board, "anchors": k, "n": n, "observed": compare(first[:n], second[:n]),
                         "isotropic_null": compare(rng.standard_normal((n, size)), rng.standard_normal((n, size)))}
                report["states"].append(entry)
                o, z = entry["observed"], entry["isotropic_null"]
                print(board, k, n, "angles", [round(x) for x in o["principal_angles_deg"]],
                      "cos1 %.2f" % o["first_axis_abs_cos"], "spec %.2f" % o["spectrum_rel_diff_top10"],
                      "s_rho %.2f top20 %d" % (o["score_spearman"], o["score_top20_overlap"]),
                      "var_rho %.2f top20 %d" % (o["variance_spearman"], o["variance_top20_overlap"]),
                      "| null angles", [round(x) for x in z["principal_angles_deg"]],
                      "s_rho %.2f" % z["score_spearman"], flush=True)
    artifact("lp_covariance_stability.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8",
                                                       newline="\n")


if __name__ == "__main__":
    main()
