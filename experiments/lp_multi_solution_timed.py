"""Step 41a: the three unfinished multi-solution boards of step 39, with timings and a full budget.

Pre-registered before any result of this script was seen (step 41a of RESEARCH_LOG.md). Written
for an unattended overnight run: the SHA-256 of this file and the start time are recorded in
docs/preregistration_hashes.txt before the run; the git commit follows in the morning.

Step 39 left three boards unfinished: #219-59 (a simplex fallback hit the 3600 s LP limit at 64
anchors), #257-68 (board limit 5400 s at 192 anchors, 4 of 7 solutions found) and #339-62
(stopped after 4.2 h at 192 anchors). The step 39 timing analysis also showed that the time per
board grows with the model size, but no per-LP times were stored.

Method: step 39 (lp_multi_solution.py: preprocessing, var_low order, sizes 64, 96, 128, 192, all;
hull checks; exact face certificates) with these changes, all decided before the run:
  1. Timing: every LP records its phase (sample, check, certificate dual) and seconds; per size
     the totals, counts and the slowest LP are stored.
  2. Early stop: the 16 sample LPs stop at the first fractional vertex (the size fails anyway).
  3. Duplicate vertex fix: a check "violation" whose rounded vertex is already in S is numerical
     noise; it is recorded and the check counts as passed (step 39 could append a duplicate).
  4. One board budget of 5 h for everything, the certificates included (checked between LPs).
  5. Hardest board first in the queue: #339-62, #257-68, #219-59; 3 workers.
The ordering stays var_low (as in step 39) so that the timings compare; lowvar_mid became the
default in step 40b and is not mixed in here.

Hypotheses / questions:
  H1: at least 2 of the 3 boards reach numerical P = conv(S) with |S| = reference count in 5 h.
  H2 (never expected, checked): no proved count differs from the reference count.
  Descriptive: the share of board time in sample, check and certificate LPs at each size; the
  slowest single LP; whether the 192-anchor time is dominated by IPM solves or by the strict-slack
  duals (open question of the step 39 addendum).
Smoke test before the run, not on these boards: forum1106_284_minus_4 gave COUNT(4) proved in
442 s (step 39: 728 s). 64 anchors: fractional at the first sample LP (4 s). 96 anchors: 16 sample
LPs 244 s (slowest 17 s), 5 check LPs 72 s, no duplicate vertex; certificates 120 s (5 strict-slack
duals of 22-24 s each). Its output files were moved out of the repository.
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402

import lp_multi_solution as ms  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

BOARDS = ("forum1106_339_minus_62", "forum1106_257_minus_68", "forum1106_219_minus_59")
BUDGET = 5 * 3600
WORKERS = 3
OUTPUT = step_dir(41) / "lp_multi_solution_timed.json"


class Budget(Exception):
    pass


def timed_solve(cost, model, record, phase):
    t = perf_counter()
    result = ms.solve(cost, model, record)
    dt = perf_counter() - t
    times = record.setdefault("times", {})
    entry = times.setdefault(phase, {"count": 0, "seconds": 0.0, "max": 0.0})
    entry["count"] += 1
    entry["seconds"] += dt
    entry["max"] = max(entry["max"], dt)
    return result


def run_size(rows, order, k, started, budget=None):
    budget = BUDGET if budget is None else budget  # board budget in seconds (a parameter since the audit)
    n = len(rows.candidates)
    t0 = perf_counter()
    model = rows.assemble(ms.keys_for(rows, order[:k]))
    matrix, rhs, pairs = model
    record = {"anchors": k, "rows": int(matrix.shape[0]), "columns": int(matrix.shape[1]), "lp_calls": 0,
              "assemble_seconds": perf_counter() - t0}
    solutions = {}
    for seed in range(ms.SAMPLES):
        if perf_counter() - started > budget:
            raise Budget
        gauss = np.rint(1000 * np.random.default_rng(seed).standard_normal(n))
        cost = np.concatenate((gauss, np.zeros(len(pairs))))
        x = timed_solve(cost, model, record, "sample").x[:n]
        record["lp_calls"] += 1
        r = ms.rounded_point(rows, x)  # group check added after the external audit
        if r is not None:
            solutions[tuple(r)] = True
        else:
            record.update(outcome="fractional_vertex_in_sample", sample_seed=seed, sampled_solutions=len(solutions))
            return record, None
    record["sampled_solutions"] = len(solutions)
    S = [np.array(s) for s in solutions]
    record["duplicate_vertices"] = 0
    for _ in range(50):
        checks, shape = ms.hull_checks(rows, S)
        violated = None
        for cost_c, beta, kind in checks:
            if perf_counter() - started > budget:
                raise Budget
            cost = np.concatenate((np.array(cost_c, dtype=float), np.zeros(len(pairs))))
            result = timed_solve(cost, model, record, "check")
            record["lp_calls"] += 1
            if result.fun < beta - ms.TOL * max(1, np.abs(cost_c).max()):
                x = result.x[:n]
                r = ms.rounded_point(rows, x)
                if r is not None and any(np.array_equal(r, s) for s in S):
                    record["duplicate_vertices"] += 1  # noise: the vertex is already in S
                    continue
                violated = (kind, x)
                break
        if violated is None:
            record.update(outcome="hull_numerical", solutions=len(S), **shape)
            return record, (model, S, checks)
        x = violated[1]
        r = ms.rounded_point(rows, x)
        if r is not None:
            S.append(r)
        else:
            record.update(outcome="fractional_vertex_in_check", check=violated[0], solutions=len(S))
            return record, None
    record["outcome"] = "iteration_limit"
    return record, None


def certify(rows, model, S, checks, started, budget=None):
    budget = BUDGET if budget is None else budget
    matrix, rhs, pairs = model
    n = len(rows.candidates)
    group_row = next(i for i in range(matrix.shape[0]) if rhs[i] == 1)
    g_cols = matrix[group_row].indices
    results = []
    for cost_c, beta, kind in checks:
        if perf_counter() - started > budget:
            results.append({"kind": kind, "ok": False, "reason": "board budget"})
            continue
        t = perf_counter()
        cost = np.concatenate((np.array(cost_c, dtype=np.int64), np.zeros(len(pairs), dtype=np.int64)))
        shifted = cost.copy()
        shifted[g_cols] -= beta
        face = [s for s in S if int(np.dot(np.array(cost_c), s)) == beta]
        if not face:
            results.append({"kind": kind, "ok": False, "reason": "no solution on the optimal face"})
            continue
        support = np.zeros(matrix.shape[1], dtype=bool)
        for s in face:
            support |= ms.lifted_support(s, pairs, n)
        try:
            y, info = ms.strict_slack_dual_robust(matrix, shifted.astype(float), support.astype(int), time_limit=3600)
            dual_seconds = perf_counter() - t
            if y is None or info["status"] != "Optimal" or info["delta"] <= 1e-9:
                results.append({"kind": kind, "ok": False, "reason": "no strict-slack dual", "info": info,
                                 "dual_seconds": dual_seconds})
                continue
            ok, diag = ms.face_certificate(matrix, rhs, shifted, support, y)
            results.append({"kind": kind, "ok": ok, "face_solutions": len(face), "info": info, **diag,
                            "dual_seconds": dual_seconds, "seconds": perf_counter() - t})
        except Exception as error:  # recorded
            results.append({"kind": kind, "ok": False, "reason": f"{type(error).__name__}: {error}",
                            "seconds": perf_counter() - t})
    return results


def job(name):
    givens_text = dict(ms.boards())[name]
    started = perf_counter()
    out = {"board": name, "givens": givens_text, "sizes": []}
    try:
        givens, domains = ms.preprocess(givens_text)
        out["reference_count"] = len(ms.completions(givens, limit=1000))
        rows = ms.Rows.from_domains(domains)
        n = len(rows.candidates)
        out["candidates"] = n
        t = perf_counter()
        order = ms.make_order(ms.base_points(rows), "var_low")
        out["order_seconds"] = perf_counter() - t
        for k in (*[s for s in ms.SIZES if s < n], n):
            t = perf_counter()
            record, found = run_size(rows, order, k, started)
            record["seconds"] = perf_counter() - t
            out["sizes"].append(record)
            if found is not None:
                model, S, checks = found
                out["count"] = len(S)
                out["solutions"] = ["".join(str(d + 1) for d in ms.solution_digits(rows, s)) for s in S]
                t = perf_counter()
                certs = certify(rows, model, S, checks, started)
                out["certify_seconds"] = perf_counter() - t
                out["certificates"] = certs
                out["exact"] = all(c["ok"] for c in certs)
                out["outcome"] = f"COUNT({len(S)}) proved" if out["exact"] else (
                    "time_limit_in_certify" if any(c.get("reason") == "board budget" for c in certs) else "numerical only")
                break
        else:
            out["outcome"] = "fractional"
    except Budget:
        out["outcome"] = "time_limit"
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--boards", nargs="*", default=list(BOARDS))
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    output = OUTPUT if args.output is None else step_dir(41) / args.output
    partial = output.with_suffix(".jsonl")
    progress = output.with_name(output.stem + "_progress.log")
    key = lambda r: r["board"]  # noqa: E731
    _, done = resume_load(partial, key, lambda r: "error" not in r)
    todo = [b for b in args.boards if b not in done]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        for count, future in enumerate(as_completed([pool.submit(job, b) for b in todo]), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            log.write(f"{count}/{len(todo)} {item['board']} {item.get('outcome', item.get('error'))} "
                      f"count={item.get('count')} ref={item.get('reference_count')} {item['seconds']:.0f}s\n")
            log.flush()
    results = resume_latest(resume_load(partial, key, lambda r: True)[0], key)
    hull = [r for r in results if r.get("count") is not None and r["count"] == r.get("reference_count")]
    wrong = [r["board"] for r in results if r.get("exact") and r["count"] != r.get("reference_count")]
    report = {"boards": len(results), "hull_with_reference_count": len(hull),
              "exact": sum(bool(r.get("exact")) for r in results), "proved_count_differs": wrong,
              "verdict": {"H1": len(hull) >= 2, "H2": not wrong}, "results": results}
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
