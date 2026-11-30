"""Which zero-gain anchors become useful after the next anchor is added (step 21)?

Pre-registered before any feature was computed on the activation events (step 21 of RESEARCH_LOG.md).
Only the event counts were looked at beforehand: 185 consecutive scout-round pairs, 32 807 zero-gain
anchors, 2 951 activations.

Data: lp_score_record.jsonl (step 20). An event is an anchor a whose gain was zero (<= 1e-7) in scout
round t, with state S, and which was evaluated again in scout round t+1 after anchor b was added.
It is an activation when its gain in round t+1 is positive. All other events are non-activations.

Part A (offline). Features of the pair (a, b) and of a relative to S + b:
  compatible     a and b share no Sudoku sum row, so b's rows hold the pair variable y_ab
  conflict_jaccard  Jaccard similarity of the conflict neighbourhoods of a and b
  same_cell      a and b are candidates of the same cell
  same_house     the cells of a and b share a row, column or box (different cells)
  distance       shortest path between a and b in the candidate conflict graph
  pairs_with_selected  number of anchors in S + b that are compatible with a
Null model: within each round pair, the activation labels are permuted among that round's
zero-gain anchors (b fixed), 2000 permutations, seed 291130. Feature means of activations are
compared with the permutation distribution; two-sided p < 0.01 / 6 counts as a difference.
The point coordinate x_a in rounds t and t+1 is reported descriptively.
Coverage: for each boolean relation R (compatible, same_cell, same_house, conflict_jaccard > 0,
distance <= 2, pairs_with_selected >= 1) we report recall (activations with R) and cost (zero-gain
anchors with R). H1: structure-guided re-evaluation is worth implementing if some R has recall
>= 90% at cost <= 50%.

Part B (extra LPs). Point-independent set functions: F_c(S) = min c.x over the model of S with the
fixed scout cost c (seed 0, blind) and F_w(S) = maximal wrong mass (reference, diagnostic). Both are
monotone in S. For up to 300 activations and 300 non-activations drawn with seed 291130 we compute
D(a|S) = F(S+a) - F(S) and D(a|S+b). An interaction is D(a|S) <= 1e-7 < D(a|S+b).
H2: at least 50% of the sampled move-based activations are interactions under F_c or F_w.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from collections import deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
from random import Random  # noqa: E402
import sys  # noqa: E402

import numpy as np  # noqa: E402

from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from lp_batch_benchmark import boards  # noqa: E402
from lp_blind_lookahead_experiment import solve  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, conflict_neighborhoods, exact_feasible  # noqa: E402

SEED = 291130
PERMUTATIONS = 2000
SAMPLE = 300
ZERO = 1e-7
FEATURES = ("compatible", "conflict_jaccard", "same_cell", "same_house", "distance", "pairs_with_selected")
RELATIONS = {"compatible": lambda f: f["compatible"], "same_cell": lambda f: f["same_cell"],
             "same_house": lambda f: f["same_house"], "conflict_jaccard>0": lambda f: f["conflict_jaccard"] > 0,
             "distance<=2": lambda f: f["distance"] <= 2, "pairs_with_selected>=1": lambda f: f["pairs_with_selected"] >= 1}


def board_rows():
    out = {}
    for group, dataset, line, domains, reference, _ in boards():
        if group in ("B", "C"):
            out[dataset, line] = (domains, reference)
    return out


def houses(cell):
    row, col = divmod(cell, 9)
    return {("r", row), ("c", col), ("b", 3 * (row // 3) + col // 3)}


def events():
    """Yield one record per (board, round pair) with S, b and the zero-gain anchors."""
    sources = board_rows()
    for board in map(json.loads, artifact("lp_score_record.jsonl").read_text(encoding="utf-8").splitlines()):
        domains, reference = sources[board["dataset"], board["line"]]
        scored = [r for r in board["rounds"] if r["trials"]]
        sequence = [r["added_index"] for r in board["rounds"] if r.get("added_index") is not None]
        for t in range(len(scored) - 1):
            first, second = scored[t], scored[t + 1]
            if first["phase"] != "scout" or second["phase"] != "scout":
                continue
            g0 = {e[0]: e[1] for e in first["trials"]}
            g1 = {e[0]: e[1] for e in second["trials"]}
            zero = [a for a in g0 if g0[a] <= ZERO and a in g1]
            yield {"dataset": board["dataset"], "line": board["line"], "round": t, "domains": domains,
                   "reference": reference, "selected": sequence[:first["anchors"]], "b": first["added_index"],
                   "zero": zero, "activated": [a for a in zero if g1[a] > ZERO]}


class Geometry:
    def __init__(self, domains):
        self.rows = Rows.from_domains(domains)
        self.neighbors = conflict_neighborhoods(self.rows)
        self.distance_cache = {}

    def distances(self, source):
        if source not in self.distance_cache:
            dist = {source: 0}
            queue = deque([source])
            while queue:
                node = queue.popleft()
                for other in self.neighbors[node]:
                    if other not in dist:
                        dist[other] = dist[node] + 1
                        queue.append(other)
            self.distance_cache[source] = dist
        return self.distance_cache[source]

    def features(self, a, b, selected):
        cell_a, cell_b = self.rows.candidates[a][0], self.rows.candidates[b][0]
        na, nb = self.neighbors[a], self.neighbors[b]
        compatible = a != b and b not in na
        union = na | nb
        anchors = list(selected) + [b]
        return {"compatible": compatible, "conflict_jaccard": len(na & nb) / len(union) if union else 0.0,
                "same_cell": cell_a == cell_b, "same_house": cell_a != cell_b and bool(houses(cell_a) & houses(cell_b)),
                "distance": self.distances(b).get(a, 99),
                "pairs_with_selected": sum(1 for s in anchors if s != a and s not in na)}


def part_a():
    rng = np.random.default_rng(SEED)
    geometry = {}
    blocks = []  # per round pair: feature matrix of zero anchors and activation mask
    for event in events():
        key = (event["dataset"], event["line"])
        if key not in geometry:
            geometry[key] = Geometry(event["domains"])
        g = geometry[key]
        feats = [g.features(a, event["b"], event["selected"]) for a in event["zero"]]
        mask = np.array([a in set(event["activated"]) for a in event["zero"]])
        matrix = np.array([[float(f[name]) for name in FEATURES] for f in feats])
        blocks.append((matrix, mask, feats))
    activated_total = sum(int(m.sum()) for _, m, _ in blocks)
    zero_total = sum(len(m) for _, m, _ in blocks)
    observed = sum(mat[m].sum(axis=0) for mat, m, _ in blocks if m.any()) / activated_total
    overall = sum(mat.sum(axis=0) for mat, _, _ in blocks) / zero_total
    null = np.zeros((PERMUTATIONS, len(FEATURES)))
    for i in range(PERMUTATIONS):
        total = np.zeros(len(FEATURES))
        for mat, m, _ in blocks:
            k = int(m.sum())
            if k:
                total += mat[rng.choice(len(m), size=k, replace=False)].sum(axis=0)
        null[i] = total / activated_total
    result = {}
    for j, name in enumerate(FEATURES):
        low = (np.sum(null[:, j] <= observed[j]) + 1) / (PERMUTATIONS + 1)
        high = (np.sum(null[:, j] >= observed[j]) + 1) / (PERMUTATIONS + 1)
        result[name] = {"activated_mean": float(observed[j]), "all_zero_mean": float(overall[j]),
                        "null_mean": float(null[:, j].mean()), "null_p2.5": float(np.percentile(null[:, j], 2.5)),
                        "null_p97.5": float(np.percentile(null[:, j], 97.5)),
                        "p_two_sided": float(min(1.0, 2 * min(low, high))),
                        "different": bool(2 * min(low, high) < 0.01 / len(FEATURES))}
    coverage = {}
    for name, rule in RELATIONS.items():
        hit_act = sum(rule(f) for _, m, feats in blocks for f, act in zip(feats, m) if act)
        hit_all = sum(rule(f) for _, _, feats in blocks for f in feats)
        coverage[name] = {"recall": hit_act / activated_total, "cost": hit_all / zero_total}
    h1 = any(c["recall"] >= 0.9 and c["cost"] <= 0.5 for c in coverage.values())
    return {"round_pairs": len(blocks), "zero_anchors": zero_total, "activations": activated_total,
            "features": result, "coverage": coverage, "H1_structure_guided_worth_it": h1}


def lp_value(rows, anchors, cost_kind, reference, scout):
    model = rows.assemble(keys_for(rows, anchors))
    cost = (np.array(scout + [0] * len(model[2])) if cost_kind == "c" else exact_feasible(rows, model, reference))
    value = float(solve(model, cost, 1e9).fun)
    return value if cost_kind == "c" else -value  # F_c = min c.x ; F_w = max wrong mass


def interaction_job(task):
    dataset, line, domains, reference, selected, b, a = task
    rows = Rows.from_domains(domains)
    rng = Random(0)
    scout = [rng.randint(-100, 100) for _ in rows.candidates]
    out = {}
    for kind in ("c", "w"):
        base = lp_value(rows, selected, kind, reference, scout)
        with_b = lp_value(rows, selected + [b], kind, reference, scout)
        with_a = lp_value(rows, selected + [a], kind, reference, scout)
        with_ab = lp_value(rows, selected + [b, a], kind, reference, scout)
        out[kind] = {"D_a_S": with_a - base, "D_a_Sb": with_ab - with_b}
    return out


def part_b():
    rng = Random(SEED)
    act, non = [], []
    for event in events():
        task = lambda a: (event["dataset"], event["line"], event["domains"], event["reference"],  # noqa: E731
                          list(event["selected"]), event["b"], a)
        act += [task(a) for a in event["activated"]]
        non += [task(a) for a in event["zero"] if a not in set(event["activated"])]
    sample = [("activation", t) for t in rng.sample(act, min(SAMPLE, len(act)))]
    sample += [("control", t) for t in rng.sample(non, min(SAMPLE, len(non)))]
    results = []
    with ProcessPoolExecutor(max_workers=14) as pool:
        futures = {pool.submit(interaction_job, task): (label, task) for label, task in sample}
        for i, future in enumerate(as_completed(futures), 1):
            label, task = futures[future]
            results.append({"label": label, "dataset": task[0], "line": task[1], "b": task[5], "a": task[6],
                            "anchors_before": len(task[4]), **future.result()})
            if i % 50 == 0:
                print(f"{i}/{len(sample)}", file=sys.stderr, flush=True)
    return {"sample": results, "summary": summarize(results)}


def gain(record, kind, key):
    # F_c grows and F_w shrinks as the model is strengthened, so the gain of F_w is -D.
    # The first summary written by part_b used +D for F_w (sign error, see step 21 of the log).
    return record[kind][key] if kind == "c" else -record[kind][key]


def summarize(results):
    summary = {}
    for label in ("activation", "control"):
        rows = [r for r in results if r["label"] == label]
        inter = lambda r, k: gain(r, k, "D_a_S") <= ZERO < gain(r, k, "D_a_Sb")  # noqa: E731
        summary[label] = {"n": len(rows),
                          "interaction_c": sum(inter(r, "c") for r in rows), "interaction_w": sum(inter(r, "w") for r in rows),
                          "interaction_either": sum(inter(r, "c") or inter(r, "w") for r in rows),
                          **{f"{kind}_{a}_to_{b}": sum((gain(r, kind, "D_a_S") > ZERO) == (a == "pos")
                                                       and (gain(r, kind, "D_a_Sb") > ZERO) == (b == "pos") for r in rows)
                             for kind in ("c", "w") for a in ("zero", "pos") for b in ("zero", "pos")},
                          "negative_gains": sum(gain(r, k, key) < -1e-6 for r in rows for k in ("c", "w")
                                                for key in ("D_a_S", "D_a_Sb"))}
    act_n = summary["activation"]["n"]
    summary["H2_genuine_interaction"] = bool(act_n and summary["activation"]["interaction_either"] / act_n >= 0.5)
    return summary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("a", "b", "b-summary"))
    parser.add_argument("--input", type=artifact, help="part B sample for b-summary")
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    if args.part == "b-summary":
        stored = json.loads(args.input.read_text(encoding="utf-8"))
        report = {"sample": stored["sample"], "summary": summarize(stored["sample"])}
    else:
        report = part_a() if args.part == "a" else part_b()
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report if args.part == "a" else report["summary"], indent=1))


if __name__ == "__main__":
    main()
