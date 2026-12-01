"""Step 41b: is the missing certificate of board #284-45 a support problem of the lift?

Pre-registered before any result of this script was seen (step 41b of RESEARCH_LOG.md). Written
for an unattended overnight run: the SHA-256 of this file and the start time are recorded in
docs/preregistration_hashes.txt before the run; the git commit follows in the morning.

Background (step 39): on forum1106_284_minus_45 (8 solutions) the method reached numerical
P = conv(S) at 128 anchors (dim 7, 3 residual affine equations, 8 facets), but the support check,
all 6 affine checks and 4 of 8 facets got no strict-slack dual (delta = 0 even in the box 1e8).
Hypothesis (mine, untested): the projection is exact, but in the lifted space mixed pair variables
x_ab (a and b from different solutions) are positive on the optimal face. Then the true support of
the face is larger than T = union of the rank-one lifts of the face solutions, and no strictly
complementary dual exists on T, although the checked statement may be true.

Plan (the user's five steps), for every check whose step 39 certificate fails again here:
  1. Rebuild the step 39 model of the board at 128 anchors (same code: preprocess, var_low order,
     run_size) and its checks. The shifted cost c' has optimum 0 on the face.
  2. Interior point of the optimal face: HiGHS IPM without crossover on min c'.z, Az = b, z >= 0.
     Support T_int = {j : z_j > 1e-7}. Compare with T.
  3. Extra columns E = T_int - T, split into candidate columns and pair columns; pairs are "mixed"
     if no face solution contains both candidates.
  4. Exact witnesses for up to 10 extra columns per check (largest interior value first): maximise
     z_j over {Az = b, c'.z = 0, z >= 0} by HiGHS dual simplex (a vertex), solve the vertex's
     columns exactly over the rationals, and check A z = b, c'.z = 0, z >= 0, z_j > 0 with
     Fractions. A passing witness proves that column j is positive on the optimal face.
  5. The strict-slack dual (escalating box) on the extended support T_int, then the exact face
     certificate of step 39 (face_certificate: A^T y <= c', equality on T_int, b.y = 0, integers).
     Its validity does not depend on T_int being the true support.

Hypotheses:
  H1: for every failing check the interior support is strictly larger than T, and every exact
      witness attempted passes (the support explanation holds).
  H2: with the extended support, every failing check gets an exact certificate, so the board's
      COUNT(8) becomes proved.
  Descriptive: |T|, |T_int|, extra candidate/pair/mixed counts, delta and box of the new duals, times.
Board budget: 4 h, checked between LPs; a check left over is reported as not reached.
Smoke test before the run, not on the experiment board: step 39 board forum1106_284_minus_4
(COUNT(4) proved at 96 anchors) with --force-analysis on its first checks, so that steps 2-5 run
although the step 39 certificate holds. Result: hull at 96 anchors in 318 s; for the support check
and one facet the interior support equalled T exactly (1435 and 1015 columns, 0 extra) and the
"extended" certificate was valid; 429 s. Its output files were moved out of the repository.
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from fractions import Fraction  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402
from scipy.sparse import csr_matrix, vstack  # noqa: E402

import lp_multi_solution as ms  # noqa: E402
from sudoku_lp.lp_strict_dual import choose_rows, exact_solve, strict_slack_dual_robust  # noqa: E402

BOARD = "forum1106_284_minus_45"
ANCHORS = 128
WITNESSES = 10
SUPPORT_TOL = 1e-7
BUDGET = 4 * 3600
OUTPUT = step_dir(41) / "lp_lifted_support.json"
PARTIAL = OUTPUT.with_suffix(".jsonl")  # one line per analysed check, as it finishes


def interior_point(matrix, rhs, cost, time_limit=3600):
    import highspy
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("solver", "ipm")
    h.setOptionValue("run_crossover", "off")
    h.setOptionValue("time_limit", float(time_limit))
    n = matrix.shape[1]
    h.addVars(n, np.zeros(n), np.full(n, highspy.kHighsInf))
    h.changeColsCost(n, np.arange(n, dtype=np.int32), cost.astype(float))
    csr = matrix.tocsr()
    b = rhs.astype(float)
    h.addRows(csr.shape[0], b, b, csr.nnz, csr.indptr.astype(np.int32), csr.indices.astype(np.int32),
              csr.data.astype(float))
    h.run()
    return np.array(h.getSolution().col_value), h.modelStatusToString(h.getModelStatus()), h.getInfo().objective_function_value


def exact_witness(matrix, rhs, cost, column):
    """Vertex maximising z_column on the optimal face, checked exactly. Returns (ok, details)."""
    aug = vstack([matrix, csr_matrix(cost.reshape(1, -1))], format="csr")
    b = np.concatenate((rhs, [0]))
    objective = np.zeros(matrix.shape[1])
    objective[column] = -1
    result = linprog(objective, A_eq=aug, b_eq=b, method="highs-ds", options={"time_limit": 3600})
    if result.status != 0:
        return False, {"reason": f"LP status {result.status}"}
    z = result.x
    basis = np.flatnonzero(z > 1e-9)
    if column not in set(basis.tolist()):
        return False, {"reason": "column zero at the vertex", "value": float(-result.fun)}
    rows = choose_rows(aug, basis)
    values = exact_solve(aug[rows][:, basis], [Fraction(int(v)) for v in b[rows]])
    exact = dict(zip(basis.tolist(), values))
    if any(v < 0 for v in exact.values()) or exact.get(int(column), 0) <= 0:
        return False, {"reason": "exact vertex not nonnegative or column not positive"}
    for i in range(aug.shape[0]):
        start, end = aug.indptr[i], aug.indptr[i + 1]
        total = sum(Fraction(int(v)) * exact.get(int(j), 0) for j, v in zip(aug.indices[start:end], aug.data[start:end]))
        if total != int(b[i]):
            return False, {"reason": f"row {i} not satisfied exactly"}
    return True, {"value": str(exact[int(column)]), "support": len(basis)}


def analyse(model, S, checks, n, started, out, force=False):
    matrix, rhs, pairs = model
    pair_list = list(pairs)  # column n + k is pair_list[k]
    group_row = next(i for i in range(matrix.shape[0]) if rhs[i] == 1)
    g_cols = matrix[group_row].indices
    out["checks"] = []
    for index, (cost_c, beta, kind) in enumerate(checks):
        rec = {"index": index, "kind": kind}
        out["checks"].append(rec)
        if perf_counter() - started > BUDGET:
            rec["outcome"] = "not reached (budget)"
            continue
        t = perf_counter()
        cost = np.concatenate((np.array(cost_c, dtype=np.int64), np.zeros(len(pairs), dtype=np.int64)))
        shifted = cost.copy()
        shifted[g_cols] -= beta
        face = [s for s in S if int(np.dot(np.array(cost_c), s)) == beta]
        support = np.zeros(matrix.shape[1], dtype=bool)
        for s in face:
            support |= ms.lifted_support(s, pairs, n)
        rec.update(face_solutions=len(face), T=int(support.sum()))
        y, info = strict_slack_dual_robust(matrix, shifted.astype(float), support.astype(int), time_limit=3600)
        if y is not None and info["status"] == "Optimal" and info["delta"] > 1e-9:
            ok, diag = ms.face_certificate(matrix, rhs, shifted, support, y)
            if ok and not force:
                rec.update(outcome="step 39 certificate holds", seconds=perf_counter() - t)
                continue
            rec["step39_certificate"] = ok
        rec["step39_dual"] = info
        z, status, value = interior_point(matrix, rhs, shifted)
        rec.update(interior_status=status, interior_objective=value)
        positive = z > SUPPORT_TOL
        extra = np.flatnonzero(positive & ~support)
        missing = np.flatnonzero(support & ~positive)
        in_face = [set(np.flatnonzero(s).tolist()) for s in face]
        mixed = [int(j) for j in extra if j >= n and not any({pair_list[j - n][0], pair_list[j - n][1]} <= f
                                                                 for f in in_face)]
        rec.update(T_interior=int(positive.sum()), extra=len(extra), extra_candidates=int((extra < n).sum()),
                   extra_pairs=int((extra >= n).sum()), extra_mixed_pairs=len(mixed), T_not_positive=len(missing))
        witnesses = []
        for j in sorted(extra.tolist(), key=lambda j: -z[j])[:WITNESSES]:
            if perf_counter() - started > BUDGET:
                break
            ok, details = exact_witness(matrix, rhs, shifted, j)
            witnesses.append({"column": int(j), "pair": j >= n, "mixed": j in mixed, "interior_value": float(z[j]),
                              "ok": ok, **details})
        rec["witnesses"] = witnesses
        extended = (positive | support).astype(int)
        y, info = strict_slack_dual_robust(matrix, shifted.astype(float), extended, time_limit=3600)
        rec["extended_dual"] = info
        if y is not None and info["status"] == "Optimal" and info["delta"] > 1e-9:
            ok, diag = ms.face_certificate(matrix, rhs, shifted, extended.astype(bool), y)
            rec.update(extended_certificate=ok, extended_diag=diag)
        else:
            rec["extended_certificate"] = False
        rec["outcome"] = "extended certificate" if rec["extended_certificate"] else "still no certificate"
        rec["seconds"] = perf_counter() - t
        with PARTIAL.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(rec) + "\n")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--board", default=BOARD)
    parser.add_argument("--anchors", type=int, default=ANCHORS)
    parser.add_argument("--first-checks", type=int, default=None, help="smoke: only the first N checks")
    parser.add_argument("--output", default=None)
    parser.add_argument("--force-analysis", action="store_true", help="smoke: run steps 2-5 on every check")
    args = parser.parse_args()
    global PARTIAL
    target = OUTPUT if args.output is None else step_dir(41) / args.output
    PARTIAL = target.with_suffix(".jsonl")
    started = perf_counter()
    givens = dict(ms.boards())[args.board]
    out = {"board": args.board, "anchors": args.anchors}
    try:
        _, domains = ms.preprocess(givens)
        rows = ms.Rows.from_domains(domains)
        n = len(rows.candidates)
        order = ms.make_order(ms.base_points(rows), "var_low")
        record, found = ms.run_size(rows, order, args.anchors, started, out)
        out["size_record"] = record
        out["hull_seconds"] = perf_counter() - started
        if found is None:
            raise RuntimeError(f"No numerical hull at {args.anchors} anchors: {record.get('outcome')}")
        model, S, checks = found
        out["solutions"] = len(S)
        analyse(model, S, checks[:args.first_checks] if args.first_checks else checks, n, started, out,
                force=args.force_analysis)
        failing = [c for c in out["checks"] if c.get("outcome") not in ("step 39 certificate holds",)]
        out["verdict"] = {
            "H1": bool(failing) and all(c.get("extra", 0) > 0 and all(w["ok"] for w in c.get("witnesses", []))
                                        for c in failing),
            "H2": all(c.get("outcome") in ("step 39 certificate holds", "extended certificate") for c in out["checks"])}
    except Exception as error:  # recorded
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    target.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "checks"}, indent=1, default=str))
    for c in out.get("checks", []):
        print({k: c.get(k) for k in ("index", "kind", "outcome", "T", "T_interior", "extra", "extra_mixed_pairs")})


if __name__ == "__main__":
    sys.exit(main())
