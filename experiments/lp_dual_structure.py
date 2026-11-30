"""Structure of exact dual certificates and what early duals say about them (step 23).

Pre-registered before any certificate statistic was computed (step 23 of RESEARCH_LOG.md). The
final certificates are used only as labels for analysis, never as input of a blind selector.
Duals are not unique (the zero-objective face can be large and the scout LPs are degenerate), so
every statement is about the stored certificate or the dual HiGHS happened to return.

Certificates (28): Tdoku 1106 #1 full model (step 08) and its adaptive blind seed-0, reference-guided,
graph and recovered seed-3 proofs (steps 09-10); Norvig hardest #3, 7, 8, 10, 11 full models (step 11); three hard-board
lookahead proofs (step 14); fifteen forum lookahead proofs (step 16).

Part A (offline):
  A1 anchors in the model versus support anchors (anchors with at least one nonzero multiplier).
  A2 composition of the support rows by type (base rows; product rows by kind of the group G:
     cell, row, column, box) against the composition of all rows of the same model.
  A3 multipliers: share of negative values, largest denominator, and concentration of the
     per-anchor weight sum|y| (share carried by the top 20% of support anchors).
  A5 Tdoku 1106 #1: pairwise Jaccard similarity of the support-anchor sets of its five certificates.
Part B (LPs):
  B3 For the 18 lookahead trajectories (three hard boards, fifteen forum boards), re-solve the scout
     LP (seed 0) of every scout state on the trajectory and compute for every unused anchor a:
       rc       |reduced cost of x_a|
       base     sum of |dual| of the base rows that contain a
       partner  sum of |dual| of the product rows of selected anchors in which a appears as partner
       frac     min(x_a, 1 - x_a) (reference, the step 09 signal)
     Label: a is a support anchor of the board's final certificate. Within-state AUC per feature;
     states without any positive or negative are skipped. Also reported: AUC for "selected later"
     regardless of support, to separate selection from use.
  B4 For the 27 step 22 states, the same features against dFw (Spearman, top-8 recall), next to the
     step 22 results for M0 (0.10) and M2 (0.28).
Decisions:
  H2: some dual feature has median within-state AUC >= 0.7 for later support anchors.
  H3: some dual feature has median Spearman >= 0.5 with dFw and top-8 recall >= 80% (step 22 rule).
Part A is descriptive.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
from random import Random

import numpy as np
from scipy.stats import spearmanr

from sudoku_lp.analyze_adaptive_structure import ADAPTIVE_PROOFS, domains_for, load, proof_keys
from lp_activation_analysis import board_rows
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from lp_blind_lookahead_experiment import solve
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, ROOT, Rows
from sudoku_lp.lp_experiment_rules_9x9 import decode
from lp_utility_metrics import states as utility_states

ZERO = 1e-9
KINDS = ("cell", "row", "column", "box")


def kind(original_group):
    return KINDS[min(original_group // 81, 3)]


def certificates():
    """Yield (name, board key, rows, keys, dual entries, ordered anchor list or None)."""
    source = load(REFERENCE.name)["results"][0]
    rows = Rows.from_domains([{int(d) - 1 for d in x} for x in source["lift"]["domains_after_certified_zeros"]])
    yield "tdoku1_full", ("tdoku_1106", 1), rows, list(rows.keys()), source["lift"]["exact_zero_dual_nonzeros"], None
    for name in ADAPTIVE_PROOFS:
        proof = load(name)["result"]
        index = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
        order = [index[label] for step in proof["rounds"] for label in step.get("added_anchors", [])]
        yield f"tdoku1_{Path(name).stem}", ("tdoku_1106", 1), rows, proof_keys(rows, proof), proof["zero_dual"], order
    hardest = {c["line"]: c for c in load("lp_external_hardest.json")["results"]}
    for case in load("lp_structure_results.json")["holdout"]:
        if not case.get("full_model_zero_dual"):
            continue
        line = case["norvig_hardest_line"]
        rows_h = Rows.from_domains(domains_for(decode(hardest[line]["givens"])))
        yield f"hardest{line}_full", ("norvig_hardest", line), rows_h, list(rows_h.keys()), case["full_model_zero_dual"], None
    sources = board_rows()
    for entry in load("lp_blind_lookahead_proofs.json")["proofs"]:
        domains, _ = sources[entry["dataset"], entry["line"]]
        rows_l = Rows.from_domains(domains)
        index = {candidate_label(*c): i for i, c in enumerate(rows_l.candidates)}
        order = [index[label] for label in entry["anchors"]]
        yield (f"lookahead_{entry['dataset']}{entry['line']}", (entry["dataset"], entry["line"]), rows_l,
               keys_for(rows_l, order), entry["zero_dual"], order)
    for record in map(json.loads, artifact("lp_forum_sweep.jsonl").read_text(encoding="utf-8").splitlines()):
        if record["outcome"] != "lookahead_proof":
            continue
        rows_f = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        index = {candidate_label(*c): i for i, c in enumerate(rows_f.candidates)}
        order = [index[label] for label in record["anchors"]]
        yield (f"forum{record['number']}", ("forum1106", record["number"]), rows_f, keys_for(rows_f, order),
               record["zero_dual"], order)


def part_a():
    out, support_sets = [], {}
    for name, board, rows, keys, dual, order in certificates():
        values = {int(r): Fraction(v) for r, v in dual}
        model_anchors = {a for a, _ in keys if a is not None}
        weight = {}
        comp_support = {"base": 0, **{k: 0 for k in KINDS}}
        comp_model = {"base": 0, **{k: 0 for k in KINDS}}
        for r, (anchor, group) in enumerate(keys):
            label = "base" if anchor is None else kind(rows.original_groups[group])
            comp_model[label] += 1
            if r in values:
                comp_support[label] += 1
                if anchor is not None:
                    weight[anchor] = weight.get(anchor, 0) + abs(values[r])
        support = sorted(weight)
        support_sets[name] = (board, {candidate_label(*rows.candidates[a]) for a in support})
        w = sorted((float(x) for x in weight.values()), reverse=True)
        top = max(1, int(round(0.2 * len(w))))
        total_support = sum(comp_support.values())
        total_model = sum(comp_model.values())
        out.append({"name": name, "board": list(board), "model_anchors": len(model_anchors),
                    "support_anchors": len(support), "support_rows": total_support, "model_rows": total_model,
                    "composition_support": {k: v / total_support for k, v in comp_support.items()},
                    "composition_model": {k: v / total_model for k, v in comp_model.items()},
                    "negative_share": sum(v < 0 for v in values.values()) / len(values),
                    "max_denominator": max(v.denominator for v in values.values()),
                    "top20_weight_share": sum(w[:top]) / sum(w) if w else None,
                    "unused_selected_anchors": None if order is None else len([a for a in order if a not in weight])})
    tdoku = {n: s for n, (b, s) in support_sets.items() if b == ("tdoku_1106", 1)}
    overlaps = [{"pair": [a, b], "jaccard": len(tdoku[a] & tdoku[b]) / len(tdoku[a] | tdoku[b])}
                for a, b in combinations(sorted(tdoku), 2)]
    return {"certificates": out, "tdoku1_support_overlaps": overlaps}


def dual_features(rows, selected, scout):
    keys = keys_for(rows, selected)
    model = rows.assemble(keys)
    result = solve(model, np.array(scout + [0] * len(model[2])), 1e9)
    y = np.abs(result.eqlin.marginals)
    rc = np.abs(result.lower.marginals[:len(rows.candidates)])
    x = result.x[:len(rows.candidates)]
    base = np.zeros(len(rows.candidates))
    partner = np.zeros(len(rows.candidates))
    for r, (anchor, group) in enumerate(keys):
        members = rows.groups[group]
        if anchor is None:
            for a in members:
                base[a] += y[r]
        else:
            for a in members:
                if rows.memberships[a].isdisjoint(rows.memberships[anchor]):
                    partner[a] += y[r]
    frac = np.minimum(np.clip(x, 0, 1), 1 - np.clip(x, 0, 1))
    return {"rc": rc, "base": base, "partner": partner, "frac": frac}


def auc(scores, labels):
    pos = [s for s, l in zip(scores, labels) if l]
    neg = [s for s, l in zip(scores, labels) if not l]
    if not pos or not neg:
        return None
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def part_b():
    names = ("rc", "base", "partner", "frac")
    b3 = {"support": {n: [] for n in names}, "selected_later": {n: [] for n in names}}
    for name, board, rows, keys, dual, order in certificates():
        if order is None or not name.startswith(("lookahead_", "forum")):
            continue
        rng = Random(0)
        scout = [rng.randint(-100, 100) for _ in rows.candidates]
        values = {int(r) for r, _ in dual}
        support = {a for r, (a, _) in enumerate(keys) if a is not None and r in values}
        for k in range(len(order)):
            selected = order[:k]
            feats = dual_features(rows, selected, scout)
            unused = [a for a in range(len(rows.candidates)) if a not in set(selected)]
            for target, label in (("support", lambda a: a in support), ("selected_later", lambda a: a in order[k:])):
                labels = [label(a) for a in unused]
                for n in names:
                    value = auc([feats[n][a] for a in unused], labels)
                    if value is not None:
                        b3[target][n].append(value)
    b4 = {n: {"rho": [], "top8": []} for n in names}
    for index, state in enumerate(utility_states()):
        record_file = artifact("lp_utility_metrics.jsonl")
        stored = next(r for r in map(json.loads, record_file.read_text(encoding="utf-8").splitlines()) if r["index"] == index)
        rows = Rows.from_domains(state["domains"])
        rng = Random(0)
        scout = [rng.randint(-100, 100) for _ in rows.candidates]
        feats = dual_features(rows, state["selected"], scout)
        target = np.array([r["dFw"] for r in stored["records"]])
        if target.max() <= 1e-7:
            continue
        anchors = [r["anchor"] for r in stored["records"]]
        best = {a for a, t in zip(anchors, target) if t >= target.max() - 1e-7}
        for n in names:
            values = np.array([feats[n][a] for a in anchors])
            b4[n]["rho"].append(float(spearmanr(values, target).statistic) if np.ptp(values) > 0 else 0.0)
            top = sorted(zip(values, [-a for a in anchors]), reverse=True)[:8]
            b4[n]["top8"].append(bool(best & {-a for _, a in top}))
    summary = {"B3": {t: {n: {"median_auc": float(np.median(v)) if v else None, "states": len(v)} for n, v in d.items()}
                      for t, d in b3.items()},
               "B4": {n: {"median_rho": float(np.median(v["rho"])), "top8_recall": sum(v["top8"]) / len(v["top8"]),
                          "states": len(v["rho"])} for n, v in b4.items()}}
    summary["H2"] = any((v["median_auc"] or 0) >= 0.7 for v in summary["B3"]["support"].values())
    summary["H3"] = any(v["median_rho"] >= 0.5 and v["top8_recall"] >= 0.8 for v in summary["B4"].values())
    return {"summary": summary, "B3_raw": b3, "B4_raw": b4}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("a", "b"))
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    report = part_a() if args.part == "a" else part_b()
    args.output.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(report if args.part == "a" else report["summary"], indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
