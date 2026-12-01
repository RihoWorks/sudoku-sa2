"""Count the solutions of multi-solution Sudokus with SA-2 alone, without discrete branching (step 39).

Pre-registered before any result of this script was seen (step 39 of RESEARCH_LOG.md).

Question (user): can all solutions of a Sudoku with several solutions be found, and their number
proved, by the SA-2 relaxation only, without any discrete branching? Backtracking (completions) is
used only to select the boards and as an independent reference count, never inside the method.

Boards (17, each with 2-8 solutions by the reference count):
  - the "Nasty" Sudoku of Aragon Artacho, Borwein and Tam without its top-left clue 7 (5 solutions);
  - every single-clue removal from the 30 budget boards of step 16 that leaves 2-8 solutions
    (16 boards, found by the reference count before this registration).

Per board: propagation and LP conditioning (sound: they only remove candidates that lie in no
solution), then var_low doubling (128 base-model points, seeds 0-127) over sizes 64, 96, 128, 192
and all anchors. At each size P is the projection of the SA-2 model onto the candidates.
  1. Sampling: 16 Gaussian-objective LPs (seeds 0-15; integer since amendment 1, HiGHS IPM with crossover, i.e. vertices).
     Integral vertices are solutions and form S; distinct fractional vertices are recorded. The
     rank of the centred sample (tolerance 1e-6) is recorded as a diagnostic only.
     A fractional vertex shows P != conv(S) for every S: the method moves to the next size.
  2. Hull checks, in the order fixed by the user:
     (a) support: min of -sum x_i over candidates outside U = union of supports of S is >= 0;
     (b) affine hull: for every equation e.x = d of aff(S) that does not follow from the Sudoku
         group equations restricted to U, both min e.x >= d and min -e.x >= -d;
     (c) facets of conv(S) inside aff(S): min a.x >= beta for each facet.
     Each is an LP over the model. A violation (> 1e-6) gives a vertex: integral -> add it to S and
     restart the checks; fractional -> move to the next size. All checks passing means numerically
     P = conv(S), hence the integral points of P, which include every Sudoku solution, are exactly S.
  3. Exact certificates for every final check: the cost is shifted by beta times one group row so
     that the optimum is 0, the support T is the union of the lifted supports of the solutions on
     the optimal face, a strict-slack dual (lp_strict_dual, escalating box) is rounded and its
     equalities on T are fixed by an exact rational solve on a maximal independent column subset of
     A[:, T]; then A^T y <= c' and b^T y = 0 are checked with integers.
Outcome per board: COUNT(k) proved (all checks exact), numerical only (some certificate failed),
fractional (a fractional vertex at every size) or time limit (5400 s per board, checked between
LPs). The count is compared with the reference count afterwards.

Pre-registered hypotheses:
H1: on >= 12 of 17 boards the method reaches numerical P = conv(S) at some size, with |S| equal to
    the reference count.
H2: on >= 10 of 17 boards every final check gets an exact certificate.
H3 (never expected, checked): no board gets a proved count that differs from the reference count.
Descriptive: the size reached, the number of LPs, the number of residual affine equations and
facets, the sample rank versus |S| - 1, the fractional vertices met at smaller sizes.

Limits stated in advance: the preprocessing eliminations are computed by trusted code and not
exported as certificates here; the exact checks cover the SA-2 step only.

Amendment 1 (written after the first 5 of 17 boards had finished, before a rerun of all 17): 3 of
the 5 boards stopped with "HiGHS Status 4: Solve error" in the Gaussian sample LPs at 96 or 128
anchors (IPM with crossover; integer-cost LPs never failed in steps 31-34, and step 24b saw a
similar failure with non-integer costs). Two boards finished: #187-64 COUNT(3) and #284-4 COUNT(4),
both proved exactly. The run was stopped. Changes: the sample costs are rint(1000 * Gaussian)
(same seeds 0-15), and any LP that ends in a solver error is solved again by HiGHS dual simplex
(recorded per size). Everything else, including H1-H3, is unchanged; all 17 boards are rerun.
The first run is kept as lp_multi_solution_run1*. Check before the rerun: the unique Nasty board again
gave COUNT(1) proved at 96 anchors (279 s, no fallback needed).

Checks before registration (no experiment board was run): a toy instance of hull_checks (triangle
and segment) and the unique Nasty board, which gave COUNT(1) proved at 96 anchors in 503 s with 32
samples per size; the sample count was then lowered to 16 and the board limit set to 5400 s.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from fractions import Fraction  # noqa: E402
from itertools import combinations  # noqa: E402
import json  # noqa: E402
from math import lcm  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.linalg import qr  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from lp_doubling import lp  # noqa: E402
from sudoku_lp.lp_experiment import propagate  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS, completions  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode, stronger_domains  # noqa: E402
from lp_full_sa2_check import records  # noqa: E402
from lp_lowvar_pipeline import base_points, make_order  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_strict_dual import choose_rows, exact_solve, strict_slack_dual_robust  # noqa: E402
from lp_user_puzzle import PUZZLES  # noqa: E402

BOARD_REMOVALS = ((97, 37), (101, 20), (187, 64), (197, 0), (218, 41), (219, 59), (257, 68), (284, 4), (284, 45),
                  (311, 56), (318, 34), (318, 54), (339, 62), (343, 42), (343, 68), (371, 28))
SIZES = (64, 96, 128, 192)
SAMPLES = 16
TOL = 1e-6
BOARD_TIME = 5400
WORKERS = 5
OUTPUT = artifact("lp_multi_solution.json")
PARTIAL = artifact("lp_multi_solution.jsonl")
PROGRESS = artifact("lp_multi_solution_progress.log")


def boards():
    out = [("nasty_minus_top_left_7", PUZZLES["nasty_minus_top_left_7"])]
    for board, cell in BOARD_REMOVALS:
        givens = records()[board]["givens"].replace("0", ".")
        out.append((f"forum1106_{board}_minus_{cell}", givens[:cell] + "." + givens[cell + 1:]))
    return out


# ---------- exact linear algebra over Fractions ----------

def rref(rows_in):
    """Reduced row echelon form of a list of Fraction rows; returns (rows, pivot columns)."""
    m = [list(r) for r in rows_in]
    pivots, r = [], 0
    width = len(m[0]) if m else 0
    for c in range(width):
        p = next((i for i in range(r, len(m)) if m[i][c] != 0), None)
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        inv = 1 / m[r][c]
        m[r] = [v * inv for v in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [a - f * b for a, b in zip(m[i], m[r])]
        pivots.append(c)
        r += 1
        if r == len(m):
            break
    return m[:r], pivots


def nullspace(rows_in, width):
    """Basis of {v : row . v = 0 for all rows} (Fractions)."""
    if not rows_in:
        return [[Fraction(int(i == j)) for j in range(width)] for i in range(width)]
    m, pivots = rref(rows_in)
    free = [c for c in range(width) if c not in pivots]
    basis = []
    for f in free:
        v = [Fraction(0)] * width
        v[f] = Fraction(1)
        for row, p in zip(m, pivots):
            v[p] = -row[f]
        basis.append(v)
    return basis


def rank(rows_in):
    return len(rref(rows_in)[1]) if rows_in else 0


def integer_scale(vector, constant):
    common = lcm(*(Fraction(v).denominator for v in list(vector) + [constant]))
    return [int(Fraction(v) * common) for v in vector], int(Fraction(constant) * common)


# ---------- hull checks ----------

def hull_checks(rows, solutions):
    """Checks (cost over candidates as int list, beta, kind) whose minima >= beta prove P subset conv(S)."""
    n = len(rows.candidates)
    union = sorted({i for s in solutions for i in np.flatnonzero(s)})
    position = {c: k for k, c in enumerate(union)}
    checks = [([-int(i not in position) for i in range(n)], 0, "support")]
    points = [[Fraction(int(s[c])) for c in union] for s in solutions]
    origin = points[0]
    directions = [[a - b for a, b in zip(p, origin)] for p in points[1:]]
    dirs_basis = rref(directions)[0] if directions else []
    dim = len(dirs_basis)
    width = len(union)
    # Group equations restricted to U: G x = 1 (groups touching U).
    group_rows = []
    for members in rows.groups:
        inside = [position[c] for c in members if c in position]
        if inside:
            v = [Fraction(0)] * width
            for k in inside:
                v[k] = Fraction(1)
            group_rows.append(v)
    # Equations of aff(S): e with e . d = 0 for all directions; keep those not implied by the groups.
    equations = nullspace(dirs_basis, width)
    span = list(rref(group_rows)[0]) if group_rows else []
    residual = []
    for e in equations:
        if rank(span + [e]) > len(span):
            span = list(rref(span + [e])[0])
            residual.append(e)
    for e in residual:
        d = sum(a * b for a, b in zip(e, origin))
        full = [Fraction(0)] * n
        for k, c in enumerate(union):
            full[c] = e[k]
        cost, beta = integer_scale(full, d)
        checks.append((cost, beta, "affine_min"))
        checks.append(([-v for v in cost], -beta, "affine_max"))
    # Facets of conv(S) inside aff(S), in coordinates z of the direction basis.
    facets = []
    if dim >= 1:
        basis = dirs_basis  # rows b_1..b_dim
        gram = [[sum(a * b for a, b in zip(bi, bj)) for bj in basis] for bi in basis]
        coords = []
        for p in points:
            rhs = [sum(a * b for a, b in zip(bi, [x - o for x, o in zip(p, origin)])) for bi in basis]
            aug, _ = rref([g + [r] for g, r in zip(gram, rhs)])
            coords.append([row[-1] for row in aug])
        seen = set()
        for subset in combinations(range(len(points)), dim):
            base = coords[subset[0]]
            diffs = [[a - b for a, b in zip(coords[i], base)] for i in subset[1:]]
            normals = nullspace(diffs, dim) if diffs else [[Fraction(int(i == j)) for j in range(dim)]
                                                           for i in range(dim)]
            if len(normals) != 1:
                continue
            normal = normals[0]
            values = [sum(a * b for a, b in zip(normal, z)) for z in coords]
            level = values[subset[0]]
            if all(v >= level for v in values):
                pass
            elif all(v <= level for v in values):
                normal, values, level = [-a for a in normal], [-v for v in values], -level
            else:
                continue
            key = tuple(sorted(i for i, v in enumerate(values) if v == level))
            if key in seen:
                continue
            seen.add(key)
            # Functional on x: a = B^T G^{-1} normal (a . (x - origin) = normal . z).
            aug, _ = rref([g + [v] for g, v in zip(gram, normal)])
            w = [row[-1] for row in aug]
            a = [sum(w[k] * basis[k][j] for k in range(dim)) for j in range(width)]
            beta = level + sum(x * o for x, o in zip(a, origin))
            full = [Fraction(0)] * n
            for k, c in enumerate(union):
                full[c] = a[k]
            cost, b = integer_scale(full, beta)
            facets.append((cost, b, "facet"))
    checks.extend(facets)
    return checks, {"union": len(union), "dimension": dim, "residual_equations": len(residual),
                    "facets": len(facets)}


# ---------- exact face certificate ----------

def lifted_support(solution, pairs, n):
    x = np.asarray(solution, dtype=int)
    return np.concatenate((x, [x[a] * x[b] for a, b in pairs])).astype(bool)


def independent_columns(matrix, tight):
    sub = matrix[:, tight].tocsc()
    gram = (sub.T @ sub).toarray().astype(float)
    _, r, piv = qr(gram, pivoting=True, mode="economic")
    diag = np.abs(np.diag(r))
    k = int((diag > diag[0] * 1e-9).sum()) if len(diag) else 0
    return np.sort(tight[piv[:k]])


def face_certificate(matrix, rhs, cost, support, y, denominator=2 ** 32):
    tight = np.flatnonzero(support)
    transposed = matrix.T.tocsr()
    column_count = int(np.diff(matrix.tocsc().indptr).max())
    while float(np.abs(y).max()) * denominator * column_count >= 2.0 ** 62:
        denominator //= 2
    scaled = np.rint(y * denominator).astype(np.int64)
    columns = independent_columns(matrix, tight)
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
    common = lcm(*(v.denominator for v in dual.values())) if dual else 1
    numerators = {r: v.numerator * (common // v.denominator) for r, v in dual.items()}
    csc = matrix.tocsc()
    tight_set = set(tight.tolist())
    worst_tight, min_loose = 0, None
    for j in range(matrix.shape[1]):
        start, end = csc.indptr[j], csc.indptr[j + 1]
        total = sum(int(v) * numerators.get(int(r), 0) for r, v in zip(csc.indices[start:end], csc.data[start:end]))
        gap = int(cost[j]) * common - total
        if j in tight_set:
            worst_tight = max(worst_tight, abs(gap))
        elif min_loose is None or gap < min_loose:
            min_loose = gap
    objective = sum(numerators.get(r, 0) * int(b) for r, b in enumerate(rhs))
    ok = worst_tight == 0 and (min_loose is None or min_loose >= 0) and objective == 0
    return ok, {"independent_columns": len(columns), "tight": len(tight), "nonzero_dual_rows": len(dual),
                "tight_exact": worst_tight == 0, "loose_nonnegative": min_loose is None or min_loose >= 0,
                "objective_zero": objective == 0, "denominator_digits": len(str(common))}


# ---------- per board ----------

def preprocess(givens_text):
    givens = decode(givens_text)
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    strong = stronger_domains(propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS), use_matching=True)
    domains, _ = project_by_conditioning(strong)
    return givens, domains


def solve(cost, model, record):
    """Amendment 1: HiGHS IPM with crossover; on a solver error, the same LP by HiGHS dual simplex."""
    try:
        return lp(cost, model)
    except RuntimeError as error:
        record.setdefault("ipm_errors", []).append(str(error))
        result = linprog(cost, A_eq=model[0], b_eq=model[1], method="highs-ds", options={"time_limit": 3600})
        if result.status != 0:
            raise RuntimeError(f"Simplex fallback failed too: {result.message}") from error
        record["simplex_fallbacks"] = record.get("simplex_fallbacks", 0) + 1
        return result


def rounded_point(rows, x):
    """Integral rounding of an LP point, or None if fractional. A rounded point must satisfy every
    group equation (each active cell/row/column/box holds exactly one candidate); this cheap check
    was added after an external audit (before, only certify/export checked the solutions)."""
    r = np.round(x)
    if not np.allclose(x, r, atol=TOL, rtol=0):
        return None
    r = r.astype(int)
    if any(sum(int(r[i]) for i in group) != 1 for group in rows.groups):
        raise RuntimeError("Rounded LP point violates a group equation")
    return r


def run_size(rows, order, k, started, out):
    n = len(rows.candidates)
    model = rows.assemble(keys_for(rows, order[:k]))
    matrix, rhs, pairs = model
    record = {"anchors": k, "rows": int(matrix.shape[0]), "columns": int(matrix.shape[1]), "lp_calls": 0}
    solutions, fractional = {}, set()
    samples = []
    for seed in range(SAMPLES):
        gauss = np.rint(1000 * np.random.default_rng(seed).standard_normal(n))  # amendment 1: integer costs
        cost = np.concatenate((gauss, np.zeros(len(pairs))))
        x = solve(cost, model, record).x[:n]
        record["lp_calls"] += 1
        samples.append(x)
        r = rounded_point(rows, x)
        if r is not None:
            solutions[tuple(r)] = True
        else:
            fractional.add(tuple(np.round(x, 6)))
    pts = np.array(samples)
    sv = np.linalg.svd(pts - pts.mean(axis=0), compute_uv=False)
    record.update(sample_rank=int((sv > TOL * max(1.0, sv[0] if len(sv) else 1)).sum()),
                  sampled_solutions=len(solutions), sampled_fractional=len(fractional))
    if fractional:
        record["outcome"] = "fractional_vertex_in_sample"
        return record, None
    S = [np.array(s) for s in solutions]
    for _ in range(50):
        if perf_counter() - started > BOARD_TIME:
            record["outcome"] = "time_limit"
            return record, None
        checks, shape = hull_checks(rows, S)
        violated = None
        for cost_c, beta, kind in checks:
            cost = np.concatenate((np.array(cost_c, dtype=float), np.zeros(len(pairs))))
            result = solve(cost, model, record)
            record["lp_calls"] += 1
            if result.fun < beta - TOL * max(1, np.abs(cost_c).max()):
                violated = (kind, result.x[:n])
                break
        if violated is None:
            record.update(outcome="hull_numerical", solutions=len(S), **shape)
            return record, (model, S, checks)
        x = violated[1]
        r = rounded_point(rows, x)
        if r is not None:
            S.append(r)
        else:
            record.update(outcome="fractional_vertex_in_check", check=violated[0], solutions=len(S))
            return record, None
    record["outcome"] = "iteration_limit"
    return record, None


def certify(rows, model, S, checks):
    matrix, rhs, pairs = model
    n = len(rows.candidates)
    group_row = next(i for i in range(matrix.shape[0]) if rhs[i] == 1)  # first group row (anchor None)
    g_cols = matrix[group_row].indices
    results = []
    for cost_c, beta, kind in checks:
        cost = np.concatenate((np.array(cost_c, dtype=np.int64), np.zeros(len(pairs), dtype=np.int64)))
        shifted = cost.copy()
        shifted[g_cols] -= beta  # c'.x = c.x - beta on every feasible x
        face = [s for s in S if int(np.dot(np.array(cost_c), s)) == beta]
        if not face:
            results.append({"kind": kind, "ok": False, "reason": "no solution on the optimal face"})
            continue
        support = np.zeros(matrix.shape[1], dtype=bool)
        for s in face:
            support |= lifted_support(s, pairs, n)
        try:
            y, info = strict_slack_dual_robust(matrix, shifted.astype(float), support.astype(int), time_limit=3600)
            if y is None or info["status"] != "Optimal" or info["delta"] <= 1e-9:
                results.append({"kind": kind, "ok": False, "reason": "no strict-slack dual", "info": info})
                continue
            ok, diag = face_certificate(matrix, rhs, shifted, support, y)
            results.append({"kind": kind, "ok": ok, "face_solutions": len(face), "info": info, **diag})
        except Exception as error:  # recorded
            results.append({"kind": kind, "ok": False, "reason": f"{type(error).__name__}: {error}"})
    return results


def job(task):
    name, givens_text = task
    started = perf_counter()
    out = {"board": name, "givens": givens_text, "sizes": []}
    try:
        givens, domains = preprocess(givens_text)
        out["reference_count"] = len(completions(givens, limit=1000))
        rows = Rows.from_domains(domains)
        n = len(rows.candidates)
        out["candidates"] = n
        order = make_order(base_points(rows), "var_low")
        for k in (*[s for s in SIZES if s < n], n):
            record, found = run_size(rows, order, k, started, out)
            out["sizes"].append(record)
            if found is not None:
                model, S, checks = found
                out["count"] = len(S)
                out["solutions"] = ["".join(str(d + 1) for d in solution_digits(rows, s)) for s in S]
                certs = certify(rows, model, S, checks)
                out["certificates"] = certs
                out["exact"] = all(c["ok"] for c in certs)
                out["outcome"] = f"COUNT({len(S)}) proved" if out["exact"] else "numerical only"
                break
            if record.get("outcome") == "time_limit":
                out["outcome"] = "time_limit"
                break
        else:
            out["outcome"] = "fractional"
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def solution_digits(rows, s):
    digits = dict(rows.fixed)
    digits.update((cell, digit) for index, (cell, digit) in enumerate(rows.candidates) if s[index] == 1)
    return [digits[cell] for cell in range(81)]


def key_of(result):
    return result["board"]


def main():
    parser = ArgumentParser()
    parser.add_argument("--boards", nargs="*")
    args = parser.parse_args()
    tasks = [b for b in boards() if not args.boards or b[0] in args.boards]
    _, done = resume_load(PARTIAL, key_of, lambda r: "error" not in r)
    tasks = [t for t in tasks if t[0] not in done]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, PARTIAL.open("a", encoding="utf-8") as stream, \
            PROGRESS.open("a", encoding="utf-8") as progress:
        futures = [pool.submit(job, t) for t in tasks]
        for count, future in enumerate(as_completed(futures), 1):
            result = future.result()
            stream.write(json.dumps(result) + "\n")
            stream.flush()
            progress.write(f"{count}/{len(tasks)} {result['board']} {result.get('outcome', result.get('error'))} "
                           f"count={result.get('count')} ref={result.get('reference_count')} {result['seconds']:.0f}s\n")
            progress.flush()
    results = resume_latest(resume_load(PARTIAL, key_of, lambda r: True)[0], key_of)
    hull = [r for r in results if r.get("count") is not None and r["count"] == r.get("reference_count")]
    exact = [r for r in results if r.get("exact")]
    wrong = [r["board"] for r in results if r.get("exact") and r["count"] != r.get("reference_count")]
    report = {"boards": len(results), "hull_with_reference_count": len(hull), "exact": len(exact),
              "proved_count_differs": wrong,
              "verdict": {"H1": len(hull) >= 12, "H2": len(exact) >= 10, "H3": not wrong},
              "results": results}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: report[k] for k in ("boards", "hull_with_reference_count", "exact", "proved_count_differs",
                                             "verdict")}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
