"""Exact zero duals for large lifts via strict complementarity (step 29).

When the uniqueness LP min c.x s.t. Ax = b, x >= 0 has the lifted solution x* as its only optimum,
the Goldman-Tucker theorem gives an optimal dual y with A_T' y = c_T on the support T of x* and
strictly positive slack c_j - (A'y)_j on every other column. Such a y survives rounding:

1. strict_slack_dual: solve max delta s.t. A_T' y = c_T, A_N' y + delta <= c_N, |y| <= M.
2. exact_certificate: round y to the grid 1/D (D a power of two), then restore A_T' y = c_T exactly
   by adding a correction z on |T| rows R chosen so that A[R, T] is nonsingular; z solves
   A[R, T]' z = c_T - A_T' y_rounded with exact fractions (sparse elimination in the pivot order
   of a floating-point LU). Every equality and inequality is then checked with exact integers.
With A_T' y = c_T exactly, b'y = (A x*)'y = x*'A'y = c'x* = 0, so the dual objective is zero.
The result is the usual [[row, "p/q"], ...] dual that the standard-library verifier checks.
A failure (delta <= 0, or a slack that the correction makes negative) is reported, never hidden.
"""

from fractions import Fraction
from math import lcm

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack
from scipy.sparse.linalg import splu


def solution_support(cost, pairs, size):
    x = (cost[:size] == 0).astype(int)
    return np.concatenate((x, [x[a] * x[b] for a, b in pairs]))


def strict_slack_dual(matrix, cost, support, bound=1e4, time_limit=3600):
    transposed = matrix.T.tocsr()
    tight, loose = np.flatnonzero(support), np.flatnonzero(support == 0)
    rows = matrix.shape[0]
    equality = hstack([transposed[tight], csr_matrix((len(tight), 1))]).tocsr()
    inequality = hstack([transposed[loose], csr_matrix(np.ones((len(loose), 1)))]).tocsr()
    objective = np.zeros(rows + 1)
    objective[-1] = -1
    result = linprog(objective, A_ub=inequality, b_ub=cost[loose], A_eq=equality, b_eq=cost[tight],
                     bounds=[(-bound, bound)] * rows + [(0, 1)], method="highs-ipm",
                     options={"time_limit": time_limit})
    if result.x is None:
        return None, {"status": int(result.status), "message": result.message}
    y = result.x[:rows]
    return y, {"status": int(result.status), "delta": float(result.x[-1]),
               "min_slack": float((cost[loose] - transposed[loose] @ y).min()) if len(loose) else 0.0,
               "equality_residual": float(np.abs(transposed[tight] @ y - cost[tight]).max(initial=0))}


def strict_slack_dual_ipm(matrix, cost, support, bound=1e4, time_limit=3600):
    """Same LP as strict_slack_dual, solved by HiGHS IPM without crossover (an interior point is enough).

    bound=None leaves y free; delta <= 1 keeps the LP bounded either way.
    """
    import highspy
    transposed = matrix.T.tocsr()
    tight, loose = np.flatnonzero(support), np.flatnonzero(support == 0)
    rows = matrix.shape[0]
    constraints = hstack([vstack_rows(transposed[tight], transposed[loose]),
                          csr_matrix(np.concatenate((np.zeros(len(tight)), np.ones(len(loose)))).reshape(-1, 1))]).tocsr()
    lower = np.concatenate((cost[tight], np.full(len(loose), -highspy.kHighsInf))).astype(float)
    upper = np.concatenate((cost[tight], cost[loose])).astype(float)
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("solver", "ipm")
    h.setOptionValue("run_crossover", "off")
    h.setOptionValue("time_limit", float(time_limit))
    objective = np.zeros(rows + 1)
    objective[-1] = -1.0
    box = highspy.kHighsInf if bound is None else bound
    col_lower = np.concatenate((np.full(rows, -box), [0.0]))
    col_upper = np.concatenate((np.full(rows, box), [1.0]))
    h.passModel(highspy.HighsLp())  # reset
    h.addVars(rows + 1, col_lower, col_upper)
    h.changeColsCost(rows + 1, np.arange(rows + 1, dtype=np.int32), objective)
    h.addRows(constraints.shape[0], lower, upper, constraints.nnz, constraints.indptr.astype(np.int32),
              constraints.indices.astype(np.int32), constraints.data.astype(float))
    h.run()
    status = h.modelStatusToString(h.getModelStatus())
    values = np.array(h.getSolution().col_value)
    if status != "Optimal" or len(values) != rows + 1 or not np.isfinite(values).all():
        return None, {"status": status}
    y = values[:rows]
    return y, {"status": status, "delta": float(values[-1]),
               "min_slack": float((cost[loose] - transposed[loose] @ y).min()) if len(loose) else 0.0,
               "equality_residual": float(np.abs(transposed[tight] @ y - cost[tight]).max(initial=0))}


