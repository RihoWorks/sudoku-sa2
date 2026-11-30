"""Integrality-directed scouting versus a random scout direction (step 24b).

Pre-registered before the first run (step 24 of RESEARCH_LOG.md); one plumbing check ran
``scout_mode="ids"`` on Norvig top95 #4 seed 0 only to see that the code path executes.

Idea (user): on the relaxation every cell sums to one, so I(x) = sum x(1-x) = 81 - |x|^2 is zero
exactly at integral points. Its linearisation at the previous scout point gives the next scout
objective: maximise 2 x_prev . x (here: minimise -x_prev/|x_prev| . x). This is a heuristic for a
non-convex problem; it can stall at a fractional point.

Variants (all: blind lookahead, warm trials, one anchor per round, limit 48, no per-LP time limit):
  baseline  random scout direction (seed s) in every round (step 14)
  ids       round 0 random (seed s), later rounds the integrality direction
  ids_mix   integrality direction + 0.2 x the unit random direction
Sets as in step 19: A six main boards x seeds 0-4; B three hard boards seed 0; C the six step 16
budget boards seed 0 with a 1200 s budget. 14 single-threaded workers; results appended as they finish.
H1: summed over seeds, ids needs fewer anchors than baseline on at least four of the six A boards.
H2: on B, ids needs fewer anchors in total than baseline.
H3: on C, ids reaches an exact proof or a zero wrong mass on more boards than baseline.
The same three statements are reported for ids_mix without a separate hypothesis.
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

from lp_batch_benchmark import BUDGET, boards  # noqa: E402
from lp_blind_lookahead_experiment import run  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows  # noqa: E402

VARIANTS = {"baseline": {}, "ids": {"scout_mode": "ids"}, "ids_mix": {"scout_mode": "ids_mix"}}
LIMIT = 48
NO_LIMIT = 1e9


def job(task):
    group, dataset, line, domains, reference, seed, variant = task
    rows = Rows.from_domains(domains)
    deadline = perf_counter() + BUDGET if group == "C" else None
    try:
        result = run(rows, reference, "lookahead", seed, warm=True, limit=LIMIT, deadline=deadline,
                     lp_time_limit=NO_LIMIT, **VARIANTS[variant])
    except Exception as error:
        return {"group": group, "dataset": dataset, "line": line, "seed": seed, "variant": variant,
                "error": f"{type(error).__name__}: {error}"}
    last = result["rounds"][-1]
    return {"group": group, "dataset": dataset, "line": line, "seed": seed, "variant": variant,
            "anchors": result["anchors"], "anchors_at_discovery": result["anchors_at_discovery"],
            "exact_dual": result["exact_dual"], "solution_found": result["solution_found"],
            "zero_wrong_mass": last.get("wrong_mass") is not None and last["wrong_mass"] <= 1e-9,
            "budget_exhausted": result.get("budget_exhausted", False), "flat_rounds": result["flat_rounds"],
            "simplex_iterations": result["simplex_iterations"], "pair_variables": result["constructed_pairs"],
            "seconds": result["seconds"], "support_rows": result["support_rows"],
            "sequence": [step["added"] for step in result["rounds"] if "added" in step]}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    partial = args.output.with_suffix(".jsonl")
    done = [json.loads(x) for x in partial.read_text(encoding="utf-8").splitlines()] if partial.exists() else []
    finished = {(r["group"], r["dataset"], r["line"], r["seed"], r["variant"]) for r in done}
    tasks = [(g, d, l, dom, ref, s, v) for g, d, l, dom, ref, seeds in boards() for s in seeds for v in VARIANTS]
    tasks = [t for t in tasks if (t[0], t[1], t[2], t[5], t[6]) not in finished]
    tasks.sort(key=lambda t: {"C": 0, "B": 1, "A": 2}[t[0]])
    results = list(done)
    with ProcessPoolExecutor(max_workers=14) as pool:
        for future in as_completed([pool.submit(job, t) for t in tasks]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"{item['group']} {item['dataset']} #{item['line']} s{item['seed']} {item['variant']}: "
                  f"{item.get('error') or (item['anchors'], item['exact_dual'], round(item['seconds']))}",
                  file=sys.stderr, flush=True)
    results.sort(key=lambda r: (r["group"], r["dataset"], r["line"], r["seed"], list(VARIANTS).index(r["variant"])))
    args.output.write_text(json.dumps({"variants": VARIANTS, "limit": LIMIT, "budget": BUDGET, "results": results},
                                      indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
