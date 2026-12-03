"""Step 46: smallest sufficient anchor set on 9 x 9 boards, with an upper and a lower bound.

Pre-registered before any result of this script on the sample was seen (RESEARCH_LOG.md, step 46).
Follows step 45b (16 x 16 too slow) and the open questions of step 40c (c).

Data (no new sampling): the 44 boards of step 40c (c) (steps 40 and 40b, proved by lowvar_mid with
64 anchors). Preprocessing, base points and the lowvar_mid ordering are recomputed exactly as in
lp_anchor_ablation.job and must reproduce the stored diagnostics; the reference solution comes from
completions(givens). The pool is the first 64 lowvar_mid anchors, P.

Check(S): model of S (keys_for + assemble), cost exact_feasible(reference), one LP (HiGHS IPM,
lp_doubling.lp via step40.lp); S suffices if the wrong mass -fun <= 1e-6. An LP error is recorded.

Per board (one job, 5 workers, nothing else running):
  Part A, anchor-group reweighting (step 30a, lp_group_sparse_dual.group_sparse_dual unchanged,
    HiGHS IPM with crossover, time limit 3600 s) on the model of P: round 0 w_a = 1, then
    w_a = 1 / (t_a + 1e-3); 6 rounds, stop early only when the LP gives no solution (the smoke test
    showed that round 0 keeps all 64 anchors at t_a > 1e-6, so a "stop when the set does not shrink"
    rule would end part A before any reweighting). S_r = anchors with t_a > 1e-6. Every S_r is checked; A = the smallest S_r that passes
    (P if none passes).
  Part B, ablation of A: anchors are tried for removal one by one in reverse lowvar_mid order (as in
    step 40c (c)); kept out if Check still holds. An LP error counts as "not removable".
    U = |B| is the upper bound.
  Part C, essential anchors: for every a in P, Check(P - {a}). If the wrong mass is > 1e-6, a is
    essential: every sufficient subset of P contains it (fewer anchors give a weaker relaxation).
    An LP error counts as "unknown", never as essential. L = number of essential anchors is a lower
    bound for the smallest sufficient subset of P (not of all candidates). Every essential anchor
    must be in B (consistency check, recorded).
  Final: B is proved exactly with step 40's prove() at size |B| (scout, uniqueness LP, exact dual,
    verify_and_select, package, standard-library verifier).

Comparison: K40 = the kept size of the same board in results/step40/lp_anchor_ablation.json.

Hypotheses:
  H1: U < K40 on more boards than U > K40 (exact two-sided sign test over the boards where they
      differ, p < 0.05). Direction reported.
  H2 (descriptive): L, U - L, the share of boards with U = L (minimum within P proved), sizes per
      round of part A.
  H3: every B gets a verified exact certificate.
Decision rule: H1 -> reweighting + ablation replaces plain ablation as the anchor-minimizing method on
9 x 9; not H1 -> plain ablation stays. If U = L on many boards, the next step studies what the
essential anchors have in common; if the gap is large, it looks for better lower bounds.

Smoke test before the pre-registration commit, outside the sample: step 34 line 1814, with
--smoke --zip DATA_ZIP; separate output file; its packages are deleted.

Usage from the repository root:
    python experiments/lp_anchor_minimal_9x9.py
    python experiments/lp_anchor_minimal_9x9.py --smoke --zip <path>/data.zip
"""

from sudoku_lp.paths import FORUM_PACKAGES, step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402
import zipfile  # noqa: E402

import numpy as np  # noqa: E402

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40, step40b  # noqa: E402
from lp_group_sparse_dual import group_sparse_dual  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import exact_feasible  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_strict_dual import solution_support  # noqa: E402

K = 64
ORDERING = "lowvar_mid"
ROUNDS = 6
THRESHOLD = 1e-6
GROUP_LIMIT = 3600
WORKERS = 5
PACKAGES = FORUM_PACKAGES / "step46"
OUTPUT = step_dir(46) / "lp_anchor_minimal_9x9.json"
SMOKE_OUTPUT = step_dir(46) / "lp_anchor_minimal_9x9_smoke.json"
ABLATION = step_dir(40) / "lp_anchor_ablation.json"
SMOKE_LINE = 1814


