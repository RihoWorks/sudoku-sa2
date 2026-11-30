"""Step 40: which per-candidate signal makes a good SA-2 anchor ordering?

Pre-registered before any result of this script was seen (step 40 of RESEARCH_LOG.md).

Question (user's plan after the literature check): the var_low rule ranks candidates by their
variance C_ii over 128 Gaussian-objective optima of the base model. Step 33 found that low
variance mostly means "almost always 0". Is the variance ranking itself what helps, or would the
mean, the maximum, the frequency of zeros, or the fractionality of one LP point (the classic
choice for partial RLT, Sherali and Lee 1996) do as well at the same anchor budget?

Sample (new, fixed): Tdoku data.zip of step 16 (SHA-256 9be0601c...), member
  data/puzzles5_forum_hardest_1905_11+ (56236eaf...). 40 puzzle lines drawn with
  Random(40).sample from the lines not drawn by step 34 (Random(34).sample(range(n), 30)).
  Each puzzle: unique completion check, strong propagation, step 6 conditioning (as step 34).
  Puzzles that stay open enter the comparison; the others are reported.

Per open puzzle, one job (5 workers, nothing else running):
  1. 128 LP points of the base model, Gaussian objectives with seeds 0-127 (as steps 33-34).
  2. Orderings, all ascending in the score, ties broken by one shared random permutation
     (numpy default_rng(1000)) so that no ordering inherits the cell order:
       var_low            C_ii (variance over the 128 points)
       mean_low           mu_i (mean)
       max_low            max_i (largest value over the points)
       zero_frequency     -(share of points with x_i <= 1e-6)
       lowvar_mid         mu_i in [0.1, 0.9] first, then C_ii (step 33)
       fractional_single  |x_i - 0.5| at the seed-0 point only (most fractional first)
       random_0..2        numpy default_rng(s).permutation, s = 0, 1, 2
  3. For each ordering, models of its first 64, 96 and 128 anchors (equal budgets; no
     all-candidate stage). At each size the step 34 test: seed-0 scouting LP; if integral, the
     uniqueness LP; wrong mass <= 1e-6 -> exact dual (rationalised, else strict-slack with
     escalating box), verify_and_select, package and the standard-library verifier. The first
     size with a verified package is the ordering's proof size; none -> "not proved <= 128".
     Every LP: HiGHS IPM with crossover, 3600 s limit. Ordering time excludes the 128 points.
  4. Diagnostics: Jaccard overlap of each ordering's first-k set with var_low's, k = 64, 96,
     128; number of tied scores; Spearman correlations of the scores with C_ii.

Primary metric: P96 = number of open puzzles proved at <= 96 anchors. Secondary: P64, P128,
median ordering time. Hypotheses:
  H1 (variance beats mean):          P96(var_low) >= P96(mean_low) + 3.
  H2 (variance beats zero counting): P96(var_low) >= P96(zero_frequency) + 3.
  H3 (many points beat one point):   P96(var_low) >= P96(fractional_single) + 5.
  H4 (signal beats chance):          P96(var_low) >= max_s P96(random_s) + 5.
  max_low and lowvar_mid are reported descriptively.
Smoke test before this commit, outside the sample: step 34 line 1814 with var_low and
fractional_single only (both proved, at 64 and 96 anchors); its packages were deleted and it is
not part of the results. It also showed large score ties for zero_frequency (131 of the
candidates) and fractional_single (208), which the shared random tie-break resolves.
Decision rule: if H1 and H2 both fail, the simpler signal (mean or zero frequency) is enough and
the write-up should say "near-zero candidates", not "low variance".
"""

from sudoku_lp.paths import FORUM_PACKAGES, step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
from random import Random  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402
import zipfile  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

from sudoku_lp.analyze_adaptive_structure import verify_and_select  # noqa: E402
from sudoku_lp.export_adaptive_certificate import export  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_benchmark_external import exact_zero_dual  # noqa: E402
from lp_doubling import ZERO, lp, scout_cost  # noqa: E402
from sudoku_lp.lp_experiment import propagate  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS, candidate_label, completions  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible, integral_completion  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode, stronger_domains  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_strict_dual import exact_certificate, solution_support, strict_slack_dual_robust  # noqa: E402
from verifier.verify_adaptive_certificate import verify  # noqa: E402

