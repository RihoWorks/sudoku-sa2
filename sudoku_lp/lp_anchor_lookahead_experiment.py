"""Measure the one-step effect of every unused anchor and test which blind features predict it.

Pre-registered before the first run (step 13 of RESEARCH_LOG.md):

* Boards are the six from step 12. Features are chosen on TRAIN only and reported on HOLDOUT.
* At every state visited by the greedy oracle, each unused anchor is added on its own. The
  diagnostic gain is the drop of the maximal wrong mass (reference solution). The blind gain is
  the minimal L1 distance the current LP point must move to stay feasible.
* Primary feature metric: Spearman rho with the diagnostic gain over the unused anchors of a
  state; states where every gain is zero are excluded and counted. The feature with the highest
  mean rho on training states is the selected predictor.
* Closed loop with one anchor per round and a limit of 32 anchors: greedy oracle, the
  fractionality rule of step 09 and the selected predictor.
* H1: the oracle needs fewer anchors than fractionality on at least four of the six boards.
* H2: some blind feature has mean holdout rho >= 0.5 and beats fractionality on holdout.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, identity, vstack
from scipy.stats import spearmanr

from sudoku_lp.analyze_adaptive_structure import PairGraph, domains_for, load, verify_and_select
from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_experiment import TOLERANCE
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import (REFERENCE, Rows, conflict_neighborhoods, exact_feasible,
                                        per_row_violation)
from sudoku_lp.lp_experiment_rules_9x9 import decode


TRAIN = (("tdoku_1106", 1), ("norvig_top95", 4), ("norvig_top95", 5))
HOLDOUT = (("norvig_top95", 7), ("norvig_top95", 8), ("norvig_top95", 9))
ANCHOR_LIMIT = 32
TIME_LIMIT = 15
GAIN_TOLERANCE = 1e-7
FEATURES = ("fractionality", "x", "capacity_violation", "local_deficit", "reduced_cost", "abs_reduced_cost",
            "conflict_degree", "compatible_open", "new_pair_columns", "neighbor_fractionality", "network_link")


def keys_for(rows, anchors):
    keys = [(None, group) for group in range(len(rows.groups))]
    for anchor in anchors:
        keys.extend(rows.anchor_keys(anchor))
    return keys


def solve_wrong(rows, anchors, solution):
    keys = keys_for(rows, anchors)
    model = rows.assemble(keys)
    matrix, rhs, pairs = model
    cost = exact_feasible(rows, model, solution)
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": TIME_LIMIT})
    if not result.success:
        raise RuntimeError(f"LP failed with status {result.status}")
    return {"wrong": max(0.0, float(-result.fun)), "result": result, "keys": keys, "model": model, "cost": cost}


def move_distance(model, size, point):
    """Minimal L1 change of the candidate vector that the enlarged model needs."""
    matrix, rhs, _ = model
    columns = matrix.shape[1]
    eye = identity(size, format="csr")
    link = hstack([eye, csr_matrix((size, columns - size)), -eye, eye], format="csr")
    padded = hstack([matrix, csr_matrix((matrix.shape[0], 2 * size))], format="csr")
    cost = np.concatenate((np.zeros(columns), np.ones(2 * size)))
    result = linprog(cost, A_eq=vstack([padded, link], format="csr"), b_eq=np.concatenate((rhs, point)),
                     method="highs", options={"time_limit": TIME_LIMIT})
    if not result.success:
        raise RuntimeError(f"Move LP failed with status {result.status}")
    return float(result.fun)


class Features:
    def __init__(self, rows):
        self.rows = rows
        self.neighbors = conflict_neighborhoods(rows)
        self.compatible = [[b for b in range(len(rows.candidates)) if b != a and b not in self.neighbors[a]]
                           for a in range(len(rows.candidates))]
        self.jaccard = {}

    def link(self, a, b):
        key = (min(a, b), max(a, b))
        if key not in self.jaccard:
            na, nb = self.neighbors[a], self.neighbors[b]
            self.jaccard[key] = len(na & nb) / len(na | nb) if b not in na and (na or nb) else 0.0
        return self.jaccard[key]

    def local_deficit(self, anchor, point):
        """Sum of row deficits when each y[a,b] is capped by min(x_a, x_b)."""
        total = 0.0
        for _, group in self.rows.anchor_keys(anchor):
            reach = sum(min(point[anchor], point[member]) for member in self.rows.groups[group]
                        if self.rows.memberships[member].isdisjoint(self.rows.memberships[anchor]))
            total += max(0.0, point[anchor] - reach)
        return total

    def compute(self, anchor, selected, point, reduced, existing_pairs):
        clipped = np.clip(point, 0, 1)
        fractional = np.minimum(clipped, 1 - clipped)
        new_pairs = sum(1 for b in self.compatible[anchor]
                        if (min(anchor, b), max(anchor, b)) not in existing_pairs)
        return {
            "fractionality": float(fractional[anchor]),
            "x": float(clipped[anchor]),
            "capacity_violation": float(per_row_violation(self.rows, anchor, point)),
            "local_deficit": self.local_deficit(anchor, clipped),
            "reduced_cost": float(reduced[anchor]),
            "abs_reduced_cost": float(abs(reduced[anchor])),
            "conflict_degree": float(len(self.neighbors[anchor])),
            "compatible_open": float(sum(fractional[b] > TOLERANCE for b in self.compatible[anchor])),
            "new_pair_columns": float(new_pairs),
            "neighbor_fractionality": float(fractional[anchor] * sum(fractional[b] for b in self.neighbors[anchor])),
            "network_link": float(sum(self.link(s, anchor) * 4 * clipped[s] * (1 - clipped[s]) for s in selected)),
        }


def fractionality_key(features):
    # The step 09 priority: capacity violation first, then fractionality.
    return (features["capacity_violation"], features["fractionality"])


def greedy(rows, solution, mode, *, feature=None, record_states=False):
    """One anchor per round. Modes: oracle, fractionality, feature."""
    selected, rounds, states = [], [], []
    helper = Features(rows)
    started = perf_counter()
    certificate = support = None
    while True:
        state = solve_wrong(rows, selected, solution)
        rounds.append({"anchors": len(selected), "wrong_mass": state["wrong"], "pair_variables": len(state["model"][2])})
        if state["wrong"] <= TOLERANCE:
            matrix, rhs, _ = state["model"]
            certificate = exact_zero_dual(state["result"].eqlin.marginals, matrix, rhs, state["cost"])
            if certificate is not None:
                support = len(verify_and_select(rows, state["keys"], certificate, solution))
            break
        if len(selected) >= ANCHOR_LIMIT:
            break
        point = state["result"].x[:len(rows.candidates)]
        reduced = state["result"].lower.marginals[:len(rows.candidates)]
        existing = state["model"][2]
        unused = [a for a in range(len(rows.candidates)) if a not in selected]
        features = {a: helper.compute(a, selected, point, reduced, existing) for a in unused}
        if mode == "oracle":
            gains, moves = {}, {}
            for a in unused:
                trial = solve_wrong(rows, selected + [a], solution)
                gains[a] = state["wrong"] - trial["wrong"]
                moves[a] = move_distance(trial["model"], len(rows.candidates), point)
            choice = max(unused, key=lambda a: (round(gains[a], 7), round(moves[a], 7),
                                                fractionality_key(features[a]), -a))
            if record_states:
                states.append({"anchors": len(selected), "wrong_mass": state["wrong"],
                               "candidates": [{"anchor": a, "gain": gains[a], "move": moves[a], **features[a]}
                                              for a in unused]})
        elif mode == "fractionality":
            choice = max(unused, key=lambda a: (fractionality_key(features[a]), -a))
        else:
            choice = max(unused, key=lambda a: (features[a][feature], fractionality_key(features[a]), -a))
        rounds[-1]["added"] = candidate_label(*rows.candidates[choice])
        selected.append(choice)
        print(f"  {mode}{'' if feature is None else ':' + feature} {len(selected)} wrong={state['wrong']:.4f}",
              file=sys.stderr, flush=True)
    result = {"mode": mode, "feature": feature, "anchors": len(selected), "exact_dual": certificate is not None,
              "support_rows": support, "final_wrong_mass": rounds[-1]["wrong_mass"],
              "constructed_pairs": rounds[-1]["pair_variables"], "seconds": perf_counter() - started,
              "rounds": rounds}
    if record_states:
        result["states"] = states
    return result


def boards():
    source = load(REFERENCE.name)["results"][0]
    frozen = [{int(digit) - 1 for digit in domain} for domain in source["lift"]["domains_after_certified_zeros"]]
    yield "tdoku_1106", 1, frozen, decode(source["reference_solution"])
    lines = {line for dataset, line in TRAIN + HOLDOUT if dataset == "norvig_top95"}
    for case in load("lp_external_top95.json")["results"]:
        if case["line"] in lines:
            yield "norvig_top95", case["line"], domains_for(decode(case["givens"])), decode(case["reference_solution"])


def correlations(states, target):
    table = {name: [] for name in FEATURES + ("move",)}
    flat = 0
    for state in states:
        gains = np.array([item[target] for item in state["candidates"]])
        if np.all(np.abs(gains) <= GAIN_TOLERANCE):
            flat += 1
            continue
        for name in table:
            values = np.array([item[name] for item in state["candidates"]])
            rho = 0.0 if np.ptp(values) == 0 else float(spearmanr(values, gains).statistic)
            table[name].append(rho)
    return {"states_used": len(states) - flat, "states_with_all_zero_gain": flat,
            "mean_rho": {name: (float(np.mean(v)) if v else None) for name, v in table.items()}}


def top_recall(states, feature, k=8):
    hits = []
    for state in states:
        items = state["candidates"]
        gains = np.array([item["gain"] for item in items])
        if np.all(np.abs(gains) <= GAIN_TOLERANCE):
            continue
        best = {items[i]["anchor"] for i in np.flatnonzero(gains >= gains.max() - GAIN_TOLERANCE)}
        ranked = sorted(items, key=lambda item: (item[feature], fractionality_key(item), -item["anchor"]),
                        reverse=True)[:k]
        hits.append(bool(best & {item["anchor"] for item in ranked}))
    return {"states": len(hits), "best_in_top_k": int(sum(hits)), "k": k}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    parser.add_argument("--only", help="dataset:line for a smoke test")
    args = parser.parse_args()
    cases = []
    for dataset, line, domains, solution in boards():
        if args.only and args.only != f"{dataset}:{line}":
            continue
        rows = Rows.from_domains(domains)
        print(f"{dataset} #{line}: {len(rows.candidates)} open candidates", file=sys.stderr, flush=True)
        case = {"dataset": dataset, "line": line, "split": "train" if (dataset, line) in TRAIN else "holdout",
                "open_candidates": len(rows.candidates), "eligible_pairs": len(PairGraph(rows).edges),
                "oracle": greedy(rows, solution, "oracle", record_states=True),
                "fractionality": greedy(rows, solution, "fractionality")}
        cases.append((case, rows, solution))
    train_states = [s for case, _, _ in cases if case["split"] == "train" for s in case["oracle"]["states"]]
    holdout_states = [s for case, _, _ in cases if case["split"] == "holdout" for s in case["oracle"]["states"]]
    analysis = {"train": correlations(train_states, "gain"), "holdout": correlations(holdout_states, "gain"),
                "train_move_target": correlations(train_states, "move"),
                "holdout_move_target": correlations(holdout_states, "move")}
    ranked = {k: v for k, v in analysis["train"]["mean_rho"].items() if k in FEATURES and v is not None}
    selected_feature = max(ranked, key=ranked.get) if ranked else "fractionality"
    analysis["selected_feature"] = selected_feature
    analysis["top8_recall"] = {name: {"train": top_recall(train_states, name), "holdout": top_recall(holdout_states, name)}
                               for name in FEATURES}
    for case, rows, solution in cases:
        case["selected_feature_run"] = greedy(rows, solution, "feature", feature=selected_feature)
    report = {"preregistered": {"train": TRAIN, "holdout": HOLDOUT, "anchor_limit": ANCHOR_LIMIT,
                                "anchors_per_round": 1, "lp_time_limit": TIME_LIMIT, "features": FEATURES},
              "analysis": analysis, "cases": [case for case, _, _ in cases]}
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
