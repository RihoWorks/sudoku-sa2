"""Step 48b: partial correlation, Mahalanobis distance and joint (whole-group) structure of the step 47
replacement groups (exploratory, no SA-2 LPs).

Pre-registered before any result of this script on the sample was seen (RESEARCH_LOG.md, step 48b).

Why (collaborator, after step 48): the pairwise absolute correlation separates real groups from
random ones only weakly (median 0.13 in real groups). (1) Does a regularized partial correlation,
which removes the linear influence of the other candidates, give a stronger signal? (2) Is the
group similar in a multivariate feature space (Mahalanobis distance; not the same thing as the
partial correlation although both use an inverse covariance)? (3) Does the group property appear
only jointly: eigenvalues of the group covariance, effective dimension, variance of the sum, and
above all an (almost) constant linear combination of the members, which pairwise correlation
may not show. Partial correlation is not read as a causal link.

Data, pool, groups, base points, null samples N1 and N2 and the statistic exactly as in step 48
(lp_group_structure_9x9.py): stored diagnostics and group labels must be reproduced; per real
group 1000 random sets of the same size (N1 from the 64 anchors of P, N2 from the group's rank
window), seed default_rng([4802, line]); mid-rank percentile per group; mean per board; two-sided
Wilcoxon signed-rank over the 44 boards. "Candidate signal": p < 0.05 / 18 under both nulls, same
direction.

Features of a group G (s members, X = the 128 x s block of base points):
  abs_corr_mean          mean |Pearson correlation| over pairs (step 48, the reference).
  partial_pool_abs_mean  mean |partial correlation| over pairs; precision matrix of the
                         Ledoit-Wolf shrunk correlation matrix of the 64 anchors of P.
  partial_all_abs_mean   the same with the precision of all open candidates of the board (the base
                         points satisfy A x = 1 and there are only 128 of them, so the sample
                         covariance is singular; the shrinkage makes it invertible).
  mahalanobis_mean       mean pairwise Mahalanobis distance between members in a per-candidate
                         feature space (mu, log10 variance, share of points <= 1e-6, maximum over
                         the points, degree in the candidate graph, open candidates in its cell);
                         covariance of these features over all open candidates (pseudo-inverse).
  eig_min_ratio          smallest eigenvalue of cov(X) / trace.
  exact_dim              number of independent linear combinations of the members that are exactly
                         constant on the base equations (s - rank of the members' exact null-space
                         rows, step 40c algebra).
  near_min_ratio         the smallest eigenvalue after the exact ones ((exact_dim + 1)-th smallest)
                         / trace: an almost, but not structurally, constant combination.
  eff_dim_ratio          participation ratio (sum lambda)^2 / sum lambda^2, divided by s.
  sum_var_ratio          Var(sum of members) / sum of Var(member) (< 1: members compensate).
Descriptive: medians of the real values, the share of real groups (and of N1 draws) with
exact_dim > 0, and the members' weights in the most stable combination of a few examples.
No hypothesis decision: candidate signals become hypotheses for fresh boards.
Smoke test before the commit, outside the sample: step 34 line 1814 with the 4 groups of the
step 47 smoke test.

Usage from the repository root:
    python experiments/lp_group_joint_9x9.py [--limit N]
    python experiments/lp_group_joint_9x9.py --smoke --zip <path>/data.zip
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
from scipy.stats import wilcoxon  # noqa: E402

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40  # noqa: E402
from lp_anchor_minimal_9x9 import smoke_task, tasks  # noqa: E402
from lp_group_structure_9x9 import STEP47, STEP47_SMOKE, percentile  # noqa: E402

K = 64
ORDERING = "lowvar_mid"
DRAWS = 1000
WORKERS = 5
OUTPUT = step_dir(48) / "lp_group_joint_9x9.json"
SMOKE_OUTPUT = step_dir(48) / "lp_group_joint_9x9_smoke.json"
FEATURES = ("abs_corr_mean", "partial_pool_abs_mean", "partial_all_abs_mean", "mahalanobis_mean",
            "eig_min_ratio", "exact_dim", "near_min_ratio", "eff_dim_ratio", "sum_var_ratio")
NULLS = ("N1", "N2")
ALPHA = 0.05 / (len(FEATURES) * len(NULLS))


def ledoit_wolf_partial(points):
    """Partial correlations from the Ledoit-Wolf shrunk correlation matrix (target: identity)."""
    sd = points.std(axis=0)
    x = (points - points.mean(axis=0)) / np.where(sd > 0, sd, 1.0)
    n, p = x.shape
    s = x.T @ x / n
    mu = np.trace(s) / p
    delta = np.sum((s - mu * np.eye(p)) ** 2)
    beta = min(sum(np.sum((np.outer(row, row) - s) ** 2) for row in x) / n ** 2, delta)
    shrink = beta / delta if delta > 0 else 1.0
    precision = np.linalg.inv(shrink * mu * np.eye(p) + (1 - shrink) * s)
    d = np.sqrt(np.diag(precision))
    partial = -precision / np.outer(d, d)
    np.fill_diagonal(partial, 1.0)
    return partial, float(shrink)


class Board:
    def __init__(self, rows, points, pool):
        size = len(rows.candidates)
        self.points = points[:, pool]
        self.cov = np.cov(self.points, rowvar=False, bias=True)
        sd = np.sqrt(np.diag(self.cov))
        self.corr = self.cov / np.outer(sd, sd)
        self.partial_pool, self.shrink_pool = ledoit_wolf_partial(self.points)
        partial_all, self.shrink_all = ledoit_wolf_partial(points)
        self.partial_all = partial_all[np.ix_(pool, pool)]
        degree = np.zeros(size)
        neighbours = [set() for _ in range(size)]
        for g in rows.groups:
            for a in g:
                neighbours[a].update(g)
        degree = np.array([len(n) - 1 for n in neighbours], dtype=float)
        cell_size = np.array([sum(1 for c in rows.candidates if c[0] == rows.candidates[a][0]) for a in range(size)],
                             dtype=float)
        feats = np.column_stack((points.mean(axis=0), np.log10(points.var(axis=0) + 1e-12),
                                 (points <= step40.ZERO).mean(axis=0), points.max(axis=0), degree, cell_size))
        inv = np.linalg.pinv(np.cov(feats, rowvar=False))
        f = feats[pool]
        diff = f[:, None, :] - f[None, :, :]
        self.mahalanobis = np.sqrt(np.maximum(np.einsum("ijk,kl,ijl->ij", diff, inv, diff), 0))
        null_rows, _ = rel.null_rows(rows.groups, size)
        columns = sorted({c for a in pool for c, _ in null_rows[a]})
        index = {c: i for i, c in enumerate(columns)}
        self.null = np.zeros((len(pool), len(columns)))
        for i, a in enumerate(pool):
            for c, v in null_rows[a]:
                self.null[i, index[c]] = float(v)

    def features(self, ranks, weights=False):
        r = np.asarray(ranks)
        s = len(r)
        i, j = np.triu_indices(s, 1)
        a, b = r[i], r[j]
        c = self.cov[np.ix_(r, r)]
        lam, vec = np.linalg.eigh(c)
        lam = np.maximum(lam, 0)
        trace = lam.sum()
        exact = s - int(np.linalg.matrix_rank(self.null[r], tol=1e-9))
        out = {"abs_corr_mean": float(np.mean(np.abs(self.corr[a, b]))),
               "partial_pool_abs_mean": float(np.mean(np.abs(self.partial_pool[a, b]))),
               "partial_all_abs_mean": float(np.mean(np.abs(self.partial_all[a, b]))),
               "mahalanobis_mean": float(np.mean(self.mahalanobis[a, b])),
               "eig_min_ratio": float(lam[0] / trace),
               "exact_dim": exact,
               "near_min_ratio": float(lam[min(exact, s - 1)] / trace),
               "eff_dim_ratio": float(trace ** 2 / np.sum(lam ** 2) / s),
               "sum_var_ratio": float(c.sum() / np.trace(c))}
        if weights:
            w = vec[:, min(exact, s - 1)]
            out["stable_weights"] = [float(x) for x in w / np.abs(w).max()]
        return out


def job(task):
    started = perf_counter()
    out = {"source": task["source"], "line": task["line"]}
    step40.SIZES = (64, 96, 128)  # as in steps 46-48 (commit 9d96b32)
    try:
        domains = rel.domains_for(task["givens"])
        rows = step40.Rows.from_domains(domains)
        points = step40.base_points(rows)
        orders, diagnostics = rel.SOURCES.get(task["source"], rel.SOURCES["step40b"])[1](points)
        if task["diagnostics"] is not None and json.loads(json.dumps(diagnostics)) != task["diagnostics"]:
            raise RuntimeError("Stored diagnostics not reproduced")
        pool = list(orders[ORDERING][:K])
        labels = [step40.candidate_label(*rows.candidates[a]) for a in pool]
        groups = task["step47"]["groups"]
        for g in groups:
            if [labels[i] for i in g["ranks"]] != g["labels"]:
                raise RuntimeError("Stored group labels not reproduced")
        board = Board(rows, points, pool)
        rng = np.random.default_rng([4802, task["line"]])
        multi = []
        for g in groups:
            ranks = g["ranks"]
            if len(ranks) == 1:
                continue
            real = board.features(ranks, weights=True)
            draws = {"N1": [rng.choice(K, len(ranks), replace=False) for _ in range(DRAWS)]}
            window = np.arange(min(ranks), max(ranks) + 1)
            draws["N2"] = ([rng.choice(window, len(ranks), replace=False) for _ in range(DRAWS)]
                           if len(window) > len(ranks) else None)
            entry = {"size": len(ranks), "labels": g["labels"], "real": real, "percentile": {}}
            for name in NULLS:
                if draws[name] is None:
                    entry["percentile"][name] = None
                    continue
                values = [board.features(d) for d in draws[name]]
                entry["percentile"][name] = {f: percentile(real[f], [v[f] for v in values]) for f in FEATURES}
                if name == "N1":
                    entry["n1_exact_share"] = float(np.mean([v["exact_dim"] > 0 for v in values]))
            multi.append(entry)
        out.update(multi=multi, shrink_pool=board.shrink_pool, shrink_all=board.shrink_all)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def summarise(results):
    ok = [r for r in results if "error" not in r]
    groups = [g for r in ok for g in r["multi"]]
    tests = {}
    for name in NULLS:
        tests[name] = {}
        for f in FEATURES:
            pick = lambda g: (g["percentile"][name] or {}).get(f)  # noqa: E731
            per_group = [pick(g) for g in groups if pick(g) is not None]
            per_board = [float(np.mean(v)) for v in
                         ([pick(g) for g in r["multi"] if pick(g) is not None] for r in ok) if v]
            diffs = np.array(per_board) - 0.5
            p = float(wilcoxon(diffs).pvalue) if np.any(diffs != 0) else 1.0
            tests[name][f] = {"groups": len(per_group), "boards": len(per_board),
                              "median_group_percentile": float(np.median(per_group)) if per_group else None,
                              "share_below_0.05": float(np.mean(np.array(per_group) < 0.05)) if per_group else None,
                              "share_above_0.95": float(np.mean(np.array(per_group) > 0.95)) if per_group else None,
                              "median_board_mean": float(np.median(per_board)) if per_board else None,
                              "boards_above_0.5": int(np.sum(diffs > 0)), "p": p}
    signals = [f for f in FEATURES
               if all(tests[n][f]["p"] < ALPHA for n in NULLS)
               and len({np.sign(tests[n][f]["median_board_mean"] - 0.5) for n in NULLS}) == 1]
    return {"boards": len(results), "done": len(ok),
            "errors": [(r["source"], r["line"], r["error"]) for r in results if "error" in r],
            "multi_groups": len(groups), "alpha": ALPHA, "tests": tests, "candidate_signals": signals,
            "real_medians": {f: float(np.median([g["real"][f] for g in groups])) for f in FEATURES} if groups else {},
            "exact_share_real": float(np.mean([g["real"]["exact_dim"] > 0 for g in groups])) if groups else None,
            "exact_share_n1_mean": float(np.mean([g["n1_exact_share"] for g in groups])) if groups else None,
            "shrink_median": {"pool": float(np.median([r["shrink_pool"] for r in ok])),
                              "all": float(np.median([r["shrink_all"] for r in ok]))} if ok else None,
            "seconds_median": float(np.median([r["seconds"] for r in ok])) if ok else None}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--smoke", action="store_true", help="step 34 line 1814 only (step 47 smoke), separate output")
    parser.add_argument("--zip", help="Tdoku data.zip of step 16 (only for --smoke)")
    args = parser.parse_args()
    if args.smoke:
        todo = [{**smoke_task(args.zip),
                 "step47": json.loads(STEP47_SMOKE.read_text(encoding="utf-8"))["results"][0]}]
    else:
        stored = {(r["source"], r["line"]): r for r in json.loads(STEP47.read_text(encoding="utf-8"))["results"]}
        todo = [{**t, "step47": stored[(t["source"], t["line"])]} for t in tasks()]
    if args.limit:
        todo = todo[:args.limit]
    output = SMOKE_OUTPUT if args.smoke else OUTPUT
    output.parent.mkdir(parents=True, exist_ok=True)
    results = []
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for count, future in enumerate(as_completed([pool.submit(job, t) for t in todo]), 1):
            item = future.result()
            results.append(item)
            print(f"{count}/{len(todo)} {item['source']} line {item['line']} "
                  f"{item.get('error') or str(len(item['multi'])) + ' groups'} {item['seconds']:.0f}s", flush=True)
    results.sort(key=lambda r: (r["source"], r["line"]))
    report = {**summarise(results), "results": results}
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("results", "tests")}, indent=1))
    for name in NULLS:
        for f in FEATURES:
            t = report["tests"][name][f]
            print(name, f, t["median_board_mean"], t["boards_above_0.5"], f"{t['p']:.2g}")


if __name__ == "__main__":
    sys.exit(main())
