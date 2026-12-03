"""Step 49: how much do the replacement groups of step 47 depend on the search order?

Pre-registered before any result of this script on the sample was seen (RESEARCH_LOG.md, step 49).

Why (collaborator, after steps 48-48c): we do not know how far the 380 groups are a property of the
board and how far a product of the search. If the groups change a lot between orders but the lower
bound stays similar, there may be no well-defined replacement groups but a network of overlapping
dependencies: a hypergraph whose vertices are the anchors and whose hyperedges are the necessary
groups (every sufficient set within P must meet every hyperedge). Then clustering anchors by
similarity is the wrong model.

Boards (fixed rule): the 44 boards of step 47 sorted by (LB, source, line); the boards at the
positions round(q * 43), q = 0.1, 0.3, 0.5, 0.7, 0.9 (step 40b line 9838, step 40 lines 8520,
40633, 18523, step 40b line 28545).
Orders of the search (the step 46 essential anchors are single groups in every order, as in 47):
  reverse   reverse lowvar_mid rank (the order of step 47; its stored groups are used, not rerun)
  forward   lowvar_mid rank
  random_s  numpy default_rng(4900 + s).permutation(64), s = 0, 1, 2
The search itself is that of step 47 (lp_anchor_groups_9x9.py): from the whole pool P, failure =
wrong mass > 1e-4, binary search for the shortest failing prefix of the remaining order, shrinking,
disjoint groups within one order. One job per (board, order), 5 workers, nothing else heavy.

Per board, descriptive:
  LB per order and its range; group sizes per order.
  Stability: for each ordered pair of orders (X, Y) and each multi-member group of X, the best
  Jaccard overlap with a group of Y; the mean over groups and pairs; the share of groups of X found
  identically in Y.
  Co-membership: for each anchor pair that is in one multi-member group in at least one order, the
  number of orders (of 5) in which it is in one group.
  Hypergraph: the union H of all distinct groups of the 5 orders; its size, the number of anchors
  in more than one distinct hyperedge, the fractional covering bound
  LB_frac = ceil(min sum x_a s.t. sum_{a in G} x_a >= 1 for G in H, 0 <= x <= 1 - 1e-9) (HiGHS, an
  ordinary LP; a valid numerical lower bound within P, not an integer program), compared with the
  best single-order LB and with U; every hyperedge must meet the step 46 set B (consistency).
Reading rule (descriptive, fixed now): groups "stable" if the mean best Jaccard >= 0.8; LB
"similar" if (max - min) / median of the five LBs <= 0.2. "Unstable groups and similar LB" ->
the hypergraph view is supported and the next step studies the hypergraph rather than clusters.
Smoke test before the commit, outside the sample: step 34 line 1814 with the order "forward" only.

Usage from the repository root:
    python experiments/lp_group_orders_9x9.py
    python experiments/lp_group_orders_9x9.py --smoke --zip <path>/data.zip
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from itertools import combinations  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40  # noqa: E402
from lp_anchor_groups_9x9 import FAIL, STEP46, OUTPUT as STEP47  # noqa: E402
from lp_anchor_minimal_9x9 import SMOKE_OUTPUT as STEP46_SMOKE, check, smoke_task, tasks  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

K = 64
ORDERING = "lowvar_mid"
WORKERS = 5
QUANTILES = (0.1, 0.3, 0.5, 0.7, 0.9)
ORDERS = ("reverse", "forward", "random_0", "random_1", "random_2")
OUTPUT = step_dir(49) / "lp_group_orders_9x9.json"
SMOKE_OUTPUT = step_dir(49) / "lp_group_orders_9x9_smoke.json"


def search_order(name):
    if name == "reverse":
        return list(reversed(range(K)))
    if name == "forward":
        return list(range(K))
    return [int(i) for i in np.random.default_rng(4900 + int(name.split("_")[1])).permutation(K)]


def job(task):
    """The group search of step 47 in a given order."""
    started = perf_counter()
    out = {"source": task["source"], "line": task["line"], "order": task["order"]}
    step40.SIZES = (64, 96, 128)  # as in steps 46-48 (commit 9d96b32)
    lps = {"count": 0, "seconds": 0.0, "unclear": 0, "errors": 0}
    try:
        domains = rel.domains_for(task["givens"])
        rows = step40.Rows.from_domains(domains)
        points = step40.base_points(rows)
        orders, diagnostics = rel.SOURCES.get(task["source"], rel.SOURCES["step40b"])[1](points)
        if task["diagnostics"] is not None and json.loads(json.dumps(diagnostics)) != task["diagnostics"]:
            raise RuntimeError("Stored diagnostics not reproduced")
        found = step40.completions(step40.decode(task["givens"]), limit=2)
        if len(found) != 1:
            raise RuntimeError("Puzzle does not have exactly one completion")
        reference = tuple(found[0])
        pool = list(orders[ORDERING][:K])
        labels = [step40.candidate_label(*rows.candidates[a]) for a in pool]
        before = task["step46"]
        out["b_ranks"] = sorted(labels.index(x) for x in before["part_b"]["labels"])  # ValueError if B not in P

        def fails(removed):
            wrong, error, seconds = check(rows, [a for i, a in enumerate(pool) if i not in removed], reference)
            lps["count"] += 1
            lps["seconds"] += seconds
            lps["errors"] += error is not None
            lps["unclear"] += wrong is not None and step40.ZERO < wrong <= FAIL
            return wrong is not None and wrong > FAIL, wrong

        groups = []
        for c in before["part_c"]["checks"]:
            if c["wrong_mass"] is not None and c["wrong_mass"] > step40.ZERO:
                wrong = c["wrong_mass"]
                if wrong <= FAIL:
                    shown, wrong = fails({c["anchor_rank"]})
                    if not shown:
                        continue
                groups.append({"ranks": [c["anchor_rank"]], "wrong_mass": wrong, "source": "step46"})
        grouped = {i for g in groups for i in g["ranks"]}
        rest = [i for i in search_order(task["order"]) if i not in grouped]
        while rest:
            shown, _ = fails(set(rest))
            if not shown:
                break
            low, high = 1, len(rest)
            while low < high:
                mid = (low + high) // 2
                if fails(set(rest[:mid]))[0]:
                    high = mid
                else:
                    low = mid + 1
            group = rest[:high]
            wrong = fails(set(group))[1]
            for g in list(group[:-1]):
                trial = [x for x in group if x != g]
                shown, value = fails(set(trial))
                if shown:
                    group, wrong = trial, value
            if not wrong > FAIL:
                raise RuntimeError("Group not shown to fail")
            groups.append({"ranks": group, "wrong_mass": wrong, "source": "search"})
            rest = [i for i in rest if i not in group]
        for g in groups:
            g["labels"] = [labels[i] for i in g["ranks"]]
        out.update(groups=groups, lb=len(groups))
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["lps"] = lps
    out["seconds"] = perf_counter() - started
    return out


def jaccard(a, b):
    return len(a & b) / len(a | b)


def fractional_cover(edges):
    anchors = sorted({a for e in edges for a in e})
    index = {a: i for i, a in enumerate(anchors)}
    a_ub = np.zeros((len(edges), len(anchors)))
    for r, e in enumerate(edges):
        a_ub[r, [index[a] for a in e]] = -1
    result = linprog(np.ones(len(anchors)), A_ub=a_ub, b_ub=-np.ones(len(edges)), bounds=(0, 1), method="highs")
    if result.status != 0:
        raise RuntimeError(f"Covering LP status {result.status}")
    return float(result.fun), math.ceil(result.fun - 1e-9)


def board_summary(runs, upper, b_ranks):
    by_order = {r["order"]: [frozenset(g["ranks"]) for g in r["groups"]] for r in runs}
    lbs = {o: len(g) for o, g in by_order.items()}
    values = list(lbs.values())
    pairs = []
    identical = []
    for x, y in ((x, y) for x in by_order for y in by_order if x != y):
        for g in by_order[x]:
            if len(g) > 1:
                pairs.append(max(jaccard(g, h) for h in by_order[y]))
                identical.append(g in by_order[y])
    together = Counter()
    for groups in by_order.values():
        for g in groups:
            for p in combinations(sorted(g), 2):
                together[p] += 1
    edges = sorted({g for groups in by_order.values() for g in groups}, key=sorted)
    degree = Counter(a for e in edges for a in e)
    frac, frac_lb = fractional_cover(edges)
    return {"lb": lbs, "lb_range": [min(values), max(values)], "lb_spread": (max(values) - min(values)) / float(np.median(values)),
            "sizes": {o: dict(Counter(str(len(g)) for g in groups if len(g) > 1)) for o, groups in by_order.items()},
            "mean_best_jaccard": float(np.mean(pairs)) if pairs else None,
            "identical_share": float(np.mean(identical)) if identical else None,
            "together_counts": {str(k): v for k, v in sorted(Counter(together.values()).items())},
            "hyperedges": len(edges), "anchors_in_several": sum(d > 1 for d in degree.values()),
            "fractional_cover": frac, "lb_fractional": frac_lb, "best_single_lb": max(values), "upper": upper,
            "edges_missing_b": sum(not (e & b_ranks) for e in edges),
            "stable": (float(np.mean(pairs)) >= 0.8) if pairs else None,
            "similar_lb": (max(values) - min(values)) / float(np.median(values)) <= 0.2}


def chosen_boards():
    results = json.loads(STEP47.read_text(encoding="utf-8"))["results"]
    ranked = sorted(results, key=lambda r: (r["lb"], r["source"], r["line"]))
    return [ranked[round(q * (len(ranked) - 1))] for q in QUANTILES]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="step 34 line 1814, order forward only")
    parser.add_argument("--zip", help="Tdoku data.zip of step 16 (only for --smoke)")
    args = parser.parse_args()
    if args.smoke:
        todo = [{**smoke_task(args.zip), "order": "forward",
                 "step46": json.loads(STEP46_SMOKE.read_text(encoding="utf-8"))["results"][0]}]
        stored47 = {}
    else:
        chosen = chosen_boards()
        stored46 = {(r["source"], r["line"]): r for r in json.loads(STEP46.read_text(encoding="utf-8"))["results"]}
        by_key = {(t["source"], t["line"]): t for t in tasks()}
        stored47 = {(r["source"], r["line"]): r for r in chosen}
        todo = [{**by_key[k], "order": o, "step46": stored46[k]} for k in stored47 for o in ORDERS if o != "reverse"]
    output = SMOKE_OUTPUT if args.smoke else OUTPUT
    output.parent.mkdir(parents=True, exist_ok=True)
    partial = output.with_suffix(".jsonl")
    progress = output.with_name(output.stem + "_progress.log")
    key = lambda r: (r["source"], r["line"], r["order"])  # noqa: E731
    _, finished = resume_load(partial, key, lambda r: "error" not in r)
    todo = [t for t in todo if key(t) not in finished]
    todo.sort(key=lambda t: -stored47.get((t["source"], t["line"]), {"seconds": 0})["seconds"])  # longest first
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        for count, future in enumerate(as_completed([pool.submit(job, t) for t in todo]), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            log.write(f"{count}/{len(todo)} {item['source']} line {item['line']} {item['order']} "
                      f"{item.get('error') or 'LB ' + str(item['lb'])} LPs {item['lps']['count']} {item['seconds']:.0f}s\n")
            log.flush()
    runs = resume_latest(resume_load(partial, key, lambda r: True)[0], key)
    report = {"boards": []}
    errors = [(r["source"], r["line"], r["order"], r["error"]) for r in runs if "error" in r]
    if not args.smoke:
        for k, r47 in stored47.items():
            mine = [r for r in runs if (r["source"], r["line"]) == k and "error" not in r]
            if len(mine) != len(ORDERS) - 1:
                continue
            reverse = {"source": k[0], "line": k[1], "order": "reverse", "groups": r47["groups"], "lb": r47["lb"]}
            b_ranks = set(mine[0]["b_ranks"])
            report["boards"].append({"source": k[0], "line": k[1], "lower": r47["lower"],
                                     **board_summary([reverse] + mine, r47["upper"], b_ranks)})
    report.update(errors=errors, runs=sorted(runs, key=key))
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"errors": errors, "boards": report["boards"]}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
