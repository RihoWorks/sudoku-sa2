"""Step 47: a lower bound from disjoint replacement groups of anchors (9 x 9, the 44 boards of step 46).

Pre-registered before any result of this script on the sample was seen (RESEARCH_LOG.md, step 47).

Why: in step 46 the single-removal lower bound L was 0 on 24 of 44 boards, and the failed checks of
step 46 give only L + 1 (a small failing set F only says "S has an anchor outside F", and almost any
anchor is outside F). A strong rule needs a large failing set: if P - G fails for a small group G,
every sufficient S within P contains an anchor of G (user's example: A and B replace each other, so
neither is essential, but one of them is needed). Disjoint such groups give a lower bound without
any integer programming: |S| >= number of groups.

Pool P = the first 64 lowvar_mid anchors, rebuilt as in step 46 (stored diagnostics must match).
Check(S) as in step 46 (uniqueness LP, HiGHS IPM). Monotonicity: S within T, S sufficient -> T
sufficient. A set FAILS only if its wrong mass is > 1e-4 (robust margin); a wrong mass in
(1e-6, 1e-4] or an LP error counts as "not shown to fail" (recorded). A group is only recorded
from a set that was shown to fail, so the bound stays valid.

Per board (one job, 5 workers, nothing else running):
  Groups start with the essential anchors of step 46 part C (singletons; wrong mass > 1e-4 there,
  else re-checked here). R = P minus all grouped anchors, in reverse lowvar_mid order.
  Repeat:
    1. Check(P - R). If it does not fail, stop.
    2. Shortest failing prefix: binary search for the smallest k with P - {r_1..r_k} failing.
    3. Shrink: for each g of the prefix except r_k, in order, drop g if P - (G - {g}) still fails.
    4. Record G (and the wrong mass that showed P - G fails); R = R - G.
  LB = number of groups (numerical lower bound; the groups and the wrong masses that showed each
  failure are stored, so a certified bound can be built afterwards, step 47b). Consistency: every group must meet the step 46 set B (|B| = U); a miss
  would contradict monotonicity or the numerics and is recorded.

Hypotheses:
  H1: the median of LB - L over the boards is >= 5 (groups add real information to step 46).
  H2: the median gap U - LB is <= 13 (half of the step 46 median gap 26.5).
  H3: on every board every group meets B (0 contradictions).
  Descriptive: LB, U - LB, boards with LB = U (minimum within P shown numerically), group sizes,
  whether the anchors of a group share a cell, a row, a column or a box, LP counts and times,
  number of checks in the unclear band (1e-6, 1e-4].
Decision rule: H1 and H2 -> group removal is the lower-bound method of the anchor-minimization
work and the next step studies group structure; H1 without H2 -> the lower bound needs another
idea; not H1 -> groups of replacement are not the reason for the weak bound.
Scope: LB holds only within the pool P (every removal is from the whole P, never from an
already reduced set); a bound over all candidates would need the full-lift LP for every group.
LB is numerical. A certified lower bound needs exact witnesses (a rational point of the model of
P - G with A x = b, x >= 0 and positive wrong mass); the smoke test showed that rationalizing the LP
point does not give one (a vertex with about 3,900 distinct nonzero values), so this is step 47b.
Smoke test before the commit, outside the sample: step 34 line 1814 (the step 46 smoke board).

Usage from the repository root:
    python experiments/lp_anchor_groups_9x9.py [--limit N]
    python experiments/lp_anchor_groups_9x9.py --smoke --zip <path>/data.zip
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

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40  # noqa: E402
from lp_anchor_minimal_9x9 import SMOKE_OUTPUT as STEP46_SMOKE, check, smoke_task, tasks  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

K = 64
ORDERING = "lowvar_mid"
FAIL = 1e-4
WORKERS = 5
STEP46 = step_dir(46) / "lp_anchor_minimal_9x9.json"
OUTPUT = step_dir(47) / "lp_anchor_groups_9x9.json"
SMOKE_OUTPUT = step_dir(47) / "lp_anchor_groups_9x9_smoke.json"


def job(task):
    started = perf_counter()
    out = {"source": task["source"], "line": task["line"]}
    step40.SIZES = (64, 96, 128)  # as in step 46 (commit 9d96b32)
    lps = {"count": 0, "seconds": 0.0, "unclear": 0, "errors": 0}
    try:
        domains = rel.domains_for(task["givens"])
        rows = step40.Rows.from_domains(domains)
        points = step40.base_points(rows)
        # the smoke board uses step 40b's orderings, as in step 46
        orders, diagnostics = rel.SOURCES.get(task["source"], rel.SOURCES["step40b"])[1](points)
        if task["diagnostics"] is not None and json.loads(json.dumps(diagnostics)) != task["diagnostics"]:
            raise RuntimeError("Stored diagnostics not reproduced")
        found = step40.completions(step40.decode(task["givens"]), limit=2)
        if len(found) != 1:
            raise RuntimeError("Puzzle does not have exactly one completion")
        reference = tuple(found[0])
        pool = list(orders[ORDERING][:K])
        label = lambda a: step40.candidate_label(*rows.candidates[a])  # noqa: E731
        labels = [label(a) for a in pool]
        before = task["step46"]
        b_ranks = {labels.index(x) for x in before["part_b"]["labels"]}  # ValueError if B is not within P

        def fails(removed):
            """(True if P - removed is shown to fail, wrong mass)."""
            wrong, error, seconds = check(rows, [a for i, a in enumerate(pool) if i not in removed], reference)
            lps["count"] += 1
            lps["seconds"] += seconds
            lps["errors"] += error is not None
            lps["unclear"] += wrong is not None and step40.ZERO < wrong <= FAIL
            return wrong is not None and wrong > FAIL, wrong

        groups = []
        for c in before["part_c"]["checks"]:
            if c["wrong_mass"] is not None and c["wrong_mass"] > step40.ZERO:
                wrong = c["wrong_mass"]
                if wrong <= FAIL:
                    shown, wrong = fails({c["anchor_rank"]})
                    if not shown:
                        continue
                groups.append({"ranks": [c["anchor_rank"]], "wrong_mass": wrong, "source": "step46"})
        grouped = {i for g in groups for i in g["ranks"]}
        rest = [i for i in reversed(range(K)) if i not in grouped]
        while rest:
            shown, _ = fails(set(rest))
            if not shown:
                break
            low, high = 1, len(rest)  # P - rest[:high] fails
            while low < high:
                mid = (low + high) // 2
                if fails(set(rest[:mid]))[0]:
                    high = mid
                else:
                    low = mid + 1
            group = rest[:high]
            wrong = fails(set(group))[1]  # the set the group is recorded from
            for g in list(group[:-1]):
                trial = [x for x in group if x != g]
                shown, value = fails(set(trial))
                if shown:
                    group, wrong = trial, value
            if not wrong > FAIL:  # cannot happen by construction; recorded if it does
                raise RuntimeError("Group not shown to fail")
            groups.append({"ranks": group, "wrong_mass": wrong, "source": "search"})
            rest = [i for i in rest if i not in group]
        for g in groups:
            g["labels"] = [labels[i] for i in g["ranks"]]
            cells = [divmod(rows.candidates[pool[i]][0], 9) for i in g["ranks"]]
            g["same"] = {"cell": len({c for c in cells}) == 1, "row": len({r for r, _ in cells}) == 1,
                         "column": len({c for _, c in cells}) == 1,
                         "box": len({(r // 3, c // 3) for r, c in cells}) == 1}
            g["meets_b"] = bool(set(g["ranks"]) & b_ranks)
        out.update(groups=groups, lb=len(groups), upper=before["upper"], lower=before["lower"],
                   contradictions=sum(not g["meets_b"] for g in groups))
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["lps"] = lps
    out["seconds"] = perf_counter() - started
    return out


def summarise(results):
    ok = [r for r in results if "error" not in r]

    def median(values):
        return float(np.median(values)) if values else None

    sizes = [len(g["ranks"]) for r in ok for g in r["groups"] if g["source"] == "search"]
    searched = [g for r in ok for g in r["groups"] if g["source"] == "search" and len(g["ranks"]) > 1]
    gain = median([r["lb"] - r["lower"] for r in ok])
    gap = median([r["upper"] - r["lb"] for r in ok])
    return {"boards": len(results), "done": len(ok),
            "errors": [(r["source"], r["line"], r["error"]) for r in results if "error" in r],
            "lb_median": median([r["lb"] for r in ok]),
 "lb_minus_l_median": gain, "gap_median": gap,
            "lb_equals_u": [(r["line"], r["lb"]) for r in ok if r["lb"] == r["upper"]],
            "group_size_counts": {str(s): sizes.count(s) for s in sorted(set(sizes))},
            "multi_groups_sharing": {k: sum(g["same"][k] for g in searched) for k in ("cell", "row", "column", "box")},
            "multi_groups": len(searched),
            "contradictions": sum(r["contradictions"] for r in ok),
            "lp_count_median": median([r["lps"]["count"] for r in ok]),
            "unclear_checks": sum(r["lps"]["unclear"] for r in ok), "lp_errors": sum(r["lps"]["errors"] for r in ok),
            "verdict": {"H1": gain is not None and gain >= 5, "H2": gap is not None and gap <= 13,
                        "H3": len(ok) == len(results) and all(r["contradictions"] == 0 for r in ok)}}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--smoke", action="store_true", help="step 34 line 1814 only (step 46 smoke), separate output")
    parser.add_argument("--zip", help="Tdoku data.zip of step 16 (only for --smoke)")
    args = parser.parse_args()
    if args.smoke:
        todo_all = [{**smoke_task(args.zip),
                     "step46": json.loads(STEP46_SMOKE.read_text(encoding="utf-8"))["results"][0]}]
    else:
        stored = {(r["source"], r["line"]): r for r in json.loads(STEP46.read_text(encoding="utf-8"))["results"]}
        todo_all = [{**t, "step46": stored[(t["source"], t["line"])]} for t in tasks()]
    if args.limit:
        todo_all = todo_all[:args.limit]
    output = SMOKE_OUTPUT if args.smoke else OUTPUT
    output.parent.mkdir(parents=True, exist_ok=True)
    partial = output.with_suffix(".jsonl")
    progress = output.with_name(output.stem + "_progress.log")
    key = lambda r: (r["source"], r["line"])  # noqa: E731
    _, finished = resume_load(partial, key, lambda r: "error" not in r)
    todo = [t for t in todo_all if (t["source"], t["line"]) not in finished]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        for count, future in enumerate(as_completed([pool.submit(job, t) for t in todo]), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            summary = item.get("error") or f"LB {item['lb']} L {item['lower']} U {item['upper']}"
            log.write(f"{count}/{len(todo)} {item['source']} line {item['line']} {summary} "
                      f"LPs {item['lps']['count']} {item['seconds']:.0f}s\n")
            log.flush()
    results = sorted(resume_latest(resume_load(partial, key, lambda r: True)[0], key), key=key)
    report = {**summarise(results), "results": results}
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
