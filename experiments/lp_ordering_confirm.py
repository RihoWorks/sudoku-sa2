"""Step 40b: confirmatory test of the step 40 finding at 64 anchors.

Pre-registered before any result of this script was seen (step 40b of RESEARCH_LOG.md).

Step 40's pre-registered metric (proved at <= 96 anchors) hit a ceiling. Its secondary metric
(proved at 64) suggested that ranking candidates by their maximum over the 128 base-model points
(max_low) or by lowvar_mid beats the variance ranking var_low (20/30 vs 13/30 boards, paired 8
wins / 1 loss each). max_low had many tied scores (median 172 of ~222), so part of it was the
shared random tie-break. This test checks the finding on a new sample with 64 anchors as the
primary metric and with several tie-breaks.

Sample (new, fixed): the step 16 Tdoku data.zip, member forum_hardest_1905_11+ (hashes as in
step 40). 60 puzzle lines drawn with Random(41).sample from the lines used neither by step 34
(Random(34), 30 lines) nor by step 40 (Random(40), 40 lines). Same preprocessing; open puzzles
enter the comparison.

Per open puzzle (one job, 5 workers, nothing else running): the 128 base-model points of steps
33-40, then these orderings (ascending score):
  var_low          C_ii, ties by permutation default_rng(1000)
  lowvar_mid       mu in [0.1, 0.9] first, then C_ii, ties by default_rng(1000)
  max_low_t0..t2   max_i over the points, ties by default_rng(1000), (1001), (1002)
  max_var          max_i, ties by C_ii, then default_rng(1000)
  random_0         default_rng(0).permutation (sanity reference)
For each ordering the step 40 test (prove() of lp_ordering_compare.py, unchanged) at 64 and 96
anchors; the exact certificate is verified by the standard-library verifier.

Primary metric: P64 = proved with 64 anchors. Paired comparisons on the open puzzles use the
exact one-sided sign test on discordant pairs (puzzles where exactly one ordering proves at 64).
  H1: max_low_t0 beats var_low (sign test p < 0.05).
  H2: lowvar_mid beats var_low (p < 0.05).
  H3: each of max_low_t0, _t1, _t2 beats var_low (p < 0.05 for all three), i.e. the advantage
      does not depend on the tie-break.
  H4: max_var beats var_low (p < 0.05).
  max_low_t0 vs lowvar_mid, P96 and times are descriptive; random_0 should stay low.
Smoke test before this commit, outside the sample: step 40 line 3890 with all seven orderings.
It reproduced step 40 on that board (var_low 96; lowvar_mid and max_low 64) and showed that the
max_low tie-breaks barely change the first 64 anchors there (Jaccard t0/t1 0.94; no candidate
has max <= 1e-6, so the 181 ties sit at higher values). Its packages were deleted.
Decision rule: if H1 and H3 hold, the pipeline's default ordering becomes max_low (with the
variance as tie-break if H4 also holds); otherwise var_low / lowvar_mid stay.
"""

from sudoku_lp.paths import FORUM_PACKAGES, step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
from math import comb  # noqa: E402
from pathlib import Path  # noqa: E402
from random import Random  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402
import zipfile  # noqa: E402

import numpy as np  # noqa: E402

import lp_ordering_compare as step40  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

# Reuse step 40's prove() unchanged, with this step's sizes and package folder. These module
# attributes are set at import time, so the worker processes see them too.
step40.SIZES = (64, 96)
step40.PACKAGES = FORUM_PACKAGES / "step40b"

SAMPLE, SAMPLE_SEED = 60, 41
ORDERINGS = ("var_low", "lowvar_mid", "max_low_t0", "max_low_t1", "max_low_t2", "max_var", "random_0")
WORKERS = 5
OUTPUT = step_dir(40) / "lp_ordering_confirm.json"


