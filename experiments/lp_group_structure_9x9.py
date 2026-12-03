"""Step 48: what do the replacement groups of step 47 have in common? (exploratory, no SA-2 LPs)

Pre-registered before any result of this script on the sample was seen (RESEARCH_LOG.md, step 48).

Why (collaborator's proposal after step 47): finding the groups took a median of 152 SA-2 LPs and
22 minutes per 9 x 9 board, so it is not a selection method; the 380 multi-member groups of step
47 are training data. If the groups share a structure that can be read from cheap base-model data,
a later step can choose a whole group of mutually replacing anchors at once. This step only
describes; any signal found becomes a hypothesis for fresh boards.

Data: the 44 boards and the groups of step 47 (results/step47/lp_anchor_groups_9x9.json). Per
board the step 40 preprocessing, the 128 base-model points (Gaussian objectives, seeds 0-127) and
the orderings are rebuilt; the stored diagnostics must be reproduced and every stored group label
must equal the label of its rank in the rebuilt pool P (first 64 lowvar_mid anchors).
Per anchor of P: mean mu, variance C_aa over the 128 points, and the base-LP maximum of x_a
(one HiGHS IPM LP per anchor on the base model, maximize x_a). Pairwise: covariance C_ab and
correlation R_ab over the 128 points; graph distance in the candidate graph (all open candidates,
two candidates adjacent if they appear together in one base group equation: same cell, or the
same digit in one row, column or box); exact affine relation (x_a - x_b or x_a + x_b constant on
the base equations, the classes of step 40c).

Group features (groups with at least 2 members, pairs within the group):
  cov_mean, corr_mean, abs_corr_mean, neg_corr_share   (covariance; sign of the correlation)
  var_spread = std of log10(C_aa + 1e-12)             (similar stability)
  lpmax_spread = std of the base-LP maxima             (similar maximum values)
  graph_distance = mean pairwise distance, adjacent_share, relation_share   (relation graph)
  var_mean = mean log10(C_aa + 1e-12), lpmax_mean, mu_mean   (where the groups lie)
Control samples (per real group, same board, same size, 1000 draws, seed default_rng([48, line])):
  N1: random subsets of P;
  N2: random subsets of the ranks of P between the smallest and the largest rank of the group
      (the step 47 search takes groups from prefixes of the reverse order, so a group's members
      are close in lowvar_mid rank, i.e. in variance; N2 removes that artefact). Groups whose rank
      window has no other subset (window size = group size) are left out of N2 and counted.
Statistic: for each real group and feature the mid-rank percentile of the real value among its
null draws; per board the mean percentile over its groups; over the 44 boards a two-sided
Wilcoxon signed-rank test of (board mean - 0.5). 12 features x 2 nulls = 24 tests.
"Candidate signal": p < 0.05 / 24 under both N1 and N2, in the same direction. Reported also:
the median percentile over groups, the share of groups below 0.05 and above 0.95, the
distribution of pairwise graph distances in real groups and in N1, and for the single groups
(essential anchors of step 46) the percentile of var, lpmax and mu among the 64 anchors of P.
No decision rule on hypotheses: candidate signals are written as hypotheses for a new
pre-registered step on fresh boards; no signal -> the groups are not described by these cheap
features, and the next idea is needed (e.g. the dual information of the SA-2 LP).
Smoke test before the commit, outside the sample: step 34 line 1814 with the 4 groups of the
step 47 smoke test.

Usage from the repository root:
    python experiments/lp_group_structure_9x9.py [--limit N]
    python experiments/lp_group_structure_9x9.py --smoke --zip <path>/data.zip
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from collections import Counter, deque  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from itertools import combinations  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import wilcoxon  # noqa: E402

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40  # noqa: E402
from lp_anchor_minimal_9x9 import smoke_task, tasks  # noqa: E402
from lp_doubling import lp  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402

K = 64
ORDERING = "lowvar_mid"
DRAWS = 1000
WORKERS = 5
STEP47 = step_dir(47) / "lp_anchor_groups_9x9.json"
STEP47_SMOKE = step_dir(47) / "lp_anchor_groups_9x9_smoke.json"
OUTPUT = step_dir(48) / "lp_group_structure_9x9.json"
SMOKE_OUTPUT = step_dir(48) / "lp_group_structure_9x9_smoke.json"
FEATURES = ("cov_mean", "corr_mean", "abs_corr_mean", "neg_corr_share", "var_spread", "lpmax_spread",
            "graph_distance", "adjacent_share", "relation_share", "var_mean", "lpmax_mean", "mu_mean")
NULLS = ("N1", "N2")
ALPHA = 0.05 / (len(FEATURES) * len(NULLS))


def distances(groups, size, sources):
    """Breadth-first distances in the candidate graph from each source."""
    neighbours = [set() for _ in range(size)]
    for g in groups:
        for a in g:
            neighbours[a].update(g)
    for a in range(size):
        neighbours[a].discard(a)
    out = {}
    for s in sources:
        d = np.full(size, -1)
        d[s] = 0
        queue = deque([s])
        while queue:
            a = queue.popleft()
            for b in neighbours[a]:
                if d[b] < 0:
                    d[b] = d[a] + 1
                    queue.append(b)
        out[s] = d
    return out


class Board:
    """Per-anchor and pairwise data over the pool P (indices 0..63 are pool ranks)."""

    def __init__(self, rows, points, pool):
        size = len(rows.candidates)
        sub = points[:, pool]
        self.mu = sub.mean(axis=0)
        self.var = sub.var(axis=0)
        self.logvar = np.log10(self.var + 1e-12)
        self.cov = np.cov(sub, rowvar=False, bias=True)
        with np.errstate(invalid="ignore", divide="ignore"):
            sd = np.sqrt(np.diag(self.cov))
            self.corr = self.cov / np.outer(sd, sd)
        base = rows.assemble(keys_for(rows, []))
        extra = np.zeros(len(base[2]))
        self.lpmax = np.empty(len(pool))
        for i, a in enumerate(pool):
            cost = np.zeros(size)
            cost[a] = -1.0
            self.lpmax[i] = lp(np.concatenate((cost, extra)), base).x[a]
        d = distances(rows.groups, size, pool)
        self.dist = np.array([[d[a][b] for b in pool] for a in pool], dtype=float)
        self.dist[self.dist < 0] = np.nan
        member = rel.classes(rel.null_rows(rows.groups, size)[0])
        cls = [member[a][0] for a in pool]
        self.related = np.array([[cls[i] is not None and cls[i] == cls[j] for j in range(len(pool))]
                                 for i in range(len(pool))])

    def features(self, ranks):
        r = np.asarray(ranks)
        i, j = np.triu_indices(len(r), 1)
        a, b = r[i], r[j]
        corr = self.corr[a, b]
        return {"cov_mean": float(np.mean(self.cov[a, b])),
                "corr_mean": float(np.nanmean(corr)) if np.any(~np.isnan(corr)) else float("nan"),
                "abs_corr_mean": float(np.nanmean(np.abs(corr))) if np.any(~np.isnan(corr)) else float("nan"),
                "neg_corr_share": float(np.mean(corr < 0)),
                "var_spread": float(np.std(self.logvar[r])),
                "lpmax_spread": float(np.std(self.lpmax[r])),
                "graph_distance": float(np.nanmean(self.dist[a, b])),
                "adjacent_share": float(np.mean(self.dist[a, b] == 1)),
                "relation_share": float(np.mean(self.related[a, b])),
                "var_mean": float(np.mean(self.logvar[r])),
                "lpmax_mean": float(np.mean(self.lpmax[r])),
                "mu_mean": float(np.mean(self.mu[r]))}


def percentile(real, null):
    null = np.asarray([x for x in null if not np.isnan(x)])
    if np.isnan(real) or not len(null):
        return None
    return float((np.sum(null < real) + 0.5 * np.sum(null == real)) / len(null))


def job(task):
    started = perf_counter()
    out = {"source": task["source"], "line": task["line"]}
    step40.SIZES = (64, 96, 128)  # as in steps 46 and 47 (commit 9d96b32)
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
        rng = np.random.default_rng([48, task["line"]])
        multi, single = [], []
        for g in groups:
            ranks = g["ranks"]
            if len(ranks) == 1:
                a = ranks[0]
                single.append({"rank": a, **{f: percentile(v[a], np.delete(v, a)) for f, v in
                                             (("var", board.var), ("lpmax", board.lpmax), ("mu", board.mu))}})
                continue
            real = board.features(ranks)
            draws = {"N1": [rng.choice(K, len(ranks), replace=False) for _ in range(DRAWS)]}
            window = np.arange(min(ranks), max(ranks) + 1)
            draws["N2"] = ([rng.choice(window, len(ranks), replace=False) for _ in range(DRAWS)]
                           if len(window) > len(ranks) else None)
            entry = {"size": len(ranks), "window": len(window), "real": real, "percentile": {}}
            for name in NULLS:
                if draws[name] is None:
                    entry["percentile"][name] = None
                    continue
                values = [board.features(d) for d in draws[name]]
                entry["percentile"][name] = {f: percentile(real[f], [v[f] for v in values]) for f in FEATURES}
                if name == "N1":
                    entry["n1_distance_counts"] = dict(Counter(
                        str(int(x)) if not np.isnan(x) else "none"
                        for d in draws[name] for x in board.dist[tuple(zip(*combinations(sorted(d), 2)))]))
            i, j = np.triu_indices(len(ranks), 1)
            entry["distance_counts"] = dict(Counter(str(int(x)) if not np.isnan(x) else "none"
                                                    for x in board.dist[np.asarray(ranks)[i], np.asarray(ranks)[j]]))
            multi.append(entry)
        out.update(multi=multi, single=single, lpmax_range=[float(board.lpmax.min()), float(board.lpmax.max())],
                   related_pairs=int(np.triu(board.related, 1).sum()))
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
            per_group = [g["percentile"][name][f] for g in groups
                         if g["percentile"][name] is not None and g["percentile"][name][f] is not None]
            per_board = []
            for r in ok:
                values = [g["percentile"][name][f] for g in r["multi"]
                          if g["percentile"][name] is not None and g["percentile"][name][f] is not None]
                if values:
                    per_board.append(float(np.mean(values)))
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
    real_d, null_d = Counter(), Counter()
    for g in groups:
        real_d.update(g["distance_counts"])
        null_d.update(g.get("n1_distance_counts", {}))
    share = lambda c: {k: c[k] / sum(c.values()) for k in sorted(c)}  # noqa: E731
    singles = [s for r in ok for s in r["single"]]
    return {"boards": len(results), "done": len(ok),
            "errors": [(r["source"], r["line"], r["error"]) for r in results if "error" in r],
            "multi_groups": len(groups), "single_groups": len(singles),
            "n2_degenerate": sum(g["percentile"]["N2"] is None for g in groups),
            "alpha": ALPHA, "tests": tests, "candidate_signals": signals,
            "distance_share_real": share(real_d), "distance_share_n1": share(null_d),
            "single_median_percentile": {f: float(np.median([s[f] for s in singles if s[f] is not None]))
                                         if singles else None for f in ("var", "lpmax", "mu")},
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
