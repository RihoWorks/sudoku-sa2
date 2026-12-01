"""Step 42a: export the multi-solution COUNT proofs for the standard-library verifier.

Pre-registered before any experiment board was exported (step 42a of RESEARCH_LOG.md).

Steps 39 and 41 proved, with exact rational checks inside the solver process, that 16 boards have
exactly k solutions (k = 2..8). Those certificates were never written to disk, so nobody can check
them without our solver code. This script writes one self-contained package per board, and the
extended verifier (verifier/verify_adaptive_certificate.py, format_version 2) checks it from the
givens onward with the Python standard library only.

What the package proves, and how the verifier argues (all arithmetic exact):
  1. Preprocessing (as in format 1): the strong-propagation dual proves zeros in the base LP.
     The conditional passes give bounds below one, hence zeros in every integer Sudoku solution.
  2. The SA-2 rows are rebuilt from the givens and must equal the exported matrix M; every Sudoku
     solution of the givens lifts to a 0/1 point z with M z = b, z >= 0. So the projection P of
     {z >= 0 : M z = b} onto the candidates contains every solution.
  3. The k listed solutions are distinct Sudoku completions of the givens.
  4. Each check i is an inequality c_i . x >= beta_i on the candidates with a dual y_i:
     M^T y_i <= (c_i, 0) column by column and b . y_i >= beta_i. Then c_i . x >= beta_i on P.
  5. The verifier itself (not the package) derives P subset conv(S):
     (a) a support check (-1 outside U = union of the solution supports, beta 0) gives x = 0
         outside U;
     (b) with d = dim aff(S), the group rows of M and the checks that hold in both directions
         (equalities), restricted to U, must have rank |U| - d; this system then cuts out exactly
         aff(S);
     (c) the verifier enumerates the facets of conv(S) itself (step 42b, exact arithmetic) and
         needs, for every facet, a check that is tight exactly on the solutions of that facet.
     Hence P subset conv(S), and a 0/1 point of conv(S) of 0/1 vectors is one of them. So the
     Sudoku has exactly k solutions. (Updated after step 42b: the step 42a verifier only accepted
     simplices, rank |U| - (k - 1); see docs/ADAPTIVE_CERTIFICATE.md.)
The verifier never trusts the "kind" labels, the solution order or the check order.

Method of the export (decided before the run):
  - Sources: the 13 COUNT(k) boards of step 39 (lp_multi_solution.json), #339-62 and #257-68 of
    step 41a and #284-45 of step 41b, with their stored solutions and anchor counts. The model is
    rebuilt (preprocess, var_low order, first k anchors), the checks are hull_checks(rows, S).
  - Duals: strict-slack dual on T = union of the rank-one lifts of the face solutions, then the
    exact rational repair of step 39 (face_certificate procedure), shifted by beta on one group
    row so that b . y = beta. If that fails, the step 41b fallback: support from an interior point
    (HiGHS IPM, no crossover, z > 1e-7) united with T. Each dual is checked here exactly before
    it is written.
  - Packages: certificates/forum_sample/count/<board>_count_certificate.json + .mtx files.
  - 5 workers, one board per job, incremental JSONL with per-job try/except; no board time limit
    (LP limits 3600 s as before).

Hypotheses:
  H1: every one of the 16 boards gets a package, and the standard-library verifier accepts each
      with the reference count of steps 39/41.
  H2: the negative controls (verifier/check_verifier_tamper.py, count tampers) reject every
      altered copy of every package, and the unaltered copies pass; the format 1 packages in
      certificates/ still pass unchanged.
  Descriptive: package sizes, how many checks needed the interior support, export and verify times.
Smoke tests before the registration, none on an experiment board (packages kept out of the repo):
  - unique Nasty Sudoku at 96 anchors: COUNT(1) package, 1 support check, verified in 0.7 s
    (the first verifier draft demanded a facet for k = 1; fixed: aff(S) is the point itself);
  - Norvig hardest #4 minus cell 4 (3 solutions) and #5 minus cell 33 (3 solutions): U = all
    candidates, 3 facets each, verified;
  - Tdoku forum1106 line 4 minus cell 79 (4 solutions, 253 candidates, not among the 30 budget
    boards): hull at 96 anchors, support + 4 facets, all on the lifted support, 162 s export,
    1.9 s verification; every applicable tamper rejected, the 4 format 1 packages still pass.
  None of the smoke boards has residual affine equations, so the equality branch (b) with extra
  rows and the drop_affine_side tamper are first exercised by #284-45, #318-54 and #339-62.
"""

