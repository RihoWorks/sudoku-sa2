"""Step 40c (c): how many of the 64 lowvar_mid anchors does a proof actually need?

Pre-registered before any result of this script was seen (RESEARCH_LOG.md, step 40c (c)).

Idea (user, from a Kryptos K2 side study, where a fourth anchor was algebraically derivable from
the other three): are some SA-2 anchors redundant given the others, and are those the anchors tied
to another anchor by a pair relation of the base equations (x_a + x_b = 1 or x_a = x_b, step 40c)?
Step 40c found that var_low spends more anchors on such pairs than max_low, yet boards it proves
carry more of them, not fewer; whether the paired anchors are needed or redundant was left open.

Data (no new sampling): every board of step 40 and step 40b that lowvar_mid (now the default
ordering) proved with 64 anchors (20 + 24 = 44 boards). Preprocessing, base points and the
lowvar_mid ordering are recomputed with the code of those steps and must reproduce the stored
diagnostics (as in step 40c); the reference solution comes from completions(givens).

Greedy ablation per board (one job, 5 workers, nothing else running):
  S = the first 64 lowvar_mid anchors. Check(S): model of S (keys_for + assemble), cost
  exact_feasible(reference), one LP (HiGHS IPM, lp_doubling.lp); S suffices if the wrong mass
  -fun <= 1e-6 (the step 34-40 test; zero wrong mass means the LP polytope is the single
  reference point). Check(S) must hold at the start (else the board is reported and skipped).
  Removal order: reverse ordering rank (the 64th anchor first, the 1st last). For each anchor a
  in that order: if Check(S - {a}) holds, S = S - {a}. One pass. The final S is minimal with
  respect to single removals in this pass order only (not a minimum).
  The final S is then proved exactly with step 40's prove() unchanged (scout, uniqueness LP,
  exact dual, verify_and_select, package, standard-library verifier) at size |S|.
  An LP error during a check counts as "not removable" and is recorded.

Pair relations: the classes of step 40c (lp_anchor_relations.null_rows / classes). An anchor of
the initial 64 is "paired" if another anchor of the initial 64 is in its class, else "unpaired".

Hypotheses:
  H1 (redundancy exists): the median number of removed anchors over the boards is >= 8.
  H1b (added after the smoke test, which removed 40): the median final set has <= 32 anchors.
  H2 (pairs and redundancy): over boards that have both paired and unpaired anchors and where
      the two removal rates differ, the removal rate of paired anchors differs from that of
      unpaired anchors (exact two-sided sign test, p < 0.05); the direction is reported.
  H3 (exact): every final set gets a verified exact certificate.
  Descriptive: sizes of the final sets; for pairs inside the initial 64, how often both, one or
  none of the two partners were removed; mean C_ii, mean mu and ordering rank of removed vs kept
  anchors; time per check.
  The kept anchors lean to the front of the ordering by construction (reverse-rank pass order);
  the rank comparison is reported only as a check of that.
Smoke test before this commit, outside the sample: step 34 line 1814 (lowvar_mid of step 40's
code). Start wrong mass 5e-11; 40 of 64 anchors removed, 24 kept; all 4 paired couples inside
the 64 removed entirely; exact certificate of the 24-anchor set verified (5604 x 5219 LP);
median check 2.2 s, 172 s for the board. Its packages are deleted; not part of the results.
Decision rule: H1 -> the anchor budget has slack and step 41/42 should look at what the kept
set has in common (group anchors). H2 with paired anchors removed more often -> the K2 picture
(one partner derivable) holds and a dedup ordering is worth a pre-registered test; H2 with
paired anchors kept more often -> paired anchors carry the proof (case split on a pair).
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

import numpy as np  # noqa: E402

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40, step40b  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import exact_feasible  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

K = 64
ORDERING = "lowvar_mid"
WORKERS = 5
PACKAGES = FORUM_PACKAGES / "step40c"
OUTPUT = step_dir(40) / "lp_anchor_ablation.json"


def check(rows, anchors, solution):
    model = rows.assemble(keys_for(rows, anchors))
    cost = exact_feasible(rows, model, solution)
    return float(-step40.lp(cost, model).fun)


def tasks():
    out = []
    for source, (path, _, _) in rel.SOURCES.items():
        for record in json.loads(path.read_text(encoding="utf-8"))["results"]:
            if record.get("outcome") == "compared" and record["orderings"][ORDERING].get("proved_at") == K:
                out.append((source, record))
    return out


def job(task):
    source, record = task
    started = perf_counter()
    out = {"source": source, "line": record["line"]}
    # prove() below narrows step40.SIZES in this worker; step 40's diagnostics need all three sizes.
    step40.SIZES = (64, 96, 128)
    try:
        domains = rel.domains_for(record["givens"])
        rows = step40.Rows.from_domains(domains)
        size = len(rows.candidates)
        points = step40.base_points(rows)
        orders, diagnostics = rel.SOURCES[source][1](points)
        out["reproduced"] = json.loads(json.dumps(diagnostics)) == record["diagnostics"]
        if not out["reproduced"]:
            raise RuntimeError("Stored diagnostics not reproduced")
        found = step40.completions(step40.decode(record["givens"]), limit=2)
        if len(found) != 1:
            raise RuntimeError("Puzzle does not have exactly one completion")
        reference = tuple(found[0])
        initial = list(orders[ORDERING][:K])
        member = rel.classes(rel.null_rows(rows.groups, size)[0])
        cls = [member[a][0] for a in initial]
        paired = [cls.count(c) > 1 for c in cls]
        t = perf_counter()
        start = check(rows, initial, reference)
        out["start_wrong_mass"] = start
        if start > step40.ZERO:
            raise RuntimeError("The 64-anchor set does not pass the check")
        kept, checks = set(initial), []
        for a in reversed(initial):
            trial = [b for b in initial if b in kept and b != a]
            t1 = perf_counter()
            try:
                wrong = check(rows, trial, reference)
                error = None
            except Exception as exc:  # recorded, counts as not removable
                wrong, error = None, f"{type(exc).__name__}: {exc}"
            removed = wrong is not None and wrong <= step40.ZERO
            if removed:
                kept.discard(a)
            checks.append({"anchor_rank": initial.index(a), "wrong_mass": wrong, "removed": removed,
                           "seconds": perf_counter() - t1, **({"error": error} if error else {})})
        out["ablation_seconds"] = perf_counter() - t
        out["checks"] = checks
        final = [a for a in initial if a in kept]
        out["kept"], out["removed"] = len(final), K - len(final)
        mu, var = points.mean(axis=0), points.var(axis=0)
        out["anchors"] = [{"rank": i, "label": step40.candidate_label(*rows.candidates[a]), "class": cls[i],
                           "paired": paired[i], "removed": a not in kept, "mu": float(mu[a]), "var": float(var[a])}
                          for i, a in enumerate(initial)]
        step40.SIZES = (len(final),)
        step40.PACKAGES = PACKAGES
        PACKAGES.mkdir(parents=True, exist_ok=True)
        domains_text = ["".join(str(d + 1) for d in sorted(domain)) for domain in domains]
        out["exact"] = step40.prove(rows, reference, record["givens"], domains_text, final,
                                    f"{step40.COLLECTION}_{record['line']}_step40c_ablation")
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def summarise(results):
    ok = [r for r in results if "error" not in r]
    removed = [r["removed"] for r in ok]
    wins = losses = 0
    pair_outcomes = {"both_removed": 0, "one_removed": 0, "none_removed": 0}
    rates = []
    for r in ok:
        p = [x for x in r["anchors"] if x["paired"]]
        u = [x for x in r["anchors"] if not x["paired"]]
        if p and u:
            rp = sum(x["removed"] for x in p) / len(p)
            ru = sum(x["removed"] for x in u) / len(u)
            rates.append((rp, ru))
            wins += rp > ru
            losses += rp < ru
        by = {}
        for x in p:
            by.setdefault(x["class"], []).append(x["removed"])
        for flags in by.values():
            for i in range(len(flags)):
                for j in range(i + 1, len(flags)):
                    s = flags[i] + flags[j]
                    pair_outcomes[("none_removed", "one_removed", "both_removed")[s]] += 1
    n = wins + losses
    p_two = min(1.0, 2 * min(step40b.sign_test(wins, losses), step40b.sign_test(losses, wins))) if n else 1.0
    exact = [r["exact"].get("proved_at") == r["kept"] for r in ok]

    def mean(key, flag):
        vals = [x[key] for r in ok for x in r["anchors"] if x["removed"] == flag]
        return float(np.mean(vals)) if vals else None

    seconds = [c["seconds"] for r in ok for c in r["checks"]]
    return {"boards": len(results), "done": len(ok), "errors": [(r["source"], r["line"], r["error"])
                                                                   for r in results if "error" in r],
            "removed_median": float(np.median(removed)) if removed else None,
            "removed_min_max": [min(removed), max(removed)] if removed else None,
            "kept_sizes": sorted(r["kept"] for r in ok),
            "H2_pairs": {"boards": len(rates), "paired_higher": wins, "paired_lower": losses, "p_two_sided": p_two,
                         "mean_rate_paired": float(np.mean([a for a, _ in rates])) if rates else None,
                         "mean_rate_unpaired": float(np.mean([b for _, b in rates])) if rates else None},
            "pair_outcomes": pair_outcomes,
            "removed_vs_kept": {k: {"removed": mean(k, True), "kept": mean(k, False)} for k in ("var", "mu", "rank")},
            "check_errors": sum("error" in c for r in ok for c in r["checks"]),
            "check_seconds_median": float(np.median(seconds)) if seconds else None,
            "verdict": {"H1": bool(removed) and float(np.median(removed)) >= 8, "H2": p_two < 0.05,
                        "H1b": bool(removed) and float(np.median([r["kept"] for r in ok])) <= 32,
                        "H3": bool(exact) and all(exact) and len(ok) == len(results)}}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=None, help="only the first N boards (smoke)")
    args = parser.parse_args()
    todo_all = tasks()[:args.limit] if args.limit else tasks()
    partial = OUTPUT.with_suffix(".jsonl")
    progress = OUTPUT.with_name(OUTPUT.stem + "_progress.log")
    key = lambda r: (r["source"], r["line"])  # noqa: E731
    _, finished = resume_load(partial, key, lambda r: "error" not in r)
    todo = [t for t in todo_all if (t[0], t[1]["line"]) not in finished]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        for count, future in enumerate(as_completed([pool.submit(job, t) for t in todo]), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            log.write(f"{count}/{len(todo)} {item['source']} line {item['line']} "
                      f"{item.get('error') or ('kept ' + str(item['kept']))} {item['seconds']:.0f}s\n")
            log.flush()
    results = sorted(resume_latest(resume_load(partial, key, lambda r: True)[0], key), key=key)
    report = {**summarise(results), "results": results}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
