"""Row ablation inside the low-variance anchors: which product rows are needed? (step 36)

Pre-registered before any result of this script was seen (step 36 of RESEARCH_LOG.md).

Background (step 35): in the exact certificates the rows of low-variance anchors act mostly as caps
sum_i x_ai <= x_a on pair variables (negative dual), while high-variance candidates are expressed
through their pairs. Step 35 was correlational. This step removes rows and re-solves (causal test)
and checks whether rows can be chosen inside an anchor to shrink the model (practical test).

Models: the 30 budget boards, var_low ordering (cached base points, seeds 0-127), at the size where
the step 34 pipeline proved the board (96 on 28 boards, 128 on #257 and #343). The anchor rows
(a, g) of the model are scored by h(a, g) = max C_ii over the partners i of the row (the
candidates whose pair column x_ai the row contains). The group rows (anchor None) are always kept.

Variants (f = 1/3 of the anchor rows removed, rounded down):
  full            all rows (control; step 34 says sufficient on 30/30)
  drop_stable     remove the f rows with the smallest h (all partners stable)
  drop_uncertain  remove the f rows with the largest h (an uncertain partner)
  drop_random_s   remove f random rows, seeds s = 0, 1, 2
Per model: the blind scouting LP (lp_doubling.scout_cost, Random(0)) and, if its point is integral,
the uniqueness LP with the self-found solution; sufficient = integral point and wrong mass <= 1e-6
(lp_doubling.ZERO), as in steps 32-34. No exact certificates are built here. LP time is recorded.
Ties in h are broken by row order. The variants keep the same number of rows; the number of
pair columns differs (it is recorded).

Pre-registered hypotheses:
H1 (M1, stable caps are dispensable): drop_stable is sufficient on >= 24 of 30 boards.
H2 (M1, caps on uncertain partners are needed): drop_uncertain is sufficient on <= 10 of 30.
H3 (selection beats chance): drop_stable is sufficient on at least as many boards as each of the
    three random seeds, and drop_uncertain on at most as many as each.
Descriptive: the median LP time of drop_stable relative to full on the boards where both are
sufficient, and row and column counts.

Runs as one tracked background job, 5 workers, nothing else heavy at the same time. Results are
appended to lp_row_ablation.jsonl as they finish; a rerun resumes.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
from random import Random
import sys
from time import perf_counter

import numpy as np

from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from lp_doubling import ZERO, lp, scout_cost
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, exact_feasible, integral_completion
from sudoku_lp.lp_experiment_rules_9x9 import decode
from lp_full_sa2_check import records
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load

BOARDS = (11, 33, 62, 88, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 219, 221, 239, 251,
          257, 274, 284, 311, 318, 339, 343, 360, 371)
VARIANTS = ("full", "drop_stable", "drop_uncertain", "drop_random_0", "drop_random_1", "drop_random_2")
WORKERS = 5
OUTPUT = artifact("lp_row_ablation.json")
PARTIAL = artifact("lp_row_ablation.jsonl")
PROGRESS = artifact("lp_row_ablation_progress.log")


def proved_sizes():
    results = json.loads(artifact("lp_lowvar_pipeline_budget.json").read_text())["results"]
    return {r["line"]: r["proved_at"] for r in results if r["ordering"] == "var_low"}


def partners(rows, key):
    anchor = key[0]
    out = []
    for column, _ in rows.terms(key):
        if isinstance(column, tuple):
            out.append(column[1] if column[0] == anchor else column[0])
    return out


def variant_keys(rows, var, size, variant):
    order = sorted(range(len(var)), key=lambda a: (var[a], a))
    keys = keys_for(rows, order[:size])
    base = [k for k in keys if k[0] is None]
    anchored = [k for k in keys if k[0] is not None]
    drop = len(anchored) // 3
    if variant == "full":
        return keys, 0
    if variant.startswith("drop_random_"):
        index = list(range(len(anchored)))
        Random(int(variant.rsplit("_", 1)[1])).shuffle(index)
        removed = set(index[:drop])
    else:
        h = [max((var[i] for i in partners(rows, k)), default=0.0) for k in anchored]
        ranked = sorted(range(len(anchored)), key=lambda r: (h[r], r))
        removed = set(ranked[:drop] if variant == "drop_stable" else ranked[-drop:])
    return base + [k for r, k in enumerate(anchored) if r not in removed], len(removed)


def job(task):
    board, size, variant = task
    started = perf_counter()
    out = {"board": board, "anchors": size, "variant": variant}
    try:
        record = records()[board]
        rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        reference = decode(record["solution"])
        var = np.load(artifact(f"lp_lowvar_points_{board}.npz"))["points"].var(axis=0)
        keys, removed = variant_keys(rows, var, size, variant)
        model = rows.assemble(keys)
        n = len(rows.candidates)
        out.update(rows=int(model[0].shape[0]), columns=int(model[0].shape[1]), removed_rows=removed)
        point = lp(scout_cost(n, len(model[2])), model).x[:n]
        solution = integral_completion(rows, point)
        out["integral"] = solution is not None
        if solution is not None:
            if tuple(solution) != tuple(reference):
                raise RuntimeError("Self-found solution disagrees with the reference")
            out["wrong_mass"] = float(-lp(exact_feasible(rows, model, solution), model).fun)
        out["sufficient"] = bool(out["integral"] and out["wrong_mass"] <= ZERO)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def key_of(result):
    return (result["board"], result["variant"])


def main():
    parser = ArgumentParser()
    parser.add_argument("--boards", type=int, nargs="*")
    parser.add_argument("--variants", nargs="*", default=list(VARIANTS))
    parser.add_argument("--smoke", action="store_true", help="print row counts only, solve nothing")
    args = parser.parse_args()
    sizes = proved_sizes()
    boards = args.boards or BOARDS
    if args.smoke:
        for board in boards:
            record = records()[board]
            rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
            var = np.load(artifact(f"lp_lowvar_points_{board}.npz"))["points"].var(axis=0)
            for variant in args.variants:
                keys, removed = variant_keys(rows, var, sizes[board], variant)
                print(board, sizes[board], variant, len(keys), removed, flush=True)
        return
    _, done = resume_load(PARTIAL, key_of, lambda r: "error" not in r)
    tasks = [(b, sizes[b], v) for b in boards for v in args.variants if (b, v) not in done]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, PARTIAL.open("a", encoding="utf-8") as stream, \
            PROGRESS.open("a", encoding="utf-8") as progress:
        futures = [pool.submit(job, t) for t in tasks]
        for count, future in enumerate(as_completed(futures), 1):
            result = future.result()
            stream.write(json.dumps(result) + "\n")
            stream.flush()
            progress.write(f"{count}/{len(tasks)} {result['board']} {result['variant']} "
                           f"{result.get('sufficient', result.get('error'))} {result['seconds']:.1f}s\n")
            progress.flush()
    results = resume_latest(resume_load(PARTIAL, key_of, lambda r: True)[0], key_of)
    summary = {}
    for variant in VARIANTS:
        rs = [r for r in results if r["variant"] == variant]
        summary[variant] = {"jobs": len(rs), "sufficient": sum(r.get("sufficient", False) for r in rs),
                            "errors": sum("error" in r for r in rs)}
    full = {r["board"]: r for r in results if r["variant"] == "full" and r.get("sufficient")}
    ratios = [r["seconds"] / full[r["board"]]["seconds"] for r in results
              if r["variant"] == "drop_stable" and r.get("sufficient") and r["board"] in full]
    s = {v: summary[v]["sufficient"] for v in VARIANTS}
    randoms = [s[f"drop_random_{i}"] for i in range(3)]
    report = {"summary": summary, "median_time_ratio_drop_stable_vs_full": float(np.median(ratios)) if ratios else None,
              "verdict": {"H1": s["drop_stable"] >= 24, "H2": s["drop_uncertain"] <= 10,
                          "H3": all(s["drop_stable"] >= x for x in randoms) and all(s["drop_uncertain"] <= x
                                                                                   for x in randoms)},
              "results": sorted(results, key=lambda r: (r["board"], VARIANTS.index(r["variant"])))}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: report[k] for k in ("summary", "median_time_ratio_drop_stable_vs_full", "verdict")},
                     indent=1))


if __name__ == "__main__":
    sys.exit(main())