from sudoku_lp.paths import CERTIFICATES, artifact, step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from fractions import Fraction  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
from math import lcm  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

import lp_multi_solution as ms  # noqa: E402
from lp_lifted_support import SUPPORT_TOL, interior_point  # noqa: E402
from sudoku_lp.export_adaptive_certificate import write_matrix  # noqa: E402
from sudoku_lp.lp_experiment import propagate  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS, build_matrix, completions  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import candidate_list, project_by_conditioning  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode, stronger_domains  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_strict_dual import (choose_rows, exact_solve, strict_slack_dual_robust,  # noqa: E402
                                     zero_dual_certificate)
from lp_user_puzzle import PUZZLES  # noqa: E402

FOLDER = CERTIFICATES / "forum_sample" / "count"
OUTPUT = step_dir(42) / "count_certificates.json"
WORKERS = 5


def sources():
    """(board, givens, anchors, solutions) of every proved board, from the stored results."""
    out = []
    step39 = json.loads(artifact("lp_multi_solution.json").read_text(encoding="utf-8"))["results"]
    for r in step39:
        if r.get("exact") or r["board"] == "forum1106_284_minus_45":
            out.append((r["board"], r["givens"], r["sizes"][-1]["anchors"], r["solutions"]))
    step41 = json.loads((step_dir(41) / "lp_multi_solution_timed.json").read_text(encoding="utf-8"))["results"]
    for r in step41:
        if r.get("exact"):
            out.append((r["board"], r["givens"], r["sizes"][-1]["anchors"], r["solutions"]))
    return out


def preprocessing_certificates(givens_text):
    givens = decode(givens_text)
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    initial = [{clues[cell]} if cell in clues else set(DIGITS) for cell in range(81)]
    strong = stronger_domains(propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS), use_matching=True)
    variables = candidate_list(initial)
    ordinary, _ = build_matrix(variables)
    ordinary_rhs = np.ones(ordinary.shape[0], dtype=int)
    objective = np.array([-int(digit not in strong[cell]) for cell, digit in variables])
    result = linprog(objective, A_eq=ordinary, b_eq=ordinary_rhs, method="highs")
    if not result.success or abs(result.fun) > 1e-8:
        raise RuntimeError("Strong propagation does not have a zero LP bound")
    strong_dual, _ = zero_dual_certificate(result.eqlin.marginals, ordinary, ordinary_rhs, objective)
    if strong_dual is None:
        raise RuntimeError("Could not reconstruct the exact strong propagation certificate")
    conditioning = []
    domains, _ = project_by_conditioning(strong, certificate_sink=conditioning.append)
    return ordinary, strong, strong_dual, conditioning, domains


def exact_dual(matrix, rhs, cost, support, y, denominator=2 ** 32):
    """The step 39 face_certificate repair, returning the exact dual {row: Fraction} (or None)."""
    tight = np.flatnonzero(support)
    transposed = matrix.T.tocsr()
    column_count = int(np.diff(matrix.tocsc().indptr).max())
    while float(np.abs(y).max()) * denominator * column_count >= 2.0 ** 62:
        denominator //= 2
    scaled = np.rint(y * denominator).astype(np.int64)
    columns = ms.independent_columns(matrix, tight)
    residual_scaled = cost[columns].astype(np.int64) * denominator - transposed[columns] @ scaled
    chosen = choose_rows(matrix, columns)
    block_t = matrix[chosen][:, columns].T.tocsr()
    correction = exact_solve(block_t, [Fraction(int(v), denominator) for v in residual_scaled])
    dual = {int(r): Fraction(int(scaled[r]), denominator) for r in np.flatnonzero(scaled)}
    for r, z in zip(chosen, correction):
        value = dual.get(int(r), Fraction(0)) + z
        if value:
            dual[int(r)] = value
        else:
            dual.pop(int(r), None)
    return dual


