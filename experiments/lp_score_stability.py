"""Record every lookahead score and analyse offline how much of that information is needed.

Pre-registered before the recording run (step 20 of RESEARCH_LOG.md). One validation run on
Tdoku 1106 #2 was made beforehand (same choices as step 14, no lower-bound violation), and the
analysis code was smoke-tested on Tdoku 1106 #1, which is not one of the recorded boards; its
output was seen before the thresholds below were committed, and they were not changed.

Recording (``record``): the unchanged baseline ``lookahead`` (one anchor per round, warm trials,
seed 0, at most 48 anchors) on the three hard boards and the six step 19 C boards, the latter with
the 1200 s board budget. No per-LP time limit (1e9 s) so that no LP can abort a run. Every round
stores for every trial anchor: gain, move, simplex iterations, and the dual simplex objective after
10, 50 and 200 cumulative iterations (lower bounds of these minimization LPs). Nine boards run in
nine parallel processes. Validity: the hard-board anchor sequences must equal step 14.

Analysis (``analyze``), per board along the recorded trajectory; rounds where every gain is zero
are excluded from rank statistics and counted:
  Q1 Spearman correlation of the gains of consecutive rounds over anchors unused in both.
  Q2 Share of rounds whose best anchor was among the previous round's top 10 / 20 / 30.
  Q3 Share of anchors with zero gain in a round that reach the next round's top 10.
  Q4 Q1 and Q2 split into the first and second half of each board's rounds.
  Q5 Simplex iterations of zero-gain versus positive-gain trials (the step 18 explanation).
  S1 Lazy top-k: re-evaluate only the previous round's top k; agreement with the true choice
     (strict: same anchor; loose: same rounded gain) and the share of trial iterations saved.
  S2 Two-stage: rank all anchors by the lower bound after 50 iterations, solve the top m (5, 10)
     to optimality; agreement and iterations saved (each skipped trial still costs 50).
Decision thresholds:
  H1 lazy evaluation is worth implementing if median Q1 >= 0.7 and Q2(top 20) >= 90%.
  H2 two-stage evaluation is worth implementing if S2 with m = 10 agrees (loose) in >= 90% of rounds
     while saving >= 50% of trial iterations.
  H3 the step 18 explanation holds if the median iterations of zero-gain trials are at most one
     fifth of those of positive-gain trials.
In uniqueness-phase rounds (rare: a found solution usually ends the run at once) S2 uses the exact
gains because no lower bound of the gain is recorded for them.
Simulations follow the recorded trajectory; once a strategy would choose differently, its later
rounds are not observed. This limitation is reported, not corrected.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from lp_batch_benchmark import BUDGET, BUDGET_BOARDS, boards  # noqa: E402
from lp_blind_lookahead_experiment import run  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows  # noqa: E402
from lp_warm_benchmark import archived, trajectory  # noqa: E402

CHECKPOINTS = (10, 50, 200)
LIMIT = 48
NO_LIMIT = 1e9
RECORD = artifact("lp_score_record.jsonl")


def record_job(task):
    group, dataset, line, domains, reference = task
    rows = Rows.from_domains(domains)
    from sudoku_lp.lp_experiment_9x9 import candidate_label
    index = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
    deadline = perf_counter() + BUDGET if group == "C" else None
    try:
        result = run(rows, reference, "lookahead", 0, warm=True, limit=LIMIT, deadline=deadline,
                     lp_time_limit=NO_LIMIT, checkpoints=CHECKPOINTS)
    except Exception as error:
        return {"group": group, "dataset": dataset, "line": line, "error": f"{type(error).__name__}: {error}"}
    return {"group": group, "dataset": dataset, "line": line, "open_candidates": len(rows.candidates),
            "anchors": result["anchors"], "exact_dual": result["exact_dual"],
            "solution_found": result["solution_found"], "budget_exhausted": result.get("budget_exhausted", False),
            "seconds": result["seconds"], "simplex_iterations": result["simplex_iterations"],
            "sequence": [step["added"] for step in result["rounds"] if "added" in step],
            "rounds": [{"phase": step["phase"], "anchors": step["anchors"], "added": step.get("added"),
                        "added_index": index.get(step.get("added")), "trials": step.get("trials")}
                       for step in result["rounds"]]}


def record():
    tasks = [(g, ds, line, dom, ref) for g, ds, line, dom, ref, _ in boards() if g in ("B", "C")]
    done = set()
    if RECORD.exists():
        done = {(r["dataset"], r["line"]) for r in map(json.loads, RECORD.read_text(encoding="utf-8").splitlines())}
    tasks = [t for t in tasks if (t[1], t[2]) not in done]
    with ProcessPoolExecutor(max_workers=len(tasks) or 1) as pool:
        for future in as_completed([pool.submit(record_job, t) for t in tasks]):
            item = future.result()
            with RECORD.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"{item['dataset']} #{item['line']}: {item.get('error') or (item['anchors'], item['exact_dual'])}",
                  file=sys.stderr, flush=True)


def scored_rounds(board):
    """Rounds that evaluated trials, as (gains dict, iterations dict, lb50 dict, chosen anchor)."""
    out = []
    for step in board["rounds"]:
        if not step["trials"] or step["added_index"] is None:
            # A budget board's last round can stop during its trials and then has no chosen anchor;
            # such interrupted rounds were wrongly analysed until the Codex review (2026-11-29).
            continue
        gains, iters, lb50 = {}, {}, {}
        for entry in step["trials"]:
            anchor, gain, move, it_move, trace_move = entry[:5]
            gains[anchor] = round(gain, 7)
            iters[anchor] = it_move + (entry[5] if len(entry) > 5 else 0)
            trace = entry[6] if len(entry) > 5 and step["phase"] == "uniqueness" else trace_move
            # Lower bound of the gain after 50 iterations (or the exact value if solved earlier).
            if step["phase"] == "scout":
                bound = next((v for it, v in (trace or []) if it == 50), None)
                lb50[anchor] = gain if bound is None else min(bound, gain)
            else:
                lb50[anchor] = gain  # see analysis note: uniqueness rounds are few
        out.append((gains, iters, lb50, step["added_index"], step["phase"]))
    return out


def best(gains):
    top = max(gains.values())
    return top, {a for a, g in gains.items() if g >= top - 1e-7}


def analyze(output):
    boards_data = [json.loads(line) for line in RECORD.read_text(encoding="utf-8").splitlines()]
    hard_archive = archived("lp_blind_lookahead_exploratory.json")
    report = {"boards": [], "validity": {}}
    q1, q2 = [], {10: [], 20: [], 30: []}
    q1_half, q2_half = {"early": [], "late": []}, {"early": [], "late": []}
    q3_hits = q3_total = 0
    zero_it, pos_it = [], []
    s1 = {k: {"strict": 0, "loose": 0, "rounds": 0, "saved": 0, "total": 0} for k in (10, 20, 30)}
    s2 = {m: {"strict": 0, "loose": 0, "rounds": 0, "saved": 0, "total": 0} for m in (5, 10)}
    flat_rounds = 0
    for board in boards_data:
        if "error" in board:
            report["boards"].append(board)
            continue
        if board["group"] == "B":
            old = hard_archive[board["dataset"], board["line"], 0]
            report["validity"][f"{board['dataset']}#{board['line']}"] = (
                board["sequence"] == [step.get("added") for step in old["rounds"] if step.get("added")])
        rounds = scored_rounds(board)
        for gains, iters, _, _, _ in rounds:
            for a, g in gains.items():
                (zero_it if g <= 1e-7 else pos_it).append(iters[a])
        half = len(rounds) / 2
        for index, (gains, iters, lb50, chosen, phase) in enumerate(rounds):
            top, winners = best(gains)
            total = sum(iters.values())
            if top <= 1e-7:
                flat_rounds += 1
            # S2 does not need a previous round.
            if top > 1e-7:
                ranked = sorted(gains, key=lambda a: lb50[a], reverse=True)
                for m in s2:
                    picked = ranked[:m]
                    choice = max(picked, key=lambda a: gains[a])
                    s2[m]["rounds"] += 1
                    s2[m]["strict"] += choice == chosen
                    s2[m]["loose"] += gains[choice] >= top - 1e-7
                    cost = sum(min(iters[a], 50) for a in gains if a not in picked) + sum(iters[a] for a in picked)
                    s2[m]["saved"] += total - cost
                    s2[m]["total"] += total
            if index == 0:
                continue
            prev = rounds[index - 1][0]
            common = [a for a in gains if a in prev]
            if top > 1e-7 and max(prev.values()) > 1e-7 and len(common) > 2:
                rho = spearmanr([prev[a] for a in common], [gains[a] for a in common]).statistic
                if rho == rho:
                    q1.append(rho)
                    q1_half["early" if index < half else "late"].append(rho)
                prev_rank = sorted(prev, key=lambda a: prev[a], reverse=True)
                for k in q2:
                    hit = bool(winners & set(prev_rank[:k]))
                    q2[k].append(hit)
                    if k == 20:
                        q2_half["early" if index < half else "late"].append(hit)
                top10 = set(sorted(gains, key=lambda a: gains[a], reverse=True)[:10])
                zeros = [a for a in common if prev[a] <= 1e-7]
                q3_total += len(zeros)
                q3_hits += sum(a in top10 and gains[a] > 1e-7 for a in zeros)
                for k in s1:
                    pool = [a for a in prev_rank[:k] if a in gains]
                    choice = max(pool, key=lambda a: gains[a]) if pool else None
                    s1[k]["rounds"] += 1
                    s1[k]["strict"] += choice is not None and choice == chosen
                    s1[k]["loose"] += choice is not None and gains[choice] >= top - 1e-7
                    s1[k]["saved"] += total - sum(iters[a] for a in pool)
                    s1[k]["total"] += total
        report["boards"].append({k: board[k] for k in ("group", "dataset", "line", "anchors", "exact_dual",
                                                      "solution_found", "budget_exhausted", "seconds",
                                                      "simplex_iterations")} | {"scored_rounds": len(rounds)})
    share = lambda xs: (sum(xs) / len(xs)) if xs else None  # noqa: E731
    med = lambda xs: float(np.median(xs)) if xs else None  # noqa: E731
    summary = {
        "flat_rounds_excluded": flat_rounds,
        "Q1_median_rho": med(q1), "Q1_count": len(q1),
        "Q2_top_k_share": {k: share(v) for k, v in q2.items()},
        "Q3_zero_to_top10_share": q3_hits / q3_total if q3_total else None,
        "Q4": {"median_rho": {h: med(v) for h, v in q1_half.items()}, "top20_share": {h: share(v) for h, v in q2_half.items()}},
        "Q5": {"median_iterations_zero_gain": med(zero_it), "median_iterations_positive_gain": med(pos_it),
               "zero_trials": len(zero_it), "positive_trials": len(pos_it),
               "share_of_iterations_in_positive": sum(pos_it) / (sum(pos_it) + sum(zero_it))},
        "S1": {k: {**v, "strict_share": v["strict"] / v["rounds"] if v["rounds"] else None,
                   "loose_share": v["loose"] / v["rounds"] if v["rounds"] else None,
                   "saved_share": v["saved"] / v["total"] if v["total"] else None} for k, v in s1.items()},
        "S2": {m: {**v, "strict_share": v["strict"] / v["rounds"] if v["rounds"] else None,
                   "loose_share": v["loose"] / v["rounds"] if v["rounds"] else None,
                   "saved_share": v["saved"] / v["total"] if v["total"] else None} for m, v in s2.items()},
    }
    summary["H1_lazy_worth_it"] = bool(summary["Q1_median_rho"] is not None and summary["Q1_median_rho"] >= 0.7
                                       and (summary["Q2_top_k_share"][20] or 0) >= 0.9)
    summary["H2_two_stage_worth_it"] = bool((summary["S2"][10]["loose_share"] or 0) >= 0.9
                                            and (summary["S2"][10]["saved_share"] or 0) >= 0.5)
    summary["H3_zero_trials_cheap"] = bool(summary["Q5"]["median_iterations_zero_gain"] is not None
                                           and summary["Q5"]["median_iterations_zero_gain"]
                                           <= summary["Q5"]["median_iterations_positive_gain"] / 5)
    report["summary"] = summary
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summary, indent=1))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("record", "analyze"))
    parser.add_argument("--output", type=artifact, default=artifact("lp_score_stability.json"))
    args = parser.parse_args()
    record() if args.mode == "record" else analyze(args.output)


if __name__ == "__main__":
    main()
