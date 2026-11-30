"""Portfolio follow-up on the remaining step 16 budget boards (step 26).

Pre-registered before the first run (step 26 of RESEARCH_LOG.md). Step 16 left 30 forum boards
unresolved within 1200 s; six of them (11, 33, 62, 88, 97, 101) were the C set of steps 19, 24 and
25. This run uses the other 24, seed 0, and three variants, each with its own 1200 s budget:
  ids         scout_mode="ids", one anchor per round   (step 24b)
  ids_batch2  scout_mode="ids", two anchors per round  (step 25)
  batch2      random scouting, two anchors per round   (step 19)
All with warm trials, anchor limit 48, no per-LP time limit, 14 single-threaded workers, no joint
diagnostic. A run's trajectory depends on the budget only through the stopping time, so a run that
ends after t seconds would end the same way under any budget of at least t seconds; this lets the
analysis read off shorter budgets from the same runs.

"Proved" = the run ends with an exact rational zero dual (primary); "decided" = proved or zero
wrong mass (secondary, as in step 25).
H1: ids alone proves at least 4 of the 24 boards within 1200 s.
H2 (diversity): the union of the three variants at 1200 s each proves at least 2 boards more than
    ids alone.
H3 (equal cost): the portfolio with 400 s per variant (1200 s in total) proves at least as many
    boards as ids alone with 1200 s. Prior from the C set: 0 versus 2, so H3 is expected to fail.
Wall times are measured under 14-way load and are noisy; simplex iterations are reported too.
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

from lp_blind_lookahead_experiment import run  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402

VARIANTS = {"ids": {"scout_mode": "ids"}, "ids_batch2": {"scout_mode": "ids", "batch": 2}, "batch2": {"batch": 2}}
C_BOARDS = (11, 33, 62, 88, 97, 101)
BUDGET = 1200
LIMIT = 48
WORKERS = 14
NO_LIMIT = 1e9


def boards():
    records = [json.loads(x) for x in artifact("lp_forum_sweep.jsonl").read_text().splitlines()]
    chosen = sorted(r["number"] for r in records if r["outcome"] == "unresolved_budget" and r["number"] not in C_BOARDS)
    if len(chosen) != 24:
        raise RuntimeError(f"Expected 24 boards, found {len(chosen)}")
    by_number = {r["number"]: r for r in records}
    for number in chosen:
        record = by_number[number]
        domains = [{int(d) - 1 for d in domain} for domain in record["domains_after_certified_zeros"]]
        yield number, domains, tuple(decode(record["solution"]))


def job(task):
    number, domains, reference, variant = task
    rows = Rows.from_domains(domains)
    deadline = perf_counter() + BUDGET
    try:
        result = run(rows, reference, "lookahead", 0, warm=True, limit=LIMIT, deadline=deadline,
                     lp_time_limit=NO_LIMIT, keep_certificate=True, **VARIANTS[variant])
    except Exception as error:  # recorded, never silently dropped
        return {"line": number, "variant": variant, "error": f"{type(error).__name__}: {error}"}
    last = result["rounds"][-1]
    additions = [step for step in result["rounds"] if "added" in step]
    return {"line": number, "variant": variant, "rounds": len(additions), "anchors": result["anchors"],
            "anchors_at_discovery": result["anchors_at_discovery"], "exact_dual": result["exact_dual"],
            "solution_found": result["solution_found"],
            "zero_wrong_mass": last.get("wrong_mass") is not None and last["wrong_mass"] <= 1e-9,
            "budget_exhausted": result.get("budget_exhausted", False), "flat_rounds": result["flat_rounds"],
            "simplex_iterations": result["simplex_iterations"], "pair_variables": result["constructed_pairs"],
            "seconds": result["seconds"], "support_rows": result["support_rows"],
            "sequence": [step.get("added_all", [step["added"]]) for step in additions],
            "zero_dual": result.get("zero_dual")}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    partial = args.output.with_suffix(".jsonl")
    key, complete = lambda r: (r["line"], r["variant"]), lambda r: "error" not in r
    done, finished = resume_load(partial, key, complete)  # unfinished jobs are run again
    tasks = [(n, d, ref, v) for n, d, ref in boards() for v in VARIANTS if (n, v) not in finished]
    results = list(done)
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(job, t) for t in tasks]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item, default=str) + "\n")
            print(f"#{item['line']} {item['variant']}: "
                  f"{item.get('error') or (item['anchors'], item['exact_dual'], round(item['seconds']))}",
                  file=sys.stderr, flush=True)
    results = resume_latest(results, key)
    results.sort(key=lambda r: (r["line"], r["variant"]))
    args.output.write_text(json.dumps({"variants": VARIANTS, "limit": LIMIT, "budget": BUDGET, "results": results},
                                      indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