def dual_valid(matrix, rhs, cost, dual, beta):
    """Exact check of M^T y <= cost and b . y >= beta (integers after scaling)."""
    common = lcm(*(v.denominator for v in dual.values())) if dual else 1
    numerators = {r: v.numerator * (common // v.denominator) for r, v in dual.items()}
    csc = matrix.tocsc()
    for j in range(matrix.shape[1]):
        start, end = csc.indptr[j], csc.indptr[j + 1]
        total = sum(int(v) * numerators.get(int(r), 0) for r, v in zip(csc.indices[start:end], csc.data[start:end]))
        if total > int(cost[j]) * common:
            return False
    return sum(numerators.get(r, 0) * int(b) for r, b in enumerate(rhs)) >= beta * common


def check_dual(matrix, rhs, pairs, n, S, cost_c, beta, group_row, g_cols, record):
    cost = np.concatenate((np.array(cost_c, dtype=np.int64), np.zeros(len(pairs), dtype=np.int64)))
    shifted = cost.copy()
    shifted[g_cols] -= beta
    face = [s for s in S if int(np.dot(np.array(cost_c), s)) == beta]
    if not face:
        raise RuntimeError("No solution on the optimal face")
    support = np.zeros(matrix.shape[1], dtype=bool)
    for s in face:
        support |= ms.lifted_support(s, pairs, n)
    attempts = [("lifted", lambda: support)]

    def interior():
        t = perf_counter()
        z, status, _ = interior_point(matrix, rhs, shifted)
        record["interior_seconds"] = perf_counter() - t
        record["interior_status"] = status
        return support | (z > SUPPORT_TOL)

    attempts.append(("interior", interior))
    for name, make in attempts:
        current = make()
        y, info = strict_slack_dual_robust(matrix, shifted.astype(float), current.astype(int), time_limit=3600)
        record.setdefault("tries", []).append({"support": name, "size": int(current.sum()), "status": info["status"],
                                               "delta": info.get("delta"), "bound": info.get("bound")})
        if y is None or info["status"] != "Optimal" or info["delta"] <= 1e-9:
            continue
        dual = exact_dual(matrix, rhs, shifted, current, y)
        dual[group_row] = dual.get(group_row, Fraction(0)) + beta  # undo the shift: b . y = beta
        if not dual[group_row]:
            del dual[group_row]
        if dual_valid(matrix, rhs, cost, dual, beta):
            record["support"] = name
            return dual
    return None


def job(task, folder=FOLDER, ordering="var_low", stem=None):
    """ordering/stem: step 41d (lowvar_mid pipeline); the defaults are the step 42a export."""
    board, givens_text, anchors, solution_strings = task
    started = perf_counter()
    out = {"board": board, "anchors": anchors, "count": len(solution_strings)}
    try:
        ordinary, strong, strong_dual, conditioning, domains = preprocessing_certificates(givens_text)
        _, ms_domains = ms.preprocess(givens_text)
        if domains != ms_domains:
            raise RuntimeError("Preprocessing differs from step 39")
        rows = ms.Rows.from_domains(domains)
        n = len(rows.candidates)
        order = ms.make_order(ms.base_points(rows), ordering)
        keys = ms.keys_for(rows, order[:min(anchors, n)])
        model = rows.assemble(keys)
        matrix, rhs, pairs = model
        S = []
        for text in solution_strings:
            digits = [int(c) - 1 for c in text]
            S.append(np.array([int(digits[cell] == digit) for cell, digit in rows.candidates]))
        checks, shape = ms.hull_checks(rows, S)
        check_list = checks
        out.update(shape, checks=len(checks), candidates=n, rows=int(matrix.shape[0]),
                   columns=int(matrix.shape[1]))
        group_row = next(i for i in range(matrix.shape[0]) if rhs[i] == 1)
        g_cols = matrix[group_row].indices
        exported, records = [], []
        for cost_c, beta, kind in check_list:
            t = perf_counter()
            record = {"kind": kind}
            dual = check_dual(matrix, rhs, pairs, n, S, cost_c, beta, group_row, g_cols, record)
            record["seconds"] = perf_counter() - t
            records.append(record)
            if dual is None:
                out["check_records"] = records  # kept for diagnosis (added after step 41e)
                raise RuntimeError(f"No exact dual for a {kind} check")
            exported.append({"kind": kind, "beta": int(beta),
                             "cost": [[j, int(v)] for j, v in enumerate(cost_c) if v],
                             "dual": [[r, str(v)] for r, v in sorted(dual.items())]})
        out["check_records"] = records
        stem = stem or f"{board}_count"
        folder.mkdir(parents=True, exist_ok=True)
        write_matrix(folder / f"{stem}_base_matrix.mtx", ordinary)
        write_matrix(folder / f"{stem}_certificate.mtx", matrix)
        package = {
            "format_version": 2, "claim": "count", "matrix": f"{stem}_certificate.mtx",
            "base_matrix": f"{stem}_base_matrix.mtx", "givens": givens_text, "solutions": solution_strings,
            "strong_domains": [sorted(d) for d in strong], "strong_dual": strong_dual,
            "conditional_passes": conditioning, "projection_columns": rows.candidates, "pair_columns": list(pairs),
            "rows": [[anchor, rows.original_groups[group]] for anchor, group in keys], "rhs": rhs.tolist(),
            "checks": exported,
        }
        path = folder / f"{stem}_certificate.json"
        path.write_text(json.dumps(package, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        out["package"] = path.relative_to(CERTIFICATES).as_posix() if path.is_relative_to(CERTIFICATES) else str(path)
        out["package_bytes"] = sum((folder / f).stat().st_size for f in
                                   (path.name, package["matrix"], package["base_matrix"]))
        out["interior_checks"] = sum(r.get("support") == "interior" for r in records)
        out["reference_count"] = len(completions(decode(givens_text), limit=1000))
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def smoke(folder):
    """COUNT(1) package of the unique Nasty board at 96 anchors (not an experiment board)."""
    givens = PUZZLES["nasty"]
    (solution,) = completions(decode(givens), limit=2)
    return job(("nasty", givens, 96, ["".join(str(d + 1) for d in solution)]), folder=folder)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", default=None, help="folder for the Nasty COUNT(1) smoke package")
    parser.add_argument("--boards", nargs="*", default=None)
    args = parser.parse_args()
    if args.smoke:
        record = smoke(Path(args.smoke))
        print(json.dumps(record, indent=1))
        return int("error" in record)
    partial = OUTPUT.with_suffix(".jsonl")
    progress = OUTPUT.with_name(OUTPUT.stem + "_progress.log")
    key = lambda r: r["board"]  # noqa: E731
    _, done = resume_load(partial, key, lambda r: "error" not in r)
    tasks = [t for t in sources() if t[0] not in done and (args.boards is None or t[0] in args.boards)]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        futures = [pool.submit(job, t) for t in sorted(tasks, key=lambda t: -t[2])]
        for count, future in enumerate(as_completed(futures), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            log.write(f"{count}/{len(tasks)} {item['board']} {item.get('error', 'exported')} "
                      f"interior={item.get('interior_checks')} {item['seconds']:.0f}s\n")
            log.flush()
    results = resume_latest(resume_load(partial, key, lambda r: True)[0], key)
    report = {"boards": len(results), "exported": sum("error" not in r for r in results),
              "count_matches_reference": sum(r.get("reference_count") == r["count"] for r in results),
              "results": results}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
