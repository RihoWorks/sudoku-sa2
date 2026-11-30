"""Effective dimension of the relaxation's uncertainty along a trajectory (step 30, descriptive).

Question (committed before running): is the uncertainty of the intermediate relaxations
concentrated in a few directions or spread over many, and does that differ between a board with a
short proof (#219: ids proved it with 13 anchors in step 26) and a board whose proof seems long
(#196: ids failed in step 26; group-sparse duals use ~220 of 232 anchors)? No hypothesis with a
threshold; descriptive measurement only.

For each board, the anchors of its step 26 ids run are added in their recorded order; after k of
them (k = 0, 5, 10, 15, 20, as far as the run went) the model keys_for(rows, first k) is solved
with 32 random Gaussian objectives on the candidate columns (Random seed 0..31, zero on pairs).
From the 32 candidate vectors: covariance spectrum, participation ratio (sum l)^2 / sum l^2, total
variance (trace), share of the top 5 eigenvalues, and stability: largest principal angle between
the top-5 subspaces of points 0-15 and 16-31.
The full lift itself has a single feasible x (step 29), so its covariance is zero and not measured.
"""

from sudoku_lp.paths import artifact
import json
from pathlib import Path

import numpy as np
from scipy.linalg import subspace_angles

from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from lp_blind_lookahead_experiment import solve
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows
from lp_full_sa2_check import records

BOARDS = (219, 196)
STEPS = (0, 5, 10, 15, 20)
POINTS = 32


def spectrum(points):
    centred = points - points.mean(axis=0)
    values = np.clip(np.linalg.svd(centred, compute_uv=False) ** 2 / len(points), 0, None)
    return values, centred


def top_subspace(points, k=5):
    centred = points - points.mean(axis=0)
    _, _, vt = np.linalg.svd(centred, full_matrices=False)
    return vt[:k].T


def main():
    runs = json.loads(artifact("lp_portfolio_benchmark.json").read_text(encoding="utf-8"))["results"]
    report = {"note": __doc__.strip(), "boards": []}
    for board in BOARDS:
        run = next(r for r in runs if r["line"] == board and r["variant"] == "ids")
        record = records()[board]
        rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        index = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
        order = [index[label] for step in run["sequence"] for label in step]
        size = len(rows.candidates)
        entry = {"board": board, "ids_proved": run["exact_dual"], "ids_anchors": run["anchors"], "states": []}
        for k in (s for s in STEPS if s <= len(order)):
            model = rows.assemble(keys_for(rows, order[:k]))
            points = []
            for seed in range(POINTS):
                direction = np.random.default_rng(seed).standard_normal(size)
                cost = np.concatenate((direction, np.zeros(len(model[2]))))
                points.append(solve(model, cost, 1e9).x[:size])
            points = np.array(points)
            values, _ = spectrum(points)
            total = float(values.sum())
            state = {"anchors": k, "total_variance": total,
                     "participation_ratio": float(total ** 2 / (values ** 2).sum()) if total > 0 else 0.0,
                     "top5_share": float(values[:5].sum() / total) if total > 0 else None,
                     "distinct_points": int(len({tuple(np.round(p, 6)) for p in points})),
                     "eigenvalues_top10": [float(v) for v in values[:10]]}
            if total > 0:
                angles = subspace_angles(top_subspace(points[:16]), top_subspace(points[16:]))
                state["max_principal_angle_deg_top5"] = float(np.degrees(angles.max()))
            entry["states"].append(state)
            print(board, k, {key: (round(v, 3) if isinstance(v, float) else v) for key, v in state.items()
                             if key != "eigenvalues_top10"}, flush=True)
        report["boards"].append(entry)
    artifact("lp_covariance_dimension.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8",
                                                       newline="\n")


if __name__ == "__main__":
    main()
