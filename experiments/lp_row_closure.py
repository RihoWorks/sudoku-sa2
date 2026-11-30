"""Partner stability or closed pairs? A matched row ablation (step 38).

Pre-registered before any result of this script was seen (step 38 of RESEARCH_LOG.md).

Background (step 36): removing the third of the anchor rows whose partners are most stable (smallest
h = max partner C_ii) left 0/30 models sufficient; removing the third with the most uncertain
partner left 14/30; random thirds 2-3/30. Exploratory: the stable rows have more partners that are
themselves anchors (45-68 % vs 34-38 %), i.e. more closed pairs x_ai with a row at both ends. This
step separates the two properties with matched removals.

Models as in step 36: 30 budget boards, var_low ordering, the size proved in step 34, group rows
always kept. Per anchor row r: h_r = max C_ii over its partners, s_r = share of its partners that
are anchors of the model. Ties are broken by one Random(0) permutation of the rows.

Variants (about a third of the anchor rows removed in each):
  closed_hmatched     rows split into 10 strata by h; in each, remove the third with the largest s
  open_hmatched       same strata; remove the third with the smallest s
  stable_smatched     rows split into 10 strata by s; in each, remove the third with the smallest h
  uncertain_smatched  same strata; remove the third with the largest h
(stratum of n rows: round(n / 3) rows removed; the count is recorded.)
Sufficient: integral scouting point and wrong mass <= 1e-6, as in steps 32-36.

Pre-registered hypotheses:
H1 (closed pairs matter at equal stability): open_hmatched is sufficient on at least 8 more boards
    than closed_hmatched (removing closed rows hurts more).
H2 (stability matters at equal closure): uncertain_smatched is sufficient on at least 8 more boards
    than stable_smatched.
Both, one or neither may hold. Descriptive: the mean s and h of the removed rows per variant (the
matching check), and pair-column counts.

One tracked background job, 5 workers, nothing else heavy at the same time; JSONL resume.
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
from lp_row_ablation import BOARDS, partners, proved_sizes

VARIANTS = ("closed_hmatched", "open_hmatched", "stable_smatched", "uncertain_smatched")
WORKERS = 5
STRATA = 10
OUTPUT = artifact("lp_row_closure.json")
PARTIAL = artifact("lp_row_closure.jsonl")
PROGRESS = artifact("lp_row_closure_progress.log")


def board_model(board):
    record = records()[board]
    rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
    var = np.load(artifact(f"lp_lowvar_points_{board}.npz"))["points"].var(axis=0)
    return rows, var, decode(record["solution"])


def variant_keys(rows, var, size, variant):
    order = sorted(range(len(var)), key=lambda a: (var[a], a))
    anchors = set(order[:size])
    keys = keys_for(rows, order[:size])
    base = [k for k in keys if k[0] is None]
    anchored = [k for k in keys if k[0] is not None]
    parts = [partners(rows, k) for k in anchored]
    h = np.array([max((var[i] for i in p), default=0.0) for p in parts])
    s = np.array([np.mean([i in anchors for i in p]) if p else 0.0 for p in parts])
    tie = list(range(len(anchored)))
    Random(0).shuffle(tie)
    stratify, select = (h, s) if variant.endswith("hmatched") else (s, h)
    largest = variant in ("closed_hmatched", "uncertain_smatched")
    ranked = sorted(range(len(anchored)), key=lambda r: (stratify[r], tie[r]))
    removed = set()
    for stratum in np.array_split(np.array(ranked), STRATA):
        inner = sorted(stratum.tolist(), key=lambda r: (select[r], tie[r]), reverse=largest)
        removed.update(inner[:round(len(inner) / 3)])
    idx = sorted(removed)
    stats = {"removed_rows": len(idx), "anchor_rows": len(anchored), "removed_mean_s": float(s[idx].mean()),
             "removed_mean_h": float(h[idx].mean()), "all_mean_s": float(s.mean()), "all_mean_h": float(h.mean())}
    return base + [k for r, k in enumerate(anchored) if r not in removed], stats


def job(task):
    board, size, variant = task
    started = perf_counter()
    out = {"board": board, "anchors": size, "variant": variant}
    try:
        rows, var, reference = board_model(board)
        keys, stats = variant_keys(rows, var, size, variant)
        out.update(stats)
        model = rows.assemble(keys)
        n = len(rows.candidates)
        out.update(rows=int(model[0].shape[0]), columns=int(model[0].shape[1]))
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
    parser.add_argument("--smoke", action="store_true", help="print the matching statistics only, solve nothing")
    args = parser.parse_args()
    sizes = proved_sizes()
    boards = args.boards or BOARDS
    if args.smoke:
        for board in boards:
            rows, var, _ = board_model(board)
            for variant in VARIANTS:
                print(board, variant, json.dumps(variant_keys(rows, var, sizes[board], variant)[1]), flush=True)
        return
    _, done = resume_load(PARTIAL, key_of, lambda r: "error" not in r)
    tasks = [(b, sizes[b], v) for b in boards for v in VARIANTS if (b, v) not in done]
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
        ok = [r for r in rs if "error" not in r]
        summary[variant] = {"jobs": len(rs), "sufficient": sum(r.get("sufficient", False) for r in rs),
                            "integral": sum(r.get("integral", False) for r in rs),
                            "errors": len(rs) - len(ok),
                            "mean_removed_s": float(np.mean([r["removed_mean_s"] for r in ok])) if ok else None,
                            "mean_removed_h": float(np.mean([r["removed_mean_h"] for r in ok])) if ok else None,
                            "mean_all_s": float(np.mean([r["all_mean_s"] for r in ok])) if ok else None,
                            "mean_all_h": float(np.mean([r["all_mean_h"] for r in ok])) if ok else None}
    s = {v: summary[v]["sufficient"] for v in VARIANTS}
    report = {"summary": summary,
              "verdict": {"H1": s["open_hmatched"] - s["closed_hmatched"] >= 8,
                          "H2": s["uncertain_smatched"] - s["stable_smatched"] >= 8},
              "results": sorted(results, key=lambda r: (r["board"], VARIANTS.index(r["variant"])))}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: report[k] for k in ("summary", "verdict")}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
