"""Do the first anchors decide whether the lookahead search finds a proof? (step 27b)

Pre-registered before the first run (step 27 of RESEARCH_LOG.md). Board: forum #219, which ids
proved in 94 s with 13 anchors in step 26, while the other two variants failed within 1200 s.
Variant ids (one anchor per round, integrality-directed scouting), warm trials, anchor limit 48,
no per-LP time limit, 1200 s budget per run, 14 single-threaded workers.

In ids mode the seed enters only the first scouting LP (random direction); afterwards the
trajectory is deterministic. Arms:
  seeds   seeds 0-9 (seed 0 repeats step 26)
  first1  seed 0, the first anchor forced to a uniformly random candidate (draws 0-9)
  first3  seed 0, the first three anchors forced to random distinct candidates (draws 0-9)
The ten first1 anchors are distinct, drawn with Random(1000).sample from the open candidates; first3
draw i keeps the first1 anchor of draw i and adds two more drawn with Random(2000 + i), so the two
arms are nested.

H1: at least 3 of the 9 new seeds (1-9) fail to prove #219 within 1200 s.
H2: at least 3 of the 10 first1 runs fail to prove #219 within 1200 s.
H3: first3 has more failures than first1.
Restarts are evaluated descriptively from the same runs: for a cutoff T, the expected time of
restarting with a fresh seed after T seconds, estimated from the seeds arm's time distribution.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
from random import Random  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

from lp_blind_lookahead_experiment import run  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402

BOARD = 219
BUDGET = 1200
LIMIT = 48
WORKERS = 14
NO_LIMIT = 1e9


def board(number=BOARD):
    record = {r["number"]: r for r in map(json.loads, artifact("lp_forum_sweep.jsonl").read_text().splitlines())}[number]
    domains = [{int(d) - 1 for d in domain} for domain in record["domains_after_certified_zeros"]]
    return Rows.from_domains(domains), tuple(decode(record["solution"]))


def tasks():
    rows, _ = board()
    size = len(rows.candidates)
    out = [("seeds", i, i, ()) for i in range(10)]
    firsts = Random(1000).sample(range(size), 10)
    out += [("first1", i, 0, (a,)) for i, a in enumerate(firsts)]
    out += [("first3", i, 0, (a, *Random(2000 + i).sample([b for b in range(size) if b != a], 2)))
            for i, a in enumerate(firsts)]
    return out


def job(task):
    arm, draw, seed, prefix = task
    rows, reference = board()
    labels = [candidate_label(*rows.candidates[a]) for a in prefix]
    base = {"arm": arm, "draw": draw, "seed": seed, "prefix": labels}
    try:
        result = run(rows, reference, "lookahead", seed, warm=True, limit=LIMIT, deadline=perf_counter() + BUDGET,
                     lp_time_limit=NO_LIMIT, scout_mode="ids", prefix=list(prefix))
    except Exception as error:  # recorded, never silently dropped
        return {**base, "error": f"{type(error).__name__}: {error}"}
    last = result["rounds"][-1]
    additions = [step for step in result["rounds"] if "added" in step]
    return {**base, "anchors": result["anchors"], "anchors_at_discovery": result["anchors_at_discovery"],
            "exact_dual": result["exact_dual"], "solution_found": result["solution_found"],
            "zero_wrong_mass": last.get("wrong_mass") is not None and last["wrong_mass"] <= 1e-9,
            "budget_exhausted": result.get("budget_exhausted", False), "flat_rounds": result["flat_rounds"],
            "simplex_iterations": result["simplex_iterations"], "pair_variables": result["constructed_pairs"],
            "seconds": result["seconds"], "sequence": [step["added"] for step in additions]}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    partial = args.output.with_suffix(".jsonl")
    done = [json.loads(x) for x in partial.read_text(encoding="utf-8").splitlines()] if partial.exists() else []
    finished = {(r["arm"], r["draw"]) for r in done}
    results = list(done)
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(job, t) for t in tasks() if (t[0], t[1]) not in finished]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            summary = item.get("error") or (item["anchors"], item["exact_dual"], round(item["seconds"]))
            print(f"{item['arm']} {item['draw']}: {summary}", file=sys.stderr, flush=True)
    results.sort(key=lambda r: (r["arm"], r["draw"]))
    args.output.write_text(json.dumps({"board": BOARD, "budget": BUDGET, "limit": LIMIT, "results": results},
                                      indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