def strict_slack_dual_robust(matrix, cost, support, time_limit=3600, bounds=(1e4, 1e6, 1e8)):
    """Strict-slack dual with an escalating box |y| <= bound.

    Codex review (2026-11-29): a zero delta inside a box only says that no strictly complementary
    dual fits in that box; on the 13-anchor #219 proof model the box 1e2 is infeasible, 1e4 gives
    delta 0.0025 and 1e6 gives delta 1. Leaving y free is not an option with IPM without crossover
    (it reported that model as infeasible). So the box grows until delta > 1e-9; if even the largest
    box gives no strictly positive delta the result is inconclusive, never a counterexample.
    """
    for bound in bounds:
        y, info = strict_slack_dual_ipm(matrix, cost, support, bound=bound, time_limit=time_limit)
        info["bound"] = bound
        if y is not None and info["status"] == "Optimal" and info["delta"] > 1e-9:
            return y, info
    return y, info


def vstack_rows(top, bottom):
    from scipy.sparse import vstack
    return vstack([top, bottom], format="csr")


def choose_rows(matrix, tight):
    """|T| rows R with A[R, T] nonsingular, by greedy elimination over the rows that touch T."""
    sub = matrix[:, tight].tocsr()
    touching = np.flatnonzero(np.diff(sub.indptr) > 0)
    dense = sub[touching].toarray().astype(float)
    # Row-pivoted Gaussian elimination on the touching rows (columns are the |T| unknowns).
    from scipy.linalg import lu
    p, _, _ = lu(dense, p_indices=True)  # dense = L[p] @ U, so row i sits at position p[i]
    chosen = touching[np.argsort(p)[:len(tight)]]
    if np.linalg.matrix_rank(matrix[chosen][:, tight].toarray()) != len(tight):
        raise RuntimeError("Chosen rows do not give a nonsingular block")
    return chosen


def exact_solve(square, rhs):
    """Solve square @ z = rhs exactly (square: integer scipy sparse, rhs: list of Fractions)."""
    n = square.shape[0]
    lu = splu(square.tocsc().astype(float), permc_spec="COLAMD")
    perm_r, perm_c = lu.perm_r, lu.perm_c
    # Reorder: row i of the permuted system is original row inverse(perm_r)[i]; column j is perm_c[j].
    row_of = np.empty(n, dtype=int)
    row_of[perm_r] = np.arange(n)
    csr = square.tocsr()
    col_pos = {int(c): j for j, c in enumerate(perm_c)}
    rows = []
    for i in range(n):
        r = int(row_of[i])
        start, end = csr.indptr[r], csr.indptr[r + 1]
        rows.append({col_pos[int(c)]: Fraction(int(v)) for c, v in zip(csr.indices[start:end], csr.data[start:end])})
    values = [Fraction(rhs[int(row_of[i])]) for i in range(n)]
    for k in range(n):
        pivot_row = next((i for i in range(k, n) if rows[i].get(k)), None)
        if pivot_row is None:
            raise RuntimeError("Singular block in exact elimination")
        if pivot_row != k:
            rows[k], rows[pivot_row] = rows[pivot_row], rows[k]
            values[k], values[pivot_row] = values[pivot_row], values[k]
        pivot = rows[k][k]
        for i in range(k + 1, n):
            factor = rows[i].get(k)
            if not factor:
                continue
            factor = factor / pivot
            for j, v in rows[k].items():
                updated = rows[i].get(j, 0) - factor * v
                if updated:
                    rows[i][j] = updated
                else:
                    rows[i].pop(j, None)
            values[i] -= factor * values[k]
    solution = [Fraction(0)] * n
    for k in range(n - 1, -1, -1):
        total = values[k] - sum(v * solution[j] for j, v in rows[k].items() if j > k)
        solution[k] = total / rows[k][k]
    out = [Fraction(0)] * n
    for j, c in enumerate(perm_c):
        out[int(c)] = solution[j]
    return out


