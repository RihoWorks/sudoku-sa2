"""Step 48c: where do the exactly constant combinations of the replacement groups come from?
(exploratory, no SA-2 LPs)

Pre-registered before any result of this script on the sample was seen (RESEARCH_LOG.md, step 48c).

Why (step 48b): 14 % of the 380 multi-member groups of step 47 support a linear combination of
their members that is exactly constant on the base equations A x = 1, against 4.3 % of random sets
of the same size. Question: are these combinations local, i.e. a whole base group equation (all
open candidates of one cell, or of one digit in one row, column or box) inside the group, or an
exact pair relation x_a +- x_b = const (step 40c), or only derived from several equations?

Data, pool, groups and base model as in steps 48 and 48b (diagnostics and group labels must be
reproduced). Per group G (members as candidate indices of the board):
  exact_dim   s - rank of the members' exact null-space rows (as step 48b).
  full        base group equations whose open candidates all lie in G.
  pairs       exact pair relations within G (same step 40c class; sum or difference).
  local_dim   rank of the indicator vectors of the full equations together with the pair vectors
              (e_a + e_b or e_a - e_b), restricted to G. These are exact constant combinations, so
              local_dim <= exact_dim (checked; a violation is an error).
  Class of a group with exact_dim > 0: "explained" if local_dim = exact_dim, "partly" if
  0 < local_dim < exact_dim, "derived" if local_dim = 0.
Shares compared with N1 and N2 (as in step 48, 1000 random sets per group, seed
default_rng([4803, line])): share with exact_dim > 0, share containing a full equation, share
with an exact pair. Per board: real share minus mean null share; two-sided Wilcoxon over boards
(descriptive). Also: the sizes of the full equations found, and whether they are cell equations
or unit-digit equations; and how often a group IS one full equation (G equals its open candidates).
No decision rule on hypotheses; a clear answer ("explained" for most groups) would suggest a
mechanism to test on fresh boards: anchoring all candidates of one equation makes each of them
replaceable by the others.
Smoke test before the commit, outside the sample: step 34 line 1814 with the 4 groups of the
step 47 smoke test.

Usage from the repository root:
    python experiments/lp_group_exact_9x9.py [--limit N]
    python experiments/lp_group_exact_9x9.py --smoke --zip <path>/data.zip
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import wilcoxon  # noqa: E402

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40  # noqa: E402
from lp_anchor_minimal_9x9 import smoke_task, tasks  # noqa: E402
from lp_group_structure_9x9 import STEP47, STEP47_SMOKE  # noqa: E402

K = 64
ORDERING = "lowvar_mid"
DRAWS = 1000
WORKERS = 5
OUTPUT = step_dir(48) / "lp_group_exact_9x9.json"
SMOKE_OUTPUT = step_dir(48) / "lp_group_exact_9x9_smoke.json"
SHARES = ("exact", "full", "pair")
NULLS = ("N1", "N2")


class Board:
    def __init__(self, rows, pool):
        size = len(rows.candidates)
        self.rows, self.pool = rows, pool
        null_rows, _ = rel.null_rows(rows.groups, size)
        columns = sorted({c for a in pool for c, _ in null_rows[a]})
        index = {c: i for i, c in enumerate(columns)}
        self.null = np.zeros((len(pool), len(columns)))
        for i, a in enumerate(pool):
            for c, v in null_rows[a]:
                self.null[i, index[c]] = float(v)
        member = rel.classes(null_rows)
        self.member = [member[a] for a in pool]
        self.groups = [frozenset(g) for g in rows.groups]

    def kind(self, group):
        cells = {self.rows.candidates[a][0] for a in group}
        return "cell" if len(cells) == 1 else "unit_digit"

    def describe(self, ranks):
        r = list(ranks)
        s = len(r)
        members = {self.pool[i]: k for k, i in enumerate(r)}
        exact = s - int(np.linalg.matrix_rank(self.null[r], tol=1e-9))
        full = [g for g in self.groups if g <= members.keys()]
        pairs = []
        for x in range(s):
            for y in range(x + 1, s):
                (cx, sx), (cy, sy) = self.member[r[x]], self.member[r[y]]
                if cx is not None and cx == cy:
                    pairs.append((x, y, 1 if sx != sy else -1))
        vectors = []
        for g in full:
            v = np.zeros(s)
            v[[members[a] for a in g]] = 1
            vectors.append(v)
        for x, y, sign in pairs:
            v = np.zeros(s)
            v[x], v[y] = 1, sign
            vectors.append(v)
        local = int(np.linalg.matrix_rank(np.array(vectors), tol=1e-9)) if vectors else 0
        if local > exact:
            raise RuntimeError("Local constant combinations exceed the exact dimension")
        return {"exact": exact, "local": local, "full": len(full), "pairs": len(pairs),
                "full_sizes": [len(g) for g in full], "full_kinds": [self.kind(g) for g in full],
                "is_equation": any(len(g) == s for g in full)}


def job(task):
    started = perf_counter()
    out = {"source": task["source"], "line": task["line"]}
    step40.SIZES = (64, 96, 128)  # as in steps 46-48b (commit 9d96b32)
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
        board = Board(rows, pool)
        rng = np.random.default_rng([4803, task["line"]])
        multi = []
        for g in groups:
            ranks = g["ranks"]
            if len(ranks) == 1:
                continue
            real = board.describe(ranks)
            entry = {"size": len(ranks), "labels": g["labels"], "real": real, "null": {}}
            window = np.arange(min(ranks), max(ranks) + 1)
            for name, source in (("N1", np.arange(K)), ("N2", window)):
                if len(source) == len(ranks):
                    entry["null"][name] = None
                    continue
                values = [board.describe(rng.choice(source, len(ranks), replace=False)) for _ in range(DRAWS)]
                entry["null"][name] = {"exact": float(np.mean([v["exact"] > 0 for v in values])),
                                       "full": float(np.mean([v["full"] > 0 for v in values])),
                                       "pair": float(np.mean([v["pairs"] > 0 for v in values]))}
            multi.append(entry)
        out["multi"] = multi
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def flag(real, share):
    return {"exact": real["exact"] > 0, "full": real["full"] > 0, "pair": real["pairs"] > 0}[share]


def summarise(results):
    ok = [r for r in results if "error" not in r]
    groups = [g for r in ok for g in r["multi"]]
    exact = [g for g in groups if g["real"]["exact"] > 0]
    classes = Counter("explained" if g["real"]["local"] == g["real"]["exact"] else
                      "partly" if g["real"]["local"] > 0 else "derived" for g in exact)
    shares = {}
    for share in SHARES:
        shares[share] = {"real": float(np.mean([flag(g["real"], share) for g in groups])) if groups else None}
        for name in NULLS:
            used = [g for g in groups if g["null"][name] is not None]
            diffs = []
            for r in ok:
                gs = [g for g in r["multi"] if g["null"][name] is not None]
                if gs:
                    diffs.append(np.mean([flag(g["real"], share) for g in gs]) -
                                 np.mean([g["null"][name][share] for g in gs]))
            diffs = np.array(diffs)
            shares[share][name] = {
                "real_share": float(np.mean([flag(g["real"], share) for g in used])) if used else None,
                "null_share": float(np.mean([g["null"][name][share] for g in used])) if used else None,
                "boards_higher": int(np.sum(diffs > 0)), "boards_lower": int(np.sum(diffs < 0)),
                "p": float(wilcoxon(diffs).pvalue) if np.any(diffs != 0) else 1.0}
    full_sizes = Counter(n for g in groups for n in g["real"]["full_sizes"])
    full_kinds = Counter(k for g in groups for k in g["real"]["full_kinds"])
    return {"boards": len(results), "done": len(ok),
            "errors": [(r["source"], r["line"], r["error"]) for r in results if "error" in r],
            "multi_groups": len(groups), "exact_groups": len(exact), "classes": dict(classes),
            "exact_dims": dict(Counter(str(g["real"]["exact"]) for g in exact)),
            "groups_equal_to_equation": sum(g["real"]["is_equation"] for g in groups),
            "full_sizes": {str(k): v for k, v in sorted(full_sizes.items())}, "full_kinds": dict(full_kinds),
            "shares": shares, "seconds_median": float(np.median([r["seconds"] for r in ok])) if ok else None}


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
        for future in as_completed([pool.submit(job, t) for t in todo]):
            results.append(future.result())
    results.sort(key=lambda r: (r["source"], r["line"]))
    report = {**summarise(results), "results": results}
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
