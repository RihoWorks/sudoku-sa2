"""Exploratory follow-up of step 28 (not pre-registered): recall@k curves for larger k.

Same features, labels, leave-one-board-out kNN and baselines as lp_vector_prefilter.py analyze;
only the list of k differs. Run after the pre-registered analysis was seen.
"""

from sudoku_lp.paths import artifact
import json

import numpy as np

from lp_vector_prefilter import FEATURE_FILE, FLAT, K_NEIGHBOURS, USEFUL, ROOT, random_recall, zscore

KS = (10, 20, 30, 40, 60, 80, 120)


def main():
    data = np.load(FEATURE_FILE)
    meta = json.loads(str(data["meta"]))
    rounds = []
    for m in meta:
        for i in range(len(m["rounds"])):
            gain = data[f"b{m['board']}_r{i}_gain"]
            if gain.max() <= FLAT:
                continue
            x = zscore(data[f"b{m['board']}_r{i}_x"])
            norm = np.linalg.norm(x, axis=1, keepdims=True)
            rounds.append({"board": m["board"], "group": m["group"], "gain": gain, "prio": data[f"b{m['board']}_r{i}_prio"],
                           "unit": x / np.where(norm > 0, norm, 1), "useful": gain >= USEFUL * gain.max()})
    hits = {name: {k: [] for k in KS} for name in ("knn", "prio", "random")}
    groups = []
    for board in sorted({r["board"] for r in rounds}):
        train = [r for r in rounds if r["board"] != board]
        train_x = np.vstack([r["unit"] for r in train])
        train_y = np.concatenate([r["useful"] for r in train]).astype(float)
        for r in (r for r in rounds if r["board"] == board):
            similarity = r["unit"] @ train_x.T
            nearest = np.argpartition(-similarity, K_NEIGHBOURS, axis=1)[:, :K_NEIGHBOURS]
            score = train_y[nearest].mean(axis=1)
            knn_order = np.lexsort((r["prio"], -score))
            prio_order = np.argsort(r["prio"])
            n, u = len(r["gain"]), int(r["useful"].sum())
            groups.append(r["group"])
            for k in KS:
                hits["knn"][k].append(bool(r["useful"][knn_order[:k]].any()))
                hits["prio"][k].append(bool(r["useful"][prio_order[:k]].any()))
                hits["random"][k].append(random_recall(n, u, k))
    report = {"note": __doc__.strip(), "rounds": len(groups)}
    for scope in ("all", "B", "C"):
        mask = [scope == "all" or g == scope for g in groups]
        report[scope] = {name: {k: float(np.mean([h for h, keep in zip(v[k], mask) if keep])) for k in KS}
                         for name, v in hits.items()}
    artifact("lp_vector_prefilter_curve.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8",
                                                         newline="\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
