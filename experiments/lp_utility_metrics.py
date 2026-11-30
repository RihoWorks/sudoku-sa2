"""Which blind measure of an anchor's value predicts its value for the proof (step 22)?

Pre-registered before any metric was viewed (step 22 of RESEARCH_LOG.md). A timing check ran the
largest state (index 11, 919 s) and printed only its run time and record keys; its values were discarded.

States: from lp_score_record.jsonl (step 20), for each of the nine boards the scout rounds at
positions floor(q * (n - 1)), q in (0.25, 0.5, 0.75), of its n scored scout rounds: 27 fixed states.
In each state every unused anchor a is added on its own (warm trials, no LP time limit) and these
gains are measured, each as the decrease of a minimization optimum, so all are >= 0:

  target   dFw     drop of the maximal wrong mass (reference solution; evaluation only)
  M0 baseline      the recorded step 20 lookahead score (minimal move of the scout point; one direction)
  M1 width1        width decrease along one Gaussian direction d1: gain(min d1.x) + gain(min -d1.x)
  M2 mean_width    mean width decrease over 8 Gaussian directions (an estimate of mean-width change)
  M3 half_width8   mean one-sided gain over the same 8 directions (min side only)
  M4 ranges        summed range decrease of 8 candidates drawn among those with a positive range
  M5 dispersion    decrease of the mean pairwise L1 distance between the 16 optimal points of M2

Directions and range candidates are drawn per state with seed 291131 + state index; directions are
standard Gaussian over the open candidate coordinates.

Evaluation per state (states where every dFw is zero are excluded and counted):
  Spearman correlation between metric and dFw over the unused anchors, and
  top-8 recall: whether the metric's 8 highest anchors include an anchor with maximal dFw.
Decision: a metric is promising if its median Spearman is >= 0.5, above that of M0, and its
top-8 recall is >= 80% of the non-flat states.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from itertools import combinations  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import sys  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from lp_activation_analysis import board_rows  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, exact_feasible  # noqa: E402
from lp_lookahead_warm import _Warm  # noqa: E402

DIRECTIONS = 8
RANGE_CANDIDATES = 8
SEED = 291131
ZERO = 1e-7
NO_LIMIT = 1e9
METRICS = ("M0_baseline", "M1_width1", "M2_mean_width", "M3_half_width8", "M4_ranges", "M5_dispersion")


def states():
    sources = board_rows()
    chosen = []
    for board in map(json.loads, artifact("lp_score_record.jsonl").read_text(encoding="utf-8").splitlines()):
        sequence = [r["added_index"] for r in board["rounds"] if r.get("added_index") is not None]
        scout = [r for r in board["rounds"] if r["trials"] and r["phase"] == "scout"]
        for q in (0.25, 0.5, 0.75):
            step = scout[int(q * (len(scout) - 1))]
            domains, reference = sources[board["dataset"], board["line"]]
            chosen.append({"dataset": board["dataset"], "line": board["line"], "q": q, "anchors": step["anchors"],
                           "selected": sequence[:step["anchors"]], "domains": domains, "reference": reference,
                           "baseline": {e[0]: e[1] for e in step["trials"]}})
    return chosen


def mean_pairwise_l1(points):
    return float(np.mean([np.abs(p - q).sum() for p, q in combinations(points, 2)]))


def state_job(args):
    index, state = args
    rows = Rows.from_domains(state["domains"])
    n = len(rows.candidates)
    model = rows.assemble(keys_for(rows, state["selected"]))
    pairs = len(model[2])
    rng = np.random.default_rng(SEED + index)
    pad = lambda c: np.concatenate((c, np.zeros(pairs)))  # noqa: E731
    unused = [a for a in range(n) if a not in set(state["selected"])]
    # Target.
    target = _Warm(rows, model, exact_feasible(rows, model, state["reference"]), NO_LIMIT)
    d_fw = {a: target.trial(a) - target.value for a in unused}
    # Directions (both signs) with optimal points for the dispersion metric.
    directions = rng.standard_normal((DIRECTIONS, n))
    gain = {a: np.zeros((DIRECTIONS, 2)) for a in unused}
    base_points, trial_points = [], {a: [] for a in unused}
    for k in range(DIRECTIONS):
        for s, sign in enumerate((1.0, -1.0)):
            warm = _Warm(rows, model, pad(sign * directions[k]), NO_LIMIT)
            base_points.append(np.array(warm.highs.getSolution().col_value[:n]))
            for a in unused:
                gain[a][k, s] = warm.trial(a, want_x=True) - warm.value
                trial_points[a].append(warm.last_x)
    base_dispersion = mean_pairwise_l1(base_points)
    # Candidate ranges: base ranges for all candidates, then 8 with a positive range.
    ranges = {}
    for i in range(n):
        e = np.zeros(n)
        e[i] = 1.0
        low = _Warm(rows, model, pad(e), NO_LIMIT).value
        high = -_Warm(rows, model, pad(-e), NO_LIMIT).value
        ranges[i] = high - low
    open_coordinates = [i for i in range(n) if ranges[i] > ZERO]
    picked = sorted(rng.choice(open_coordinates, size=min(RANGE_CANDIDATES, len(open_coordinates)), replace=False).tolist())
    range_gain = {a: 0.0 for a in unused}
    for i in picked:
        for sign in (1.0, -1.0):
            e = np.zeros(n)
            e[i] = sign
            warm = _Warm(rows, model, pad(e), NO_LIMIT)
            for a in unused:
                range_gain[a] += warm.trial(a) - warm.value
    records = []
    for a in unused:
        records.append({"anchor": a, "dFw": d_fw[a], "M0_baseline": state["baseline"].get(a, 0.0),
                        "M1_width1": float(gain[a][0].sum()), "M2_mean_width": float(gain[a].sum(axis=1).mean()),
                        "M3_half_width8": float(gain[a][:, 0].mean()), "M4_ranges": range_gain[a],
                        "M5_dispersion": base_dispersion - mean_pairwise_l1(trial_points[a])})
    return {"index": index, "dataset": state["dataset"], "line": state["line"], "q": state["q"],
            "anchors": state["anchors"], "open_candidates": n, "base_dispersion": base_dispersion,
            "range_candidates": picked, "open_coordinates": len(open_coordinates), "records": records}


def evaluate(results):
    per_metric = {m: {"rho": [], "top8": []} for m in METRICS}
    flat = 0
    for state in results:
        target = np.array([r["dFw"] for r in state["records"]])
        if target.max() <= ZERO:
            flat += 1
            continue
        best = {r["anchor"] for r in state["records"] if r["dFw"] >= target.max() - ZERO}
        for m in METRICS:
            values = np.array([r[m] for r in state["records"]])
            rho = spearmanr(values, target).statistic if np.ptp(values) > 0 else 0.0
            per_metric[m]["rho"].append(float(rho))
            order = sorted(state["records"], key=lambda r: (r[m], -r["anchor"]), reverse=True)[:8]
            per_metric[m]["top8"].append(bool(best & {r["anchor"] for r in order}))
    summary = {"states": len(results), "flat_states_excluded": flat}
    base_median = float(np.median(per_metric["M0_baseline"]["rho"])) if per_metric["M0_baseline"]["rho"] else None
    for m, v in per_metric.items():
        median = float(np.median(v["rho"])) if v["rho"] else None
        recall = sum(v["top8"]) / len(v["top8"]) if v["top8"] else None
        summary[m] = {"median_rho": median, "top8_recall": recall, "rho_per_state": v["rho"],
                      "promising": bool(median is not None and median >= 0.5 and recall is not None and recall >= 0.8
                                        and (m == "M0_baseline" or median > base_median))}
    return summary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    parser.add_argument("--only", type=int, help="run one state index (smoke test)")
    args = parser.parse_args()
    chosen = list(enumerate(states()))
    if args.only is not None:
        chosen = [chosen[args.only]]
    partial = args.output.with_suffix(".jsonl")
    done = {}
    if partial.exists():
        done = {r["index"]: r for r in map(json.loads, partial.read_text(encoding="utf-8").splitlines())}
    todo = [c for c in chosen if c[0] not in done]
    with ProcessPoolExecutor(max_workers=min(14, len(todo) or 1)) as pool:
        futures = {pool.submit(state_job, c): c[0] for c in todo}
        for future in as_completed(futures):
            try:
                item = future.result()
            except Exception as error:  # recorded, the rest continues
                item = {"index": futures[future], "error": f"{type(error).__name__}: {error}"}
            done[item["index"]] = item
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"state {item['index']} done {item.get('error', '')}", file=sys.stderr, flush=True)
    results = [done[i] for i, _ in chosen if i in done and "error" not in done[i]]
    report = {"errors": [done[i] for i, _ in chosen if i in done and "error" in done[i]],
              "summary": evaluate(results)}
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report["summary"].items()}, indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