def sample_lines(archive_path):
    raw = Path(archive_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != step40.ZIP_SHA256:
        raise RuntimeError("data.zip differs from the pre-registered file")
    data = zipfile.ZipFile(archive_path).read(step40.MEMBER)
    if hashlib.sha256(data).hexdigest() != step40.MEMBER_SHA256:
        raise RuntimeError(f"{step40.MEMBER} differs from the pre-registered file")
    lines = [line.strip() for line in data.decode("ascii").splitlines() if line.strip() and not line.startswith("#")]
    used34 = set(Random(step40.STEP34_SEED).sample(range(len(lines)), step40.STEP34_SAMPLE))
    fresh40 = [i for i in range(len(lines)) if i not in used34]
    used40 = set(Random(step40.SAMPLE_SEED).sample(fresh40, step40.SAMPLE))
    fresh = [i for i in range(len(lines)) if i not in used34 | used40]
    return [(i + 1, lines[i][:81]) for i in sorted(Random(SAMPLE_SEED).sample(fresh, SAMPLE))]


def rank(seed, size):
    out = np.empty(size, dtype=int)
    out[np.random.default_rng(seed).permutation(size)] = np.arange(size)
    return out


def orderings(points):
    size = points.shape[1]
    mu, var, top = points.mean(axis=0), points.var(axis=0), points.max(axis=0)
    t = {s: rank(1000 + s, size) for s in range(3)}
    mid = (mu >= 0.1) & (mu <= 0.9)
    orders = {"var_low": sorted(range(size), key=lambda a: (var[a], t[0][a])),
              "lowvar_mid": sorted(range(size), key=lambda a: (not mid[a], var[a], t[0][a])),
              "max_var": sorted(range(size), key=lambda a: (top[a], var[a], t[0][a])),
              "random_0": [int(a) for a in np.random.default_rng(0).permutation(size)]}
    for s in range(3):
        orders[f"max_low_t{s}"] = sorted(range(size), key=lambda a, r=t[s]: (top[a], r[a]))
    k = 64
    diagnostics = {"ties": {"var_low": int(size - len(np.unique(var))), "max_low": int(size - len(np.unique(top)))},
                   "max_zero": int(np.sum(top <= step40.ZERO)),
                   "jaccard64_with_var_low": {n: len(set(o[:k]) & set(orders["var_low"][:k])) /
                                              len(set(o[:k]) | set(orders["var_low"][:k]))
                                              for n, o in orders.items() if n != "var_low"},
                   "jaccard64_max_low_t0_t1": len(set(orders["max_low_t0"][:k]) & set(orders["max_low_t1"][:k])) /
                   len(set(orders["max_low_t0"][:k]) | set(orders["max_low_t1"][:k]))}
    return {n: orders[n] for n in ORDERINGS}, diagnostics


def job(task):
    line, givens_text = task
    started = perf_counter()
    out = {"collection": step40.COLLECTION, "line": line, "givens": givens_text}
    try:
        givens = step40.decode(givens_text)
        found = step40.completions(givens, limit=2)
        if len(found) != 1:
            raise RuntimeError("Puzzle does not have exactly one completion")
        reference = tuple(found[0])
        clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
        strong = step40.stronger_domains(step40.propagate(clues, units=step40.UNITS, peers=step40.PEERS,
                                                          digits=step40.DIGITS), use_matching=True)
        out["open_after_propagation"] = sum(len(d) > 1 for d in strong)
        if out["open_after_propagation"] == 0:
            return {**out, "outcome": "propagation", "seconds": perf_counter() - started}
        domains, _ = step40.project_by_conditioning(strong)
        out["open_after_conditioning"] = sum(len(d) > 1 for d in domains)
        if out["open_after_conditioning"] == 0:
            return {**out, "outcome": "conditioning", "seconds": perf_counter() - started}
        domains_text = ["".join(str(d + 1) for d in sorted(domain)) for domain in domains]
        rows = step40.Rows.from_domains(domains)
        out["candidates"] = len(rows.candidates)
        t = perf_counter()
        points = step40.base_points(rows)
        out["points_seconds"] = perf_counter() - t
        orders, out["diagnostics"] = orderings(points)
        step40.PACKAGES.mkdir(parents=True, exist_ok=True)
        out["orderings"] = {kind: step40.prove(rows, reference, givens_text, domains_text, order,
                                               f"{step40.COLLECTION}_{line}_step40b_{kind}")
                            for kind, order in orders.items()}
        out["outcome"] = "compared"
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def sign_test(wins, losses):
    """One-sided exact sign test: P(X >= wins) for X ~ Bin(wins + losses, 1/2)."""
    n = wins + losses
    return sum(comb(n, i) for i in range(wins, n + 1)) / 2 ** n if n else 1.0


def summarise(results):
    compared = [r for r in results if r.get("outcome") == "compared"]

    def p(r, kind, k):
        at = r["orderings"][kind].get("proved_at")
        return at is not None and at <= k

    table = {kind: {"P64": sum(p(r, kind, 64) for r in compared), "P96": sum(p(r, kind, 96) for r in compared),
                    "errors": sum("error" in r["orderings"][kind] for r in compared),
                    "median_seconds": float(np.median([r["orderings"][kind]["seconds"] for r in compared]))
                    if compared else None} for kind in ORDERINGS}
    pairs = {}
    for a, b in [("max_low_t0", "var_low"), ("lowvar_mid", "var_low"), ("max_low_t1", "var_low"),
                 ("max_low_t2", "var_low"), ("max_var", "var_low"), ("max_low_t0", "lowvar_mid")]:
        wins = sum(p(r, a, 64) and not p(r, b, 64) for r in compared)
        losses = sum(p(r, b, 64) and not p(r, a, 64) for r in compared)
        pairs[f"{a}_vs_{b}"] = {"wins": wins, "losses": losses, "p_one_sided": sign_test(wins, losses)}
    sig = lambda name: pairs[name]["p_one_sided"] < 0.05  # noqa: E731
    verdict = {"H1": sig("max_low_t0_vs_var_low"), "H2": sig("lowvar_mid_vs_var_low"),
               "H3": all(sig(f"max_low_t{s}_vs_var_low") for s in range(3)), "H4": sig("max_var_vs_var_low")}
    return {"sampled": len(results), "compared": len(compared),
            "preprocessing": {o: sum(r.get("outcome") == o for r in results) for o in ("propagation", "conditioning")},
            "errors": [r["line"] for r in results if "error" in r], "table": table, "pairs": pairs, "verdict": verdict}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, help="Tdoku data.zip of step 16")
    args = parser.parse_args()
    tasks = sample_lines(args.zip)
    partial = OUTPUT.with_suffix(".jsonl")
    progress = OUTPUT.with_name(OUTPUT.stem + "_progress.log")
    key = lambda r: r["line"]  # noqa: E731
    _, finished = resume_load(partial, key, lambda r: "error" not in r)
    todo = [t for t in tasks if t[0] not in finished]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        for count, future in enumerate(as_completed([pool.submit(job, t) for t in todo]), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            proved = {k: v.get("proved_at") for k, v in item.get("orderings", {}).items()}
            log.write(f"{count}/{len(todo)} line {item['line']} {item.get('error') or item.get('outcome')} "
                      f"{proved} {item['seconds']:.0f}s\n")
            log.flush()
    results = sorted(resume_latest(resume_load(partial, key, lambda r: True)[0], key), key=key)
    report = {**summarise(results), "results": results}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