ZIP_SHA256 = "9be0601c721ac4e702e3fe097576f025fcb99b216aabfe9dbea37cac43e6bc4f"
MEMBER = "data/puzzles5_forum_hardest_1905_11+"
MEMBER_SHA256 = "56236eaf6c7445ea244db3423ec44a102349dbedf6e457af0fcdd3d07cf39996"
COLLECTION = "forum_hardest_1905_11+"
SAMPLE, SAMPLE_SEED, STEP34_SEED, STEP34_SAMPLE = 40, 40, 34, 30
POINTS = 128
SIZES = (64, 96, 128)
TIE_SEED = 1000
ORDERINGS = ("var_low", "mean_low", "max_low", "zero_frequency", "lowvar_mid", "fractional_single",
             "random_0", "random_1", "random_2")
WORKERS = 5
PACKAGES = FORUM_PACKAGES / "step40"
OUTPUT = step_dir(40) / "lp_ordering_compare.json"


def sample_lines(archive_path):
    raw = Path(archive_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != ZIP_SHA256:
        raise RuntimeError("data.zip differs from the pre-registered file")
    data = zipfile.ZipFile(archive_path).read(MEMBER)
    if hashlib.sha256(data).hexdigest() != MEMBER_SHA256:
        raise RuntimeError(f"{MEMBER} differs from the pre-registered file")
    lines = [line.strip() for line in data.decode("ascii").splitlines() if line.strip() and not line.startswith("#")]
    used = set(Random(STEP34_SEED).sample(range(len(lines)), STEP34_SAMPLE))
    fresh = [i for i in range(len(lines)) if i not in used]
    return [(i + 1, lines[i][:81]) for i in sorted(Random(SAMPLE_SEED).sample(fresh, SAMPLE))]


def base_points(rows):
    size = len(rows.candidates)
    base = rows.assemble(keys_for(rows, []))
    return np.array([lp(np.concatenate((np.random.default_rng(s).standard_normal(size), np.zeros(len(base[2])))),
                        base).x[:size] for s in range(POINTS)])


def orderings(points):
    size = points.shape[1]
    mu, var, top = points.mean(axis=0), points.var(axis=0), points.max(axis=0)
    zero = (points <= ZERO).mean(axis=0)
    tie = np.empty(size, dtype=int)
    tie[np.random.default_rng(TIE_SEED).permutation(size)] = np.arange(size)
    scores = {"var_low": var, "mean_low": mu, "max_low": top, "zero_frequency": -zero,
              "fractional_single": np.abs(points[0] - 0.5)}
    orders = {name: sorted(range(size), key=lambda a, s=score: (s[a], tie[a])) for name, score in scores.items()}
    mid = (mu >= 0.1) & (mu <= 0.9)
    orders["lowvar_mid"] = sorted(range(size), key=lambda a: (not mid[a], var[a], tie[a]))
    for s in range(3):
        orders[f"random_{s}"] = [int(a) for a in np.random.default_rng(s).permutation(size)]
    diagnostics = {"ties": {name: int(size - len(np.unique(score))) for name, score in scores.items()},
                   "spearman_with_var": {name: float(spearmanr(score, var)[0]) for name, score in scores.items()
                                         if name != "var_low"},
                   "jaccard_with_var_low": {name: {k: len(set(o[:k]) & set(orders["var_low"][:k])) /
                                                   len(set(o[:k]) | set(orders["var_low"][:k]))
                                                   for k in SIZES if k < size}
                                            for name, o in orders.items() if name != "var_low"}}
    return {name: orders[name] for name in ORDERINGS}, diagnostics


def prove(rows, reference, givens, domains_text, order, name):
    """Doubling over SIZES for one ordering; returns a record, never raises."""
    started = perf_counter()
    out = {"stages": [], "lp_calls": 0}
    size = len(rows.candidates)
    try:
        for k in SIZES:
            if k >= size:
                break
            t = perf_counter()
            keys = keys_for(rows, order[:k])
            model = rows.assemble(keys)
            point = lp(scout_cost(size, len(model[2])), model).x[:size]
            out["lp_calls"] += 1
            solution = integral_completion(rows, point)
            stage = {"anchors": k, "rows": model[0].shape[0], "columns": model[0].shape[1],
                     "integral": solution is not None}
            if solution is not None:
                if tuple(solution) != tuple(reference):
                    raise RuntimeError("Self-found solution disagrees with the reference")
                cost = exact_feasible(rows, model, solution)
                result = lp(cost, model)
                out["lp_calls"] += 1
                stage["wrong_mass"] = float(-result.fun)
                if stage["wrong_mass"] <= ZERO:
                    stage["lp_seconds"] = perf_counter() - t
                    t = perf_counter()
                    certificate, method = exact_zero_dual(result.eqlin.marginals, model[0], model[1], cost), "rationalized"
                    if certificate is None:
                        support = solution_support(cost, model[2], size)
                        y, info = strict_slack_dual_robust(model[0], cost, support, time_limit=3600)
                        out["lp_calls"] += 1
                        stage["strict_slack"] = info
                        if y is not None and info["status"] == "Optimal" and info["delta"] > 1e-9:
                            certificate, _ = exact_certificate(model[0], cost, support, y)
                            method = "strict_slack"
                    if certificate is not None:
                        verify_and_select(rows, keys, certificate, solution)
                        labels = [candidate_label(*rows.candidates[a]) for a in order[:k]]
                        source = {"givens": givens, "lift": {"domains_after_certified_zeros": domains_text}}
                        stem = f"{name}_{k}"
                        export(source, labels, "".join(str(d + 1) for d in reference), certificate, folder=PACKAGES,
                               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
                               base_name=f"{stem}_base_matrix.mtx")
                        verify(PACKAGES / f"{stem}_certificate.json")
                        stage["package"] = f"step40/{stem}_certificate.json"
                    stage.update(certificate_seconds=perf_counter() - t, exact=certificate is not None, method=method)
                    out["stages"].append(stage)
                    if certificate is not None:
                        out["proved_at"] = k
                        break
                    continue
            stage["lp_seconds"] = perf_counter() - t
            out["stages"].append(stage)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def job(task):
    line, givens_text = task
    started = perf_counter()
    out = {"collection": COLLECTION, "line": line, "givens": givens_text}
    try:
        givens = decode(givens_text)
        found = completions(givens, limit=2)
        if len(found) != 1:
            raise RuntimeError("Puzzle does not have exactly one completion")
        reference = tuple(found[0])
        clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
        strong = stronger_domains(propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS), use_matching=True)
        out["open_after_propagation"] = sum(len(d) > 1 for d in strong)
        if out["open_after_propagation"] == 0:
            return {**out, "outcome": "propagation", "seconds": perf_counter() - started}
        domains, _ = project_by_conditioning(strong)
        out["open_after_conditioning"] = sum(len(d) > 1 for d in domains)
        if out["open_after_conditioning"] == 0:
            return {**out, "outcome": "conditioning", "seconds": perf_counter() - started}
        domains_text = ["".join(str(d + 1) for d in sorted(domain)) for domain in domains]
        rows = Rows.from_domains(domains)
        out["candidates"] = len(rows.candidates)
        t = perf_counter()
        points = base_points(rows)
        out["points_seconds"] = perf_counter() - t
        orders, out["diagnostics"] = orderings(points)
        PACKAGES.mkdir(parents=True, exist_ok=True)
        out["orderings"] = {kind: prove(rows, reference, givens_text, domains_text, order,
                                        f"{COLLECTION}_{line}_step40_{kind}")
                            for kind, order in orders.items()}
        out["outcome"] = "compared"
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def summarise(results):
    compared = [r for r in results if r.get("outcome") == "compared"]
    table = {}
    for kind in ORDERINGS:
        runs = [r["orderings"][kind] for r in compared]
        proved = [x.get("proved_at") for x in runs]
        table[kind] = {f"P{k}": sum(1 for p in proved if p is not None and p <= k) for k in SIZES}
        table[kind]["errors"] = sum("error" in x for x in runs)
        table[kind]["median_seconds"] = float(np.median([x["seconds"] for x in runs])) if runs else None
    p96 = {kind: table[kind]["P96"] for kind in ORDERINGS}
    verdict = {"H1": p96["var_low"] >= p96["mean_low"] + 3,
               "H2": p96["var_low"] >= p96["zero_frequency"] + 3,
               "H3": p96["var_low"] >= p96["fractional_single"] + 5,
               "H4": p96["var_low"] >= max(p96[f"random_{s}"] for s in range(3)) + 5}
    return {"sampled": len(results), "compared": len(compared),
            "preprocessing": {o: sum(r.get("outcome") == o for r in results) for o in ("propagation", "conditioning")},
            "errors": [r["line"] for r in results if "error" in r], "table": table, "verdict": verdict}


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
