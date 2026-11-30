"""Why did the variance ordering fail in the doubling test? (step 32)

Pre-registered before any number was computed (step 32 of RESEARCH_LOG.md). In step 31a the first
128 anchors of the C_ii (variance) and s_i orderings never gave a sufficient model on five boards,
while the step 9 priority (5/5) and one random permutation (4/5) did. Four competing explanations
(planned on 2026-11-29 at the user's request) make different predictions:
  a) correlation: the C_ii set is more redundant than a random set;
  b) coverage: the C_ii set concentrates on few cells and units;
  c) low-variance anchors matter: the reverse order (smallest C_ii first) works;
  d) chance: other random permutations often fail at 128 too.

Boards and points as in step 31a: #219, #274, #343, #196, #218; on the base model (no anchors)
128 LP points with Gaussian objectives (seeds 0-127) give C (covariance) and the correlations.
Orderings: variance (C_ii high first), variance_low (C_ii low first), priority (step 9), random
seeds 0-4, stratified random seeds 0-2 (cells visited in a random cyclic order, one random unused
candidate per visit, so the set is spread evenly over the cells).

Part 1 ("stats", no large LP): for the first 128 anchors of each ordering, the mean |correlation|
over pairs with non-constant columns, the share of pairs with |corr| > 0.5, the numbers of distinct
cells and of distinct (row, digit), (column, digit), (box, digit) units, the share of near-certain
candidates (C_ii < 1e-4), and the overlap with the priority set.
Part 2 ("solve"): the model of the first 128 anchors; the seed-0 scouting LP (as in step 31a);
if the point is integral, the uniqueness LP with the self-found solution. "Sufficient" = integral
scouting point and wrong mass <= 1e-6. No exact certificate (part 2 only asks sufficiency).
H_a: mean |corr| of the variance set exceeds that of random seed 0 by >= 0.05 on >= 4 of 5 boards.
H_b: the variance set covers fewer cells than random seed 0 on >= 4 of 5 boards.
H_c: variance_low is sufficient on >= 3 of 5 boards.
H_d (chance): random is sufficient in < 70% of the 25 (board, seed) pairs.
Stratified versus random sufficiency rates are reported descriptively.
Part 2 uses 10 workers and runs alone; its outcome (sufficiency) does not depend on wall time.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
from random import Random  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402

from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from lp_doubling import ZERO, lp, ordering, scout_cost  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, exact_feasible, integral_completion  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402
from lp_full_sa2_check import records  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

BOARDS = (219, 274, 343, 196, 218)
POINTS = 128
SIZE = 128
WORKERS = 10
STATS = artifact("lp_ordering_diagnostic_stats.json")
SOLVE = artifact("lp_ordering_diagnostic_solve.json")


def board_rows(board):
    record = records()[board]
    rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
    return rows, decode(record["solution"])


def base_points(rows):
    size = len(rows.candidates)
    base = rows.assemble(keys_for(rows, []))
    return np.array([lp(np.concatenate((np.random.default_rng(s).standard_normal(size), np.zeros(len(base[2])))),
                        base).x[:size] for s in range(POINTS)])


def stratified(rows, seed):
    rng = Random(seed)
    by_cell = {}
    for index, (cell, _) in enumerate(rows.candidates):
        by_cell.setdefault(cell, []).append(index)
    for members in by_cell.values():
        rng.shuffle(members)
    cells = list(by_cell)
    rng.shuffle(cells)
    order = []
    while len(order) < len(rows.candidates):
        for cell in cells:
            if by_cell[cell]:
                order.append(by_cell[cell].pop())
    return order


def orderings(rows, points):
    variance = points.var(axis=0)
    size = len(rows.candidates)
    out = {"variance": ordering(rows, "variance"), "priority": ordering(rows, "priority"),
           "variance_low": sorted(range(size), key=lambda a: (variance[a], a))}
    for seed in range(5):
        order = list(range(size))
        Random(seed).shuffle(order)
        out[f"random_{seed}"] = order
    for seed in range(3):
        out[f"stratified_{seed}"] = stratified(rows, seed)
    return out


def set_stats(rows, points, chosen, reference):
    sub = points[:, chosen]
    variance = sub.var(axis=0)
    live = variance > 1e-12
    corr = np.corrcoef(sub[:, live].T) if live.sum() > 1 else np.zeros((1, 1))
    upper = np.abs(corr[np.triu_indices_from(corr, k=1)])
    cells = {rows.candidates[a][0] for a in chosen}
    units = {(kind, key) for a in chosen for kind, key in
             (("row", (rows.candidates[a][0] // 9, rows.candidates[a][1])),
              ("col", (rows.candidates[a][0] % 9, rows.candidates[a][1])),
              ("box", ((rows.candidates[a][0] // 27) * 3 + (rows.candidates[a][0] % 9) // 3, rows.candidates[a][1])))}
    return {"mean_abs_corr": float(upper.mean()) if upper.size else 0.0,
            "share_abs_corr_over_0.5": float((upper > 0.5).mean()) if upper.size else 0.0,
            "constant_columns": int((~live).sum()), "cells": len(cells), "units": len(units),
            "near_certain_share": float((points[:, chosen].var(axis=0) < 1e-4).mean()),
            "overlap_with_priority": len(set(chosen) & set(reference))}


def stats():
    report = {}
    for board in BOARDS:
        rows, _ = board_rows(board)
        points = base_points(rows)
        orders = orderings(rows, points)
        reference = orders["priority"][:SIZE]
        report[str(board)] = {"candidates": len(rows.candidates),
                              "sets": {name: set_stats(rows, points, order[:SIZE], reference)
                                       for name, order in orders.items()}}
        print(board, {n: (round(v["mean_abs_corr"], 3), v["cells"], v["units"], round(v["near_certain_share"], 2))
                      for n, v in report[str(board)]["sets"].items()}, flush=True)
    STATS.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


def solve_job(task):
    board, name = task
    started = perf_counter()
    out = {"line": board, "ordering": name}
    try:
        rows, reference = board_rows(board)
        orders = orderings(rows, base_points(rows)) if not name.startswith(("random", "stratified")) else None
        if orders is None:
            size = len(rows.candidates)
            if name.startswith("random"):
                order = list(range(size))
                Random(int(name.split("_")[1])).shuffle(order)
            else:
                order = stratified(rows, int(name.split("_")[1]))
        else:
            order = orders[name]
        size = len(rows.candidates)
        model = rows.assemble(keys_for(rows, order[:SIZE]))
        point = lp(scout_cost(size, len(model[2])), model).x[:size]
        solution = integral_completion(rows, point)
        out.update(rows=model[0].shape[0], integral=solution is not None)
        if solution is not None:
            if tuple(solution) != tuple(reference):
                raise RuntimeError("Self-found solution disagrees with the reference")
            result = lp(exact_feasible(rows, model, solution), model)
            out["wrong_mass"] = float(-result.fun)
        out["sufficient"] = bool(solution is not None and out["wrong_mass"] <= ZERO)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def solve():
    names = ["variance", "variance_low", "priority"] + [f"random_{s}" for s in range(5)] + [f"stratified_{s}" for s in range(3)]
    partial = SOLVE.with_suffix(".jsonl")
    key = lambda r: (r["line"], r["ordering"])  # noqa: E731
    done, finished = resume_load(partial, key, lambda r: "error" not in r)
    results = list(done)
    tasks = [(b, n) for b in BOARDS for n in names if (b, n) not in finished]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(solve_job, t) for t in tasks]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"#{item['line']} {item['ordering']}: "
                  f"{item.get('error') or (item['integral'], item.get('wrong_mass'), round(item['seconds']))}",
                  file=sys.stderr, flush=True)
    results = sorted(resume_latest(results, key), key=lambda r: (r["line"], r["ordering"]))
    SOLVE.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stats", "solve"))
    args = parser.parse_args()
    stats() if args.stage == "stats" else solve()


if __name__ == "__main__":
    main()
