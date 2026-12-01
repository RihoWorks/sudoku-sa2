"""Step 41d: why does the LP of board #219-59 fail, and does another solver or ordering get past it?

Pre-registered before any result of this script was seen (step 41d of RESEARCH_LOG.md).

Background. Board forum1106_219_minus_59 (7 solutions by the reference count) is the only one of
the 17 multi-solution boards of step 39 without a count. In steps 39 and 41a (var_low order) the
64-anchor model was fractional after one sample LP; at 96 anchors a sample LP ended with a HiGHS
IPM error and the dual-simplex fallback then hit its 3600 s limit (41a: 7549 s in all). Which seed
failed, and whether IPM or crossover broke, was not recorded. Step 41a decided: do not rerun the
same thing with a longer limit; try another ordering (lowvar_mid) or another solver set-up.

Three parts, all on this one board:
  A. Reproduce (var_low, 96 anchors): the step 39 sample LPs (costs rint(1000 * Gaussian), seeds
     0-15, scipy highs-ipm with crossover, 3600 s) in seed order, each timed with its status; stop
     at the first failure (no simplex fallback here). If none fails, part B uses the slowest LP.
  B. Solver variants on that LP, each through highspy with a 1800 s limit, in parallel:
       ipm_crossover (as in A), ipm_no_crossover, ipm_crossover_no_presolve, dual_simplex,
       primal_simplex, pdlp.
     Per variant: model status, seconds, objective, iteration counts, whether the candidate part
     is integral (1e-6), and the largest primal residual |Mz - b| and the most negative z.
     Part A also records the matrix size and nonzeros.
  C. The full count pipeline with the lowvar_mid ordering (default for unique boards since step
     40b; never tried on multi-solution boards): sizes 64, 96, 128, 192, all; 16 sample LPs per
     size (stop at the first fractional vertex), hull checks with the 41a duplicate-vertex rule,
     solver = step 39 (IPM with crossover, dual-simplex fallback 3600 s), 5 h board budget. If the
     numerical hull is reached, the format 2 package is exported with the 42a exporter (lifted
     support, interior-point fallback) and checked by the standard-library verifier (42b).
     Part C runs alongside A and B (7 single-core processes in all).

Hypotheses:
  H1: the failure is reproducible: some seed of A ends in a solver error (or the time limit) again.
  H2: at least one variant of B solves that LP to optimality within 1800 s.
  H3: with lowvar_mid, the pipeline reaches the numerical hull with |S| = 7 and the verifier
      accepts the package (COUNT(7)) within the 5 h budget.
  Descriptive: which phase (IPM, crossover) fails; times of the variants; the sizes reached in C.
Smoke test before the registration (not this board; output kept out of the repository):
forum1106_284_minus_4, 96 anchors, 2 seeds, 120 s limits, C budget 3600 s.
  A: both sample LPs optimal and integral (32 s, 15 s); B on seed 0: pdlp 1.5 s, ipm_no_crossover
  10 s, ipm_crossover 24 s, dual simplex 49 s, ipm without presolve 49 s all optimal; primal simplex
  hit the 120 s limit. C (lowvar_mid): numerical hull at 64 anchors (var_low needed 96), COUNT(4)
  package exported (no interior support needed) and accepted by the verifier, 211 s in all.
  After the smoke test, "integral" is recorded only for optimal variants (the timed-out primal
  simplex had reported its non-optimal point as integral).
The exporter got two keyword arguments for part C (ordering, package stem); its defaults are the
step 42a behaviour.
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, wait, FIRST_COMPLETED  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

import export_count_certificates as export  # noqa: E402
import lp_multi_solution as ms  # noqa: E402
import lp_multi_solution_timed as timed  # noqa: E402

BOARD = "forum1106_219_minus_59"
ANCHORS = 96
SEEDS = 16
A_LIMIT = 3600
B_LIMIT = 1800
C_BUDGET = 5 * 3600
VARIANTS = ("ipm_crossover", "ipm_no_crossover", "ipm_crossover_no_presolve", "dual_simplex", "primal_simplex", "pdlp")
ROOT = Path(__file__).resolve().parents[1]
OUT = step_dir(41)
PARTIAL = OUT / "lp_219_diagnosis.jsonl"


def setting(board):
    givens_text = dict(ms.boards())[board]
    givens, domains = ms.preprocess(givens_text)
    rows = ms.Rows.from_domains(domains)
    return givens_text, givens, rows


def sample_cost(rows, pairs, seed):
    n = len(rows.candidates)
    return np.concatenate((np.rint(1000 * np.random.default_rng(seed).standard_normal(n)), np.zeros(len(pairs))))


def var_low_model(board, anchors):
    _, _, rows = setting(board)
    order = ms.make_order(ms.base_points(rows), "var_low")
    return rows, rows.assemble(ms.keys_for(rows, order[:anchors]))


def part_a(board, anchors, seeds, limit):
    t0 = perf_counter()
    rows, model = var_low_model(board, anchors)
    matrix, rhs, pairs = model
    out = {"part": "A", "board": board, "anchors": anchors, "rows": int(matrix.shape[0]),
           "columns": int(matrix.shape[1]), "nonzeros": int(matrix.nnz), "setup_seconds": perf_counter() - t0, "lps": []}
    n = len(rows.candidates)
    for seed in range(seeds):
        t = perf_counter()
        result = linprog(sample_cost(rows, pairs, seed), A_eq=matrix, b_eq=rhs, method="highs-ipm",
                         options={"time_limit": limit})
        x = result.x[:n] if result.x is not None else None
        out["lps"].append({"seed": seed, "status": int(result.status), "message": result.message,
                           "seconds": perf_counter() - t,
                           "integral": None if x is None else bool(np.allclose(x, np.round(x), atol=1e-6, rtol=0))})
        if result.status != 0:
            out["failed_seed"] = seed
            break
    if "failed_seed" not in out:
        out["slowest_seed"] = max(out["lps"], key=lambda r: r["seconds"])["seed"]
    return out


def highs_solve(matrix, rhs, cost, variant, limit):
    import highspy
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("time_limit", float(limit))
    h.setOptionValue("threads", 1)
    if variant.startswith("ipm"):
        h.setOptionValue("solver", "ipm")
        h.setOptionValue("run_crossover", "off" if variant == "ipm_no_crossover" else "on")
        if variant.endswith("no_presolve"):
            h.setOptionValue("presolve", "off")
    elif variant == "dual_simplex":
        h.setOptionValue("solver", "simplex")
        h.setOptionValue("simplex_strategy", 1)
    elif variant == "primal_simplex":
        h.setOptionValue("solver", "simplex")
        h.setOptionValue("simplex_strategy", 4)
    elif variant == "pdlp":
        h.setOptionValue("solver", "pdlp")
    else:
        raise ValueError(variant)
    m = matrix.shape[1]
    h.addVars(m, np.zeros(m), np.full(m, highspy.kHighsInf))
    h.changeColsCost(m, np.arange(m, dtype=np.int32), cost.astype(float))
    csr = matrix.tocsr()
    b = rhs.astype(float)
    h.addRows(csr.shape[0], b, b, csr.nnz, csr.indptr.astype(np.int32), csr.indices.astype(np.int32),
              csr.data.astype(float))
    t = perf_counter()
    h.run()
    seconds = perf_counter() - t
    info = h.getInfo()
    z = np.array(h.getSolution().col_value)
    record = {"status": h.modelStatusToString(h.getModelStatus()), "seconds": seconds,
              "objective": info.objective_function_value,
              "ipm_iterations": info.ipm_iteration_count, "crossover_iterations": info.crossover_iteration_count,
              "simplex_iterations": info.simplex_iteration_count,
              "pdlp_iterations": getattr(info, "pdlp_iteration_count", None)}
    if len(z) == m:
        record.update(residual=float(np.abs(matrix @ z - rhs).max()), most_negative=float(z.min()))
    return record, z


def part_b(board, anchors, seed, variant, limit):
    rows, model = var_low_model(board, anchors)
    matrix, rhs, pairs = model
    n = len(rows.candidates)
    record, z = highs_solve(matrix, rhs, sample_cost(rows, pairs, seed), variant, limit)
    if len(z) == matrix.shape[1] and record["status"] == "Optimal":
        record["integral"] = bool(np.allclose(z[:n], np.round(z[:n]), atol=1e-6, rtol=0))
    return {"part": "B", "board": board, "anchors": anchors, "seed": seed, "variant": variant, **record}


def part_c(board, budget, folder, stem):
    givens_text, givens, rows = setting(board)
    started = perf_counter()
    timed.BUDGET = budget  # the budget check inside timed.run_size
    out = {"part": "C", "board": board, "ordering": "lowvar_mid", "sizes": []}
    try:
        out["reference_count"] = len(ms.completions(givens, limit=1000))
        n = len(rows.candidates)
        out["candidates"] = n
        order = ms.make_order(ms.base_points(rows), "lowvar_mid")
        for k in (*[s for s in ms.SIZES if s < n], n):
            t = perf_counter()
            record, found = timed.run_size(rows, order, k, started)
            record["seconds"] = perf_counter() - t
            out["sizes"].append(record)
            if found is not None:
                _, S, _ = found
                solutions = ["".join(str(d + 1) for d in ms.solution_digits(rows, s)) for s in S]
                out.update(count=len(S), anchors=k, solutions=solutions)
                exported = export.job((board, givens_text, k, solutions), folder=folder, ordering="lowvar_mid",
                                      stem=stem)
                out["export"] = exported
                if "error" not in exported:
                    package = folder / f"{stem}_certificate.json"
                    t = perf_counter()
                    check = subprocess.run([sys.executable, "-I", "-S", str(ROOT / "verifier" / "verify_adaptive_certificate.py"),
                                            str(package)], capture_output=True, text=True)
                    out["verifier"] = {"exit": check.returncode, "output": (check.stdout + check.stderr).strip(),
                                       "seconds": perf_counter() - t}
                out["outcome"] = (f"COUNT({len(S)}) verified" if out.get("verifier", {}).get("exit") == 0
                                  else "hull reached, not verified")
                break
        else:
            out["outcome"] = "fractional"
    except timed.Budget:
        out["outcome"] = "time_limit"
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def safe(function, *args):
    t = perf_counter()
    try:
        return function(*args)
    except Exception as error:  # recorded, never silently dropped
        return {"function": function.__name__, "args": [str(a) for a in args],
                "error": f"{type(error).__name__}: {error}", "seconds": perf_counter() - t}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--board", default=BOARD)
    parser.add_argument("--anchors", type=int, default=ANCHORS)
    parser.add_argument("--seeds", type=int, default=SEEDS)
    parser.add_argument("--a-limit", type=float, default=A_LIMIT)
    parser.add_argument("--b-limit", type=float, default=B_LIMIT)
    parser.add_argument("--c-budget", type=float, default=C_BUDGET)
    parser.add_argument("--out", default=str(PARTIAL))
    parser.add_argument("--folder", default=str(export.FOLDER))
    parser.add_argument("--skip-c", action="store_true")
    args = parser.parse_args()
    partial = Path(args.out)
    partial.parent.mkdir(parents=True, exist_ok=True)
    stem = f"{args.board}_lowvar_mid_count"

    def write(item, stream):
        stream.write(json.dumps(item) + "\n")
        stream.flush()
        print(json.dumps({k: v for k, v in item.items() if k not in ("lps", "sizes", "export")}), flush=True)

    with ProcessPoolExecutor(max_workers=1 + len(VARIANTS)) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream:
        pending = {pool.submit(safe, part_a, args.board, args.anchors, args.seeds, args.a_limit): "A"}
        if not args.skip_c:
            pending[pool.submit(safe, part_c, args.board, args.c_budget, Path(args.folder), stem)] = "C"
        while pending:
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            for future in done:
                kind = pending.pop(future)
                item = future.result()
                write(item, stream)
                if kind == "A":
                    seed = item.get("failed_seed", item.get("slowest_seed"))
                    if seed is not None:
                        for variant in VARIANTS:
                            pending[pool.submit(safe, part_b, args.board, args.anchors, seed, variant,
                                                args.b_limit)] = "B"


if __name__ == "__main__":
    sys.exit(main())
