"""2 x 2: random or integrality-directed scouting x one or two anchors per round (step 25).

Pre-registered before the first run (step 25 of RESEARCH_LOG.md). Three cells exist already and are
read from their archives, all run with warm trials, anchor limit 48 and 14 workers on the same sets:
  random + 1 anchor   step 24b ``baseline``  (lp_ids_benchmark.json)
  random + 2 anchors  step 19 ``batch2``     (lp_batch_benchmark.json; per-LP limit 120 s there)
  ids    + 1 anchor   step 24b ``ids``       (lp_ids_benchmark.json)
Only the fourth cell is run now:
  ids    + 2 anchors  ``ids_batch2``: scout_mode="ids", batch=2, no per-LP time limit
Sets as in steps 19 and 24b: A six main boards x seeds 0-4, B three hard boards seed 0, C the six
step 16 budget boards seed 0 with a 1200 s budget. A board is "decided" when the run ends with an
exact proof or a zero wrong mass.
H1: ids_batch2 decides at least three of the six C boards (ids decided 2, batch2 1, baseline 0).
H2: over A+B, ids_batch2 needs at most as many simplex iterations as batch2 (5.67 M) and as ids (6.63 M).
H3: ids_batch2 reaches an exact proof in all 33 A+B runs.
The warm trials now retry once from scratch when HiGHS reports a status other than optimal or time
limit (added after the step 24b ids_mix error; no effect on choices when the warm solve succeeds).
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

VARIANT = {"scout_mode": "ids", "batch": 2}
LIMIT = 48
NO_LIMIT = 1e9


def job(task):
    group, dataset, line, domains, reference, seed = task
    rows = Rows.from_domains(domains)
    deadline = perf_counter() + BUDGET if group == "C" else None
    try:
        result = run(rows, reference, "lookahead", seed, warm=True, limit=LIMIT, deadline=deadline,
                     lp_time_limit=NO_LIMIT, **VARIANT)
    except Exception as error:
        return {"group": group, "dataset": dataset, "line": line, "seed": seed, "variant": "ids_batch2",
                "error": f"{type(error).__name__}: {error}"}
    last = result["rounds"][-1]
    additions = [step for step in result["rounds"] if "added" in step]
    return {"group": group, "dataset": dataset, "line": line, "seed": seed, "variant": "ids_batch2",
            "rounds": len(additions), "anchors": result["anchors"], "anchors_at_discovery": result["anchors_at_discovery"],
            "exact_dual": result["exact_dual"], "solution_found": result["solution_found"],
            "zero_wrong_mass": last.get("wrong_mass") is not None and last["wrong_mass"] <= 1e-9,
            "budget_exhausted": result.get("budget_exhausted", False), "flat_rounds": result["flat_rounds"],
            "simplex_iterations": result["simplex_iterations"], "pair_variables": result["constructed_pairs"],
            "seconds": result["seconds"], "support_rows": result["support_rows"],
            "sequence": [step.get("added_all", [step["added"]]) for step in additions]}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    partial = args.output.with_suffix(".jsonl")
    done = [json.loads(x) for x in partial.read_text(encoding="utf-8").splitlines()] if partial.exists() else []
    finished = {(r["group"], r["dataset"], r["line"], r["seed"]) for r in done}
    tasks = [(g, d, l, dom, ref, s) for g, d, l, dom, ref, seeds in boards() for s in seeds]
    tasks = [t for t in tasks if (t[0], t[1], t[2], t[5]) not in finished]
    tasks.sort(key=lambda t: {"C": 0, "B": 1, "A": 2}[t[0]])
    results = list(done)
    with ProcessPoolExecutor(max_workers=14) as pool:
        for future in as_completed([pool.submit(job, t) for t in tasks]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"{item['group']} {item['dataset']} #{item['line']} s{item['seed']}: "
                  f"{item.get('error') or (item['anchors'], item['exact_dual'], round(item['seconds']))}",
                  file=sys.stderr, flush=True)
    results.sort(key=lambda r: (r["group"], r["dataset"], r["line"], r["seed"]))
    args.output.write_text(json.dumps({"variant": VARIANT, "limit": LIMIT, "budget": BUDGET, "results": results},
                                      indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
