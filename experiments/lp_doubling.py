"""Geometric model growth with cheap anchor orderings: no trial LPs (step 31a).

Pre-registered before the first run (step 31 of RESEARCH_LOG.md). The user's reframing after
step 30: the goal is total computing time, not a small anchor set. Instead of choosing anchors one
by one with thousands of trial LPs, order all candidates once by a cheap score and grow the model
geometrically: the first 32, 64, 128 anchors, then all of them. At each size one scouting LP
(random objective, seed 0); if its point is integral, the self-found solution is tested by the
uniqueness LP; a zero wrong mass ends the run, and the dual is made exact (rationalisation, else the
strict-slack method of step 29) and checked with verify_and_select. The known solution is used only
to assert that a self-found solution is correct.

Orderings (all computed blindly on the base model, i.e. without anchors):
  random     Random(0) permutation
  priority   step 9 priority at the seed-0 scouting point (the order behind lookahead_top16)
  variance   C_ii from 128 random-objective LP points (seeds 0-127), largest first
  spectral   s_i = sum_{j<=5} l_j v_ij^2 from the same 128 points, largest first
The 128 LPs of variance and spectral are counted in their total time.

Boards: three with short known proofs (#219, #274, #343: proved by lookahead in 94-223 s in step 26)
and two with long proofs (#196, #218: no lookahead proof; full lift solved in 104 and 115 s in
step 27). Every LP: HiGHS IPM with crossover, 3600 s limit; 10 single-threaded workers.
Primary measure: total wall time to an exact proof, including ordering and certificate.
H1: on at least two of the three short-proof boards the variance ordering reaches an exact proof
    at <= 128 anchors in less total time than both random and priority.
H2: on at least one long-proof board some ordering reaches an exact proof at <= 128 anchors.
Reference times (other steps, other load): lookahead (step 26) and full lift (steps 27, 29).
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

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

from sudoku_lp.analyze_adaptive_structure import verify_and_select  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_benchmark_external import exact_zero_dual  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible, integral_completion, per_row_violation  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402
from sudoku_lp.export_adaptive_certificate import export  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from lp_full_sa2_check import PACKAGE_DIR, records  # noqa: E402
from verifier.verify_adaptive_certificate import verify  # noqa: E402
from sudoku_lp.lp_strict_dual import exact_certificate, solution_support, strict_slack_dual_robust  # noqa: E402

BOARDS = (219, 274, 343, 196, 218)
ORDERINGS = ("random", "priority", "variance", "spectral")
SIZES = (32, 64, 128)
POINTS = 128
TIME_LIMIT = 3600
ZERO = 1e-6  # was 1e-9 in step 31a: IPM with crossover leaves 1e-9..1e-8 noise on true zeros (steps 27, 29)
WORKERS = 10


def lp(cost, model):
    result = linprog(cost, A_eq=model[0], b_eq=model[1], method="highs-ipm", options={"time_limit": TIME_LIMIT})
    if result.status != 0:
        raise RuntimeError(f"LP status {result.status}: {result.message}")
    return result


def scout_cost(size, pairs):
    rng = Random(0)
    return np.array([rng.randint(-100, 100) for _ in range(size)] + [0] * pairs)


def ordering(rows, kind):
    size = len(rows.candidates)
    if kind == "random":
        order = list(range(size))
        Random(0).shuffle(order)
        return order
    base = rows.assemble(keys_for(rows, []))
    if kind == "priority":
        point = lp(scout_cost(size, len(base[2])), base).x[:size]
        prior = {a: (per_row_violation(rows, a, point), float(min(np.clip(point[a], 0, 1), 1 - np.clip(point[a], 0, 1))), -a)
                 for a in range(size)}
        return sorted(range(size), key=prior.get, reverse=True)
    points = np.array([lp(np.concatenate((np.random.default_rng(s).standard_normal(size), np.zeros(len(base[2])))),
                          base).x[:size] for s in range(POINTS)])
    centred = points - points.mean(axis=0)
    if kind == "variance":
        score = centred.var(axis=0)
    else:
        _, s, vt = np.linalg.svd(centred, full_matrices=False)
        values = s ** 2 / len(points)
        score = (values[:5, None] * vt[:5] ** 2).sum(axis=0)
    return sorted(range(size), key=lambda a: (-score[a], a))


def job(task):
    board, kind = task
    started = perf_counter()
    out = {"line": board, "ordering": kind, "stages": []}
    try:
        record = records()[board]
        rows = Rows.from_domains([{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]])
        reference = decode(record["solution"])
        size = len(rows.candidates)
        order = ordering(rows, kind)
        out["ordering_seconds"] = perf_counter() - started
        for k in (*[s for s in SIZES if s < size], size):
            t = perf_counter()
            keys = keys_for(rows, order[:k])
            model = rows.assemble(keys)
            point = lp(scout_cost(size, len(model[2])), model).x[:size]
            stage = {"anchors": k, "rows": model[0].shape[0]}
            solution = integral_completion(rows, point)
            stage["integral"] = solution is not None
            if solution is not None:
                if tuple(solution) != tuple(reference):
                    raise RuntimeError("Self-found solution disagrees with the reference")
                cost = exact_feasible(rows, model, solution)
                result = lp(cost, model)
                stage["wrong_mass"] = float(-result.fun)
                if -result.fun <= ZERO:
                    stage["lp_seconds"] = perf_counter() - t
                    t = perf_counter()
                    certificate, method = exact_zero_dual(result.eqlin.marginals, model[0], model[1], cost), "rationalized"
                    if certificate is None:
                        support = solution_support(cost, model[2], size)
                        y, info = strict_slack_dual_robust(model[0], cost, support, time_limit=TIME_LIMIT)
                        stage["strict_slack"] = info
                        if y is not None and info["delta"] > 1e-9:
                            certificate, _ = exact_certificate(model[0], cost, support, y)
                            method = "strict_slack"
                    if certificate is not None:
                        verify_and_select(rows, keys, certificate, solution)
                        # Keep the proof itself, not only its status (Codex review, 2026-11-29): the dual,
                        # the anchors in model order, and a package for the standard-library verifier.
                        labels = [candidate_label(*rows.candidates[a]) for a in order[:k]]
                        stem = f"forum1106_{board}_doubling_{kind}_{k}"
                        source = {"givens": record["givens"],
                                  "lift": {"domains_after_certified_zeros": record["domains_after_certified_zeros"]}}
                        export(source, labels, record["solution"], certificate, folder=PACKAGE_DIR,
                               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
                               base_name=f"{stem}_base_matrix.mtx")
                        verify(PACKAGE_DIR / f"{stem}_certificate.json")
                        stage.update(anchor_labels=labels, zero_dual=certificate, package=f"{stem}_certificate.json")
                    stage.update(certificate_seconds=perf_counter() - t, exact=certificate is not None, method=method)
                    out["stages"].append(stage)
                    if certificate is not None:
                        out.update(proved_at=k, exact=True)
                        break
                    continue
            stage["lp_seconds"] = perf_counter() - t
            out["stages"].append(stage)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    partial = args.output.with_suffix(".jsonl")
    key, complete = lambda r: (r["line"], r["ordering"]), lambda r: "error" not in r
    done, finished = resume_load(partial, key, complete)  # unfinished jobs are run again
    tasks = [(b, k) for b in BOARDS for k in ORDERINGS if (b, k) not in finished]
    results = list(done)
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(job, t) for t in tasks]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"#{item['line']} {item['ordering']}: "
                  f"{item.get('error') or (item.get('proved_at'), round(item['seconds']))}", file=sys.stderr, flush=True)
    results = resume_latest(results, key)
    results.sort(key=lambda r: (r["line"], r["ordering"]))
    args.output.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