def exact_certificate(matrix, cost, support, y, denominator=2 ** 32):
    tight = np.flatnonzero(support)
    transposed = matrix.T.tocsr()
    # Keep A'Y within int64: |Y| * (largest column count) must stay below 2^62 (larger boxes, Codex review).
    column_count = int(np.diff(matrix.tocsc().indptr).max())
    while float(np.abs(y).max()) * denominator * column_count >= 2.0 ** 62:
        denominator //= 2
    scaled = np.rint(y * denominator).astype(np.int64)
    residual_scaled = cost[tight].astype(np.int64) * denominator - transposed[tight] @ scaled  # exact in int64
    chosen = choose_rows(matrix, tight)
    block_t = matrix[chosen][:, tight].T.tocsr()  # A[R, T]'
    correction = exact_solve(block_t, [Fraction(int(v), denominator) for v in residual_scaled])
    dual = {int(r): Fraction(int(scaled[r]), denominator) for r in np.flatnonzero(scaled)}
    for r, z in zip(chosen, correction):
        value = dual.get(int(r), Fraction(0)) + z
        if value:
            dual[int(r)] = value
        else:
            dual.pop(int(r), None)
    # Exact checks with a common denominator.
    common = lcm(*(v.denominator for v in dual.values()))
    numerators = {r: v.numerator * (common // v.denominator) for r, v in dual.items()}
    csc = matrix.tocsc()
    worst_tight, min_loose = 0, None
    tight_set = set(tight.tolist())
    for j in range(matrix.shape[1]):
        start, end = csc.indptr[j], csc.indptr[j + 1]
        total = sum(int(v) * numerators.get(int(r), 0) for r, v in zip(csc.indices[start:end], csc.data[start:end]))
        gap = int(cost[j]) * common - total
        if j in tight_set:
            worst_tight = max(worst_tight, abs(gap))
        elif min_loose is None or gap < min_loose:
            min_loose = gap
    diagnostics = {"rows_corrected": len(chosen), "nonzero_dual_rows": len(dual),
                   "denominator_digits": len(str(common)), "tight_exact": worst_tight == 0,
                   "loose_nonnegative": min_loose is None or min_loose >= 0,
                   "min_loose_slack": float(Fraction(min_loose, common)) if min_loose is not None else None}
    if worst_tight != 0 or (min_loose is not None and min_loose < 0):
        return None, diagnostics
    return [[r, str(v)] for r, v in sorted(dual.items())], diagnostics


def independent_tight_columns(matrix, tight):
    """A maximal linearly independent subset of the columns ``tight`` (pivoted QR of the Gram matrix)."""
    from scipy.linalg import qr

    sub = matrix[:, tight].tocsc()
    gram = (sub.T @ sub).toarray().astype(float)
    _, r, pivots = qr(gram, pivoting=True, mode="economic")
    diagonal = np.abs(np.diag(r))
    rank = int((diagonal > diagonal[0] * 1e-9).sum()) if len(diagonal) else 0
    return np.sort(tight[pivots[:rank]])


def zero_dual_certificate(marginals, matrix, rhs, cost, support=None, denominator=2 ** 32):
    """Prove cost . z >= 0 over {z >= 0 : matrix z = rhs} using an exact dual y.

    A feasible point of cost zero proves equality. Returns (certificate as [[row, "p/q"], ...]
    or None, method).

    First the rationalized solver marginals (exact_zero_dual, denominators up to 10^6). That is a
    heuristic, so if it fails (external audit, 2026-12-01) the strict-slack dual on ``support``
    (default: zero-cost columns, a heuristic for Sudoku's nonpositive objectives) is rounded to a dyadic
    grid and corrected exactly on an independent subset of the support columns, as in the 42a
    exporter. Both results are checked exactly here; None when both fail."""
    from sudoku_lp.lp_benchmark_external import exact_zero_dual  # local: that module is heavy

    certificate = exact_zero_dual(marginals, matrix, rhs, cost)
    if certificate is not None:
        return certificate, "rationalized"
    if not isinstance(denominator, int) or denominator < 1:
        raise ValueError("The rationalization denominator must be a positive integer")
    matrix = matrix.tocsr()
    exact_data = (matrix.data, np.asarray(rhs), np.asarray(cost))
    if any(not np.isfinite(values).all() or np.any(values != np.trunc(values))
           or np.any(np.abs(values.astype(float)) >= 2.0 ** 62) for values in exact_data):
        return None, "failed"
    matrix = matrix.astype(np.int64)
    cost = np.asarray(cost, dtype=np.int64)
    support = (cost == 0).astype(int) if support is None else np.asarray(support)
    y, info = strict_slack_dual_robust(matrix, cost.astype(float), support, time_limit=3600)
    if y is None or info["status"] != "Optimal" or info["delta"] <= 1e-9:
        return None, "failed"
    try:
        tight = independent_tight_columns(matrix, np.flatnonzero(support))
        transposed = matrix.T.tocsr()
        column_norm = float(np.asarray(abs(matrix).astype(float).sum(axis=0)).max(initial=0))
        arithmetic_scale = max(float(np.abs(y).max(initial=0)) * max(1, column_norm),
                               float(np.abs(cost).max(initial=0)))
        while denominator and arithmetic_scale * denominator >= 2.0 ** 60:
            denominator //= 2
        if not denominator:
            return None, "failed"
        scaled = np.rint(y * denominator).astype(np.int64)
        residual = cost[tight] * denominator - transposed[tight] @ scaled
        chosen = choose_rows(matrix, tight) if len(tight) else []
        correction = exact_solve(matrix[chosen][:, tight].T.tocsr(),
                                 [Fraction(int(v), denominator) for v in residual]) if len(tight) else []
    except RuntimeError:
        return None, "failed"
    dual = {int(r): Fraction(int(scaled[r]), denominator) for r in np.flatnonzero(scaled)}
    for r, z in zip(chosen, correction):
        dual[int(r)] = dual.get(int(r), Fraction(0)) + z
    dual = {r: v for r, v in dual.items() if v}
    common = lcm(*(v.denominator for v in dual.values())) if dual else 1
    numerators = {r: v.numerator * (common // v.denominator) for r, v in dual.items()}
    csc = matrix.tocsc()
    for j in range(matrix.shape[1]):
        start, end = csc.indptr[j], csc.indptr[j + 1]
        if sum(int(v) * numerators.get(int(r), 0) for r, v in zip(csc.indices[start:end], csc.data[start:end])) > int(cost[j]) * common:
            return None, "failed"
    if sum(numerators.get(r, 0) * int(b) for r, b in enumerate(rhs)) != 0:
        return None, "failed"
    return [[r, str(v)] for r, v in sorted(dual.items())], "strict_slack"