def check(rows, anchors, reference):
    """(wrong mass or None, error or None, seconds)."""
    started = perf_counter()
    try:
        model = rows.assemble(keys_for(rows, anchors))
        cost = exact_feasible(rows, model, reference)
        return float(-step40.lp(cost, model).fun), None, perf_counter() - started
    except Exception as exc:  # recorded by the caller
        return None, f"{type(exc).__name__}: {exc}", perf_counter() - started


def tasks():
    kept = {(r["source"], r["line"]): r.get("kept")
            for r in json.loads(ABLATION.read_text(encoding="utf-8"))["results"]}
    out = []
    for source, (path, _, _) in rel.SOURCES.items():
        for record in json.loads(path.read_text(encoding="utf-8"))["results"]:
            if record.get("outcome") == "compared" and record["orderings"][ORDERING].get("proved_at") == K:
                out.append({"source": source, "line": record["line"], "givens": record["givens"],
                            "diagnostics": record["diagnostics"], "k40": kept[(source, record["line"])]})
    return out


def smoke_task(archive):
    data = zipfile.ZipFile(archive).read(step40.MEMBER)
    lines = [line.strip() for line in data.decode("ascii").splitlines() if line.strip() and not line.startswith("#")]
    return {"source": "smoke_step34", "line": SMOKE_LINE, "givens": lines[SMOKE_LINE - 1][:81],
            "diagnostics": None, "k40": None}


