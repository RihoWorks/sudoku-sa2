"""Add several lookahead anchors per round: rounds, cost, proofs, and redundancy versus synergy.

Pre-registered before the first full run (step 19 of RESEARCH_LOG.md); one smoke run on
Tdoku 1106 #1 seed 0 was made beforehand to check the code.

Variants (all with warm trials, joint-gain diagnostic, anchor limit 48):
  baseline  one best anchor per round (step 14 rule)
  batch2    the two best anchors
  batch4    the four best anchors
  adaptive  up to four of the best anchors whose gain is at least half of the best gain;
            one anchor when every gain is zero

Sets: A = six main boards x seeds 0-4; B = three hard boards, seed 0; C (exploratory) = the six
lowest-numbered step 16 budget boards (11, 33, 62, 88, 97, 101), seed 0, 1200 s budget.
Jobs run in 14 single-threaded worker processes, so simplex iterations are the primary cost
measure and wall times are secondary.

H1: over A+B, batch2 needs at most 60% and batch4 at most 40% of the baseline rounds.
H2: over B, batch4 needs fewer simplex iterations than baseline.
H3: batch2 and batch4 reach an exact proof in all 33 runs of A+B.
H4: over A+B, adaptive needs fewer rounds than baseline and fewer anchors than batch4.
Joint gains of multi-anchor rounds are reported descriptively: redundant when the joint gain is
at most the best single gain, synergistic when it exceeds the sum of the single gains.

Amendment 1, before any A or B result was seen: the first run aborted when one warm trial LP hit
the 15 s per-LP time limit under 14-way load; only four exploratory C results had been printed.
The per-LP time limit is raised to 120 s for every variant, a job that still fails is recorded as
an error instead of stopping the run, and results are appended to a JSONL file as they finish so
a restart resumes. Hypotheses, variants, sets and budgets are unchanged.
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

import lp_blind_lookahead_experiment as _lookahead  # noqa: E402
from lp_blind_lookahead_experiment import exploratory_boards, main_boards, run  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402

VARIANTS = {"baseline": {}, "batch2": {"batch": 2}, "batch4": {"batch": 4}, "adaptive": {"adaptive_ratio": 0.5}}
BUDGET_BOARDS = (11, 33, 62, 88, 97, 101)
BUDGET = 1200
LIMIT = 48
WORKERS = 14
LP_TIME_LIMIT = 120
_lookahead.TIME_LIMIT = LP_TIME_LIMIT  # read at call time by run() and the warm trials


def boards():
    for dataset, line, domains, reference in main_boards():
        yield "A", dataset, line, domains, tuple(reference), range(5)
    for dataset, line, domains, reference in exploratory_boards():
        yield "B", dataset, line, domains, tuple(reference), (0,)
    records = {r["number"]: r for r in map(json.loads, artifact("lp_forum_sweep.jsonl").read_text().splitlines())}
    for number in BUDGET_BOARDS:
        record = records[number]
        if record["outcome"] != "unresolved_budget":
            raise RuntimeError("Budget board changed")
        domains = [{int(d) - 1 for d in domain} for domain in record["domains_after_certified_zeros"]]
        yield "C", "forum1106", number, domains, tuple(decode(record["solution"])), (0,)


def job(task):
    group, dataset, line, domains, reference, seed, variant = task
    rows = Rows.from_domains(domains)
    deadline = perf_counter() + BUDGET if group == "C" else None
    started = perf_counter()
    try:
        result = run(rows, reference, "lookahead", seed, warm=True, measure_joint=True, limit=LIMIT,
                     deadline=deadline, **VARIANTS[variant])
    except Exception as error:  # recorded, never silently dropped
        return {"group": group, "dataset": dataset, "line": line, "seed": seed, "variant": variant,
                "error": f"{type(error).__name__}: {error}", "seconds": perf_counter() - started}
    additions = [step for step in result["rounds"] if "added" in step]
    joint = [{"individual": step["individual_gains"], "joint": step["joint_gain"]}
             for step in additions if "joint_gain" in step]
    return {"group": group, "dataset": dataset, "line": line, "seed": seed, "variant": variant,
            "rounds": len(additions), "anchors": result["anchors"], "exact_dual": result["exact_dual"],
            "solution_found": result["solution_found"], "budget_exhausted": result.get("budget_exhausted", False),
            "simplex_iterations": result["simplex_iterations"], "lp_solves": result["lp_solves"],
            "pair_variables": result["constructed_pairs"], "final_rows": result.get("final_rows"),
            "seconds": result["seconds"], "diagnostic_seconds": result.get("diagnostic_seconds", 0.0),
            "support_rows": result["support_rows"], "joint_rounds": joint,
            "sequence": [step.get("added_all", [step["added"]]) for step in additions]}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    partial = args.output.with_suffix(".jsonl")
    done = []
    if partial.exists():
        done = [json.loads(line) for line in partial.read_text(encoding="utf-8").splitlines() if line]
    finished = {(r["group"], r["dataset"], r["line"], r["seed"], r["variant"]) for r in done}
    tasks = [(group, dataset, line, domains, reference, seed, variant)
             for group, dataset, line, domains, reference, seeds in boards()
             for seed in seeds for variant in VARIANTS]
    # Longest jobs first so the pool does not end on a straggler.
    tasks = [t for t in tasks if (t[0], t[1], t[2], t[5], t[6]) not in finished]
    tasks.sort(key=lambda t: {"C": 0, "B": 1, "A": 2}[t[0]])
    results = list(done)
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(job, task) for task in tasks]
        for future in as_completed(futures):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            if "error" in item:
                print(f"{item['group']} {item['dataset']} #{item['line']} seed {item['seed']} {item['variant']}: "
                      f"ERROR {item['error']}", file=sys.stderr, flush=True)
                continue
            print(f"{item['group']} {item['dataset']} #{item['line']} seed {item['seed']} {item['variant']}: "
                  f"rounds={item['rounds']} anchors={item['anchors']} exact={item['exact_dual']} "
                  f"it={item['simplex_iterations']} {item['seconds']:.0f}s", file=sys.stderr, flush=True)
    results.sort(key=lambda r: (r["group"], r["dataset"], r["line"], r["seed"], list(VARIANTS).index(r["variant"])))
    args.output.write_text(json.dumps({"variants": VARIANTS, "limit": LIMIT, "budget": BUDGET,
                                       "lp_time_limit": LP_TIME_LIMIT,
                                       "results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
