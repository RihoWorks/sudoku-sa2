"""Low-variance anchors: mean versus variance, dual weights, strength curves, other boards (step 33).

Pre-registered before any result of this script was seen (step 33 of RESEARCH_LOG.md). By the
user's request no commit is made overnight; the SHA-256 of this file is recorded in
preregistration_hashes.txt before each stage is run, and the commits follow in the morning.

Background (step 32): with 128 anchors the smallest-C_ii-first ordering was sufficient on 5/5
boards and the largest-C_ii-first ordering on 0/5. The user asked whether low variance or the mean
LP weight matters: a low-variance candidate can be almost always 0, stably fractional or almost
always 1, three possibly different situations.

Base-model points as in step 32 (128 Gaussian objectives, seeds 0-127): mean mu_i, variance C_ii.
Groups: zero mu < 0.1, one mu > 0.9, mid otherwise.

Stage "meanvar" (light): per board, the mu-group counts among all candidates and among the 40
lowest-variance ones; the mu-groups of the first 128 anchors of the priority set.
Stage "duals" (light, existing proofs only):
  - full-lift strict-slack certificates of step 29 (22 boards): per-anchor dual mass
    sum |y_r| over the anchor's rows; Spearman with C_ii, mu and mu(1 - mu);
  - group-sparse rounds 0-5 on #196 (steps 30a, 31b): Spearman of t_a with C_ii;
  - sparse lookahead proofs (steps 25, 26: 9 proofs): mean C_ii percentile of the used anchors.
Stage "curve" (heavy, run alone, 10 workers): boards #219, #274, #343, #196, #218; orderings
  var_low, var_high, priority, random_0..2, and lowvar_zero / lowvar_mid / lowvar_one (that
  mu-group first, by increasing C_ii, then all others by increasing C_ii); sizes 32, 64, 96, 128.
  Per model: the blind seed-0 scouting LP (integral or not) and, as a diagnostic of strength
  only, the maximum wrong mass relative to the known solution.
Stage "generalize" (heavy, run alone after "curve"): new boards #11, #97, #101, #162, #177, #284
  (full-lift proofs) and #33, #62, #88 (sparse proofs); orderings var_low, var_high, priority,
  random_0; size 128; sufficiency (integral scouting point and wrong mass <= 1e-6) as in step 32.
H1: diagnostic wrong mass of var_low < var_high at every size on >= 4 of 5 boards.
H2: lowvar_mid has a wrong mass at 64 anchors <= both lowvar_zero and lowvar_one on >= 3 of 5
    boards (the user's suggestion that stably fractional candidates matter most).
H3: per-anchor dual mass of the full-lift certificates has a negative Spearman correlation with
    C_ii on >= 15 of 22 boards.
H4: var_low is sufficient on >= 8 of 9 new boards and var_high on <= 3 of 9.

Amendment 1 (written after the curve stage was seen, before the generalize stage was run): on the
five curve boards lowvar_mid (stably fractional candidates first) was sufficient at 96 anchors on
5/5 boards and var_low on 4/5. The generalize stage therefore also runs lowvar_mid at 96 and 128
and var_low at 96 on the nine new boards. H4 is unchanged.
H5: lowvar_mid is sufficient at 96 anchors on >= 7 of 9 new boards.
H6: lowvar_mid at 96 is sufficient on at least as many new boards as var_low at 96.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from fractions import Fraction  # noqa: E402
import json  # noqa: E402
from random import Random  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from lp_doubling import ZERO, lp, ordering, scout_cost  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, exact_feasible, integral_completion  # noqa: E402
from lp_full_sa2_check import PACKAGE_DIR  # noqa: E402
from lp_ordering_diagnostic import base_points, board_rows  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

CURVE_BOARDS = (219, 274, 343, 196, 218)
NEW_BOARDS = (11, 97, 101, 162, 177, 284, 33, 62, 88)
FULL_BOARDS = (11, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 221, 251, 257, 284, 318,
               339, 360, 371)
SIZES = (32, 64, 96, 128)
CURVE_ORDERINGS = ("var_low", "var_high", "priority", "random_0", "random_1", "random_2",
                   "lowvar_zero", "lowvar_mid", "lowvar_one")
NEW_ORDERINGS = ("var_low", "var_high", "priority", "random_0")
WORKERS = 10


def point_cache(board):
    path = artifact(f"lp_lowvar_points_{board}.npz")
    if path.exists():
        return np.load(path)["points"]
    rows, _ = board_rows(board)
    points = base_points(rows)
    np.savez_compressed(path, points=points)
    return points


def groups(mu):
    return np.where(mu < 0.1, 0, np.where(mu > 0.9, 2, 1))  # 0 zero, 1 mid, 2 one


def make_order(rows, points, name):
    size = len(rows.candidates)
    mu, var = points.mean(axis=0), points.var(axis=0)
    if name == "var_low":
        return sorted(range(size), key=lambda a: (var[a], a))
    if name == "var_high":
        return sorted(range(size), key=lambda a: (-var[a], a))
    if name == "priority":
        return ordering(rows, "priority")
    if name.startswith("random_"):
        order = list(range(size))
        Random(int(name.split("_")[1])).shuffle(order)
        return order
    target = {"lowvar_zero": 0, "lowvar_mid": 1, "lowvar_one": 2}[name]
    g = groups(mu)
    return sorted(range(size), key=lambda a: (g[a] != target, var[a], a))


def meanvar():
    report = {}
    for board in CURVE_BOARDS:
        rows, _ = board_rows(board)
        points = point_cache(board)
        mu, var = points.mean(axis=0), points.var(axis=0)
        g = groups(mu)
        low40 = np.argsort(var)[:40]
        prio = np.array(make_order(rows, points, "priority")[:128])
        count = lambda idx: {name: int((g[idx] == k).sum()) for k, name in enumerate(("zero", "mid", "one"))}  # noqa: E731
        report[str(board)] = {"all": count(np.arange(len(mu))), "lowest40": count(low40),
                              "priority128": count(prio),
                              "lowest40_mu_range": [float(mu[low40].min()), float(mu[low40].max())],
                              "spearman_var_vs_mu_one_minus_mu": float(spearmanr(var, mu * (1 - mu))[0])}
        print(board, report[str(board)], flush=True)
    artifact("lp_lowvar_meanvar.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


def duals():
    report = {"full_lift": {}, "group_sparse_196": {}, "sparse_proofs": []}
    for board in FULL_BOARDS:
        rows, _ = board_rows(board)
        points = point_cache(board)
        mu, var = points.mean(axis=0), points.var(axis=0)
        package = json.loads((PACKAGE_DIR / f"forum1106_{board}_fullstrict_certificate.json").read_text())
        keys = keys_for(rows, range(len(rows.candidates)))
        if len(package["rows"]) != len(keys) or any((k[0] is None) != (r[0] is None) for k, r in zip(keys, package["rows"])):
            raise RuntimeError(f"Row order of #{board} differs from keys_for")
        mass = np.zeros(len(rows.candidates))
        for row, value in package["dual"]:
            anchor = keys[row][0]
            if anchor is not None:
                mass[anchor] += abs(float(Fraction(value)))
        report["full_lift"][str(board)] = {"spearman_mass_var": float(spearmanr(mass, var)[0]),
                                           "spearman_mass_mu": float(spearmanr(mass, mu)[0]),
                                           "spearman_mass_mu_one_minus_mu": float(spearmanr(mass, mu * (1 - mu))[0])}
        print("full", board, {k: round(v, 3) for k, v in report["full_lift"][str(board)].items()}, flush=True)
    points = point_cache(196)
    var = points.var(axis=0)
    for name, path in [(f"round{r}", f"lp_group_sparse_dual_196_round{r}.npz") for r in range(3)] + \
                      [(f"round{r}", f"lp_group_sparse_dual_196_cont_round{r}.npz") for r in range(3, 6)]:
        if artifact(path).exists():
            t = np.load(artifact(path))["t"]
            report["group_sparse_196"][name] = {"spearman_t_var": float(spearmanr(t, var)[0]),
                                                "chosen": int((t > 1e-6).sum()),
                                                "mean_var_percentile_of_chosen": float(np.mean([(var < var[a]).mean()
                                                                                               for a in np.flatnonzero(t > 1e-6)]))}
    print("group sparse", report["group_sparse_196"], flush=True)
    proofs = json.loads(artifact("lp_portfolio_proofs.json").read_text())["proofs"] + \
        json.loads(artifact("lp_ids_proofs.json").read_text())["proofs"]
    for proof in proofs:
        rows, _ = board_rows(proof["board"])
        pts = point_cache(proof["board"])
        var = pts.var(axis=0)
        index = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
        used = [index[label] for label in proof["anchors"]]
        report["sparse_proofs"].append({"board": proof["board"], "variant": proof["variant"], "anchors": len(used),
                                        "mean_var_percentile": float(np.mean([(var < var[a]).mean() for a in used]))})
    print("sparse", report["sparse_proofs"], flush=True)
    full = report["full_lift"].values()
    report["H3_negative_on_at_least_15_of_22"] = sum(v["spearman_mass_var"] < 0 for v in full) >= 15
    artifact("lp_lowvar_duals.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


def model_job(task):
    board, name, size_k, diagnostic = task
    started = perf_counter()
    out = {"line": board, "ordering": name, "anchors": size_k}
    try:
        rows, reference = board_rows(board)
        points = point_cache(board)
        order = make_order(rows, points, name)
        size = len(rows.candidates)
        model = rows.assemble(keys_for(rows, order[:size_k]))
        point = lp(scout_cost(size, len(model[2])), model).x[:size]
        solution = integral_completion(rows, point)
        out.update(rows=model[0].shape[0], integral=solution is not None)
        if solution is not None and tuple(solution) != tuple(reference):
            raise RuntimeError("Self-found solution disagrees with the reference")
        if diagnostic or solution is not None:
            # Strength diagnostic: maximum wrong mass relative to the known solution (never used to choose).
            out["wrong_mass"] = float(-lp(exact_feasible(rows, model, reference), model).fun)
        out["sufficient"] = bool(solution is not None and out["wrong_mass"] <= ZERO)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def run_models(tasks, output):
    partial = output.with_suffix(".jsonl")
    key = lambda r: (r["line"], r["ordering"], r["anchors"])  # noqa: E731
    done, finished = resume_load(partial, key, lambda r: "error" not in r)
    results = list(done)
    todo = [t for t in tasks if (t[0], t[1], t[2]) not in finished]
    for board in {t[0] for t in todo}:
        point_cache(board)  # compute shared points once, before the workers start
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(model_job, t) for t in todo]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"#{item['line']} {item['ordering']} {item['anchors']}: "
                  f"{item.get('error') or (item['integral'], item.get('wrong_mass'), round(item['seconds']))}",
                  file=sys.stderr, flush=True)
    results = sorted(resume_latest(results, key), key=lambda r: (r["line"], r["ordering"], r["anchors"]))
    output.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("meanvar", "duals", "curve", "generalize"))
    args = parser.parse_args()
    if args.stage == "meanvar":
        meanvar()
    elif args.stage == "duals":
        duals()
    elif args.stage == "curve":
        # Largest models first so the long jobs do not end up last.
        tasks = [(b, n, k, True) for k in sorted(SIZES, reverse=True) for b in CURVE_BOARDS for n in CURVE_ORDERINGS]
        run_models(tasks, artifact("lp_lowvar_curve.json"))
    else:
        tasks = [(b, n, 128, False) for b in NEW_BOARDS for n in NEW_ORDERINGS]
        # Amendment 1 (after the curve stage, before this stage): lowvar_mid and var_low also at 96.
        tasks += [(b, "lowvar_mid", k, False) for b in NEW_BOARDS for k in (96, 128)]
        tasks += [(b, "var_low", 96, False) for b in NEW_BOARDS]
        run_models(tasks, artifact("lp_lowvar_generalize.json"))


if __name__ == "__main__":
    main()