def job(task):
    started = perf_counter()
    out = {"source": task["source"], "line": task["line"], "k40": task["k40"]}
    # prove() below narrows step40.SIZES in this worker; step 40's diagnostics need all three sizes
    # (the same bug and fix as step 40c (c), commit 39c2c11; found in the first step 46 run).
    step40.SIZES = (64, 96, 128)
    try:
        domains = rel.domains_for(task["givens"])
        rows = step40.Rows.from_domains(domains)
        size = len(rows.candidates)
        points = step40.base_points(rows)
        # the smoke board uses step 40b's orderings, as the smoke test of step 40d did
        orders, diagnostics = rel.SOURCES.get(task["source"], rel.SOURCES["step40b"])[1](points)
        if task["diagnostics"] is not None:
            out["reproduced"] = json.loads(json.dumps(diagnostics)) == task["diagnostics"]
            if not out["reproduced"]:
                raise RuntimeError("Stored diagnostics not reproduced")
        found = step40.completions(step40.decode(task["givens"]), limit=2)
        if len(found) != 1:
            raise RuntimeError("Puzzle does not have exactly one completion")
        reference = tuple(found[0])
        pool = list(orders[ORDERING][:K])
        rank = {a: i for i, a in enumerate(pool)}
        label = lambda a: step40.candidate_label(*rows.candidates[a])  # noqa: E731
        out["start_wrong_mass"], error, _ = check(rows, pool, reference)
        if error or out["start_wrong_mass"] > step40.ZERO:
            raise RuntimeError(f"The 64-anchor pool does not pass the check ({error})")

        # Part A
        t = perf_counter()
        keys = keys_for(rows, pool)
        model = rows.assemble(keys)
        cost = exact_feasible(rows, model, reference)
        support = solution_support(cost, model[2], size)
        weights = np.ones(size)
        best, rounds = list(pool), []
        for index in range(ROUNDS):
            t1 = perf_counter()
            try:
                _, values, status = group_sparse_dual(model[0], cost, support, keys, size, weights, GROUP_LIMIT)
            except Exception as exc:  # recorded, stops part A
                values, status = None, f"{type(exc).__name__}: {exc}"
            record = {"round": index, "status": status, "lp_seconds": perf_counter() - t1}
            if values is None or status != "Optimal":
                rounds.append(record)
                break
            chosen = sorted((a for a in pool if values[a] > THRESHOLD), key=rank.get)
            wrong, error, seconds = check(rows, chosen, reference)
            record.update(size=len(chosen), wrong_mass=wrong, check_seconds=seconds,
                          passed=wrong is not None and wrong <= step40.ZERO,
                          outside_pool=int(sum(values[a] > THRESHOLD for a in range(size) if a not in rank)),
                          **({"error": error} if error else {}))
            rounds.append(record)
            if record["passed"] and len(chosen) < len(best):
                best = chosen
            weights = 1.0 / (values + 1e-3)
        out["part_a"] = {"rounds": rounds, "size": len(best), "seconds": perf_counter() - t}

        # Part B
        t = perf_counter()
        kept, checks = list(best), []
        for a in sorted(best, key=rank.get, reverse=True):
            trial = [b for b in kept if b != a]
            wrong, error, seconds = check(rows, trial, reference)
            removed = wrong is not None and wrong <= step40.ZERO
            if removed:
                kept = trial
            checks.append({"anchor_rank": rank[a], "wrong_mass": wrong, "removed": removed, "seconds": seconds,
                           **({"error": error} if error else {})})
        out["part_b"] = {"start": len(best), "size": len(kept), "checks": checks, "seconds": perf_counter() - t,
                         "labels": [label(a) for a in kept]}

        # Part C
        t = perf_counter()
        essential, unknown, checks = [], [], []
        for a in pool:
            wrong, error, seconds = check(rows, [b for b in pool if b != a], reference)
            if wrong is None:
                unknown.append(a)
            elif wrong > step40.ZERO:
                essential.append(a)
            checks.append({"anchor_rank": rank[a], "wrong_mass": wrong, "seconds": seconds,
                           **({"error": error} if error else {})})
        out["part_c"] = {"essential": len(essential), "unknown": len(unknown), "checks": checks,
                         "seconds": perf_counter() - t, "labels": [label(a) for a in essential],
                         "essential_in_b": set(essential) <= set(kept)}
        out["upper"], out["lower"] = len(kept), len(essential)

        # Final certificate
        step40.SIZES = (len(kept),)
        step40.PACKAGES = PACKAGES
        PACKAGES.mkdir(parents=True, exist_ok=True)
        domains_text = ["".join(str(d + 1) for d in sorted(domain)) for domain in domains]
        out["exact"] = step40.prove(rows, reference, task["givens"], domains_text, kept,
                                    f"{step40.COLLECTION}_{task['line']}_step46_minimal")
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def summarise(results):
    ok = [r for r in results if "error" not in r]
    smaller = sum(r["upper"] < r["k40"] for r in ok if r["k40"] is not None)
    larger = sum(r["upper"] > r["k40"] for r in ok if r["k40"] is not None)
    n = smaller + larger
    p_two = min(1.0, 2 * min(step40b.sign_test(smaller, larger), step40b.sign_test(larger, smaller))) if n else 1.0
    exact = [r["exact"].get("proved_at") == r["upper"] for r in ok]

    def median(values):
        return float(np.median(values)) if values else None

    return {"boards": len(results), "done": len(ok),
            "errors": [(r["source"], r["line"], r["error"]) for r in results if "error" in r],
            "part_a_median": median([r["part_a"]["size"] for r in ok]),
            "part_a_rounds_status": sorted({x["status"] for r in ok for x in r["part_a"]["rounds"]}),
            "upper_median": median([r["upper"] for r in ok]), "k40_median": median([r["k40"] for r in ok
                                                                                       if r["k40"] is not None]),
            "lower_median": median([r["lower"] for r in ok]), "gap_median": median([r["upper"] - r["lower"] for r in ok]),
            "gap_zero_boards": sum(r["upper"] == r["lower"] for r in ok),
            "essential_not_in_b": sum(not r["part_c"]["essential_in_b"] for r in ok),
            "unknown_checks": sum(r["part_c"]["unknown"] for r in ok),
            "H1": {"smaller": smaller, "larger": larger, "equal": len(ok) - n, "p_two_sided": p_two,
                   "confirmed": p_two < 0.05 and smaller > larger},
            "H3": bool(exact) and all(exact) and len(ok) == len(results)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="step 34 line 1814 only, separate output")
    parser.add_argument("--zip", help="Tdoku data.zip of step 16 (only for --smoke)")
    args = parser.parse_args()
    output = SMOKE_OUTPUT if args.smoke else OUTPUT
    output.parent.mkdir(parents=True, exist_ok=True)
    todo_all = [smoke_task(args.zip)] if args.smoke else tasks()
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
            log.write(f"{count}/{len(todo)} {item['source']} line {item['line']} "
                      f"{item.get('error') or ('A ' + str(item['part_a']['size']) + ' U ' + str(item['upper']) + ' L ' + str(item['lower']) + ' K40 ' + str(item['k40']))} "
                      f"{item['seconds']:.0f}s\n")
            log.flush()
    results = sorted(resume_latest(resume_load(partial, key, lambda r: True)[0], key), key=key)
    report = {**summarise(results), "results": results}
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
