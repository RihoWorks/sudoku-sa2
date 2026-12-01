"""Step 40d: do two-candidate units predict how many anchors a board needs? (new boards)

Pre-registered before any result of this script was seen (step 40d of RESEARCH_LOG.md). Written
for an unattended overnight run: the SHA-256 of this file and the start time are recorded in
results/step40/preregistration_hashes.txt before the run; the git commit follows in the morning.

Origin: the user's point 4 (Kryptos K4 side study): which structural properties of a board
predict how strong a relaxation it needs? Exploratory findings of step 40c and 40c (c) (same 78
and 37 boards, not independent of each other):
  - boards with more local sum relations (two candidates left in a unit, x_a + x_b = 1) were
    proved at 64 anchors by var_low more often (Mann-Whitney p = 0.02, not pre-registered);
  - in the lowvar_mid ablation the number of kept anchors fell with the number of local sum
    relations (Spearman -0.39, p = 0.02) and with the number of orderings that proved the board at
    64 anchors (-0.48, p = 0.002); board size did not matter.
This step tests those findings on new boards.

Sample (new, fixed): step 16 Tdoku data.zip, member forum_hardest_1905_11+ (hashes as in step 40).
60 lines drawn with Random(42).sample from the lines used neither by step 34 (Random(34), 30), step
40 (Random(40), 40) nor step 40b (Random(41), 60). Same preprocessing; open boards are analysed.

Per open board (one job, 5 workers, nothing else running):
  1. 128 base points and the step 40b orderings (lp_ordering_confirm.orderings).
  2. step 40's prove() at 64 anchors only for var_low, lowvar_mid and max_low_t0 (exact
     certificate, standard-library verifier; packages in certificates/forum_sample/step40d).
  3. Pair relations of step 40c (exact null space): local sum, derived sum, difference counts.
  4. If lowvar_mid proved at 64: the greedy ablation of step 40c (c) (reverse-rank pass, check =
     uniqueness LP wrong mass <= 1e-6), and the exact proof of the final set.

Hypotheses (one-sided, p < 0.05):
  H1: over boards proved by lowvar_mid at 64, Spearman(local sum relations, kept anchors) < 0.
  H2: over the same boards, Spearman(number of the three orderings proving at 64, kept) < 0.
  H3: over all open boards, local sum relations are larger where lowvar_mid proves at 64 than
      where it does not (Mann-Whitney U).
  Descriptive: lowvar_mid vs var_low and max_low_t0 at 64 (sign tests, a third replication of
  step 40b), kept-set sizes, derived and difference relations, the same H3 split for var_low.
Decision rule: H1 and H3 -> "two-candidate units" is a confirmed predictor of the anchor need and
goes into the write-up with this sample; otherwise the step 40c observations stay exploratory.
Smoke test before the run, outside the sample: step 34 line 1814 (sample overlap with steps
34/40/40b checked: 0). var_low and lowvar_mid proved at 64, max_low_t0 not; ablation kept 24 (as
in step 40c (c)), its exact 24-anchor certificate verified; 183 s. Packages deleted.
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
from scipy.stats import mannwhitneyu, spearmanr  # noqa: E402

import lp_anchor_relations as rel  # noqa: E402
from lp_anchor_relations import step40, step40b  # noqa: E402
from lp_anchor_ablation import check  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

SAMPLE, SAMPLE_SEED = 60, 42
K = 64
PROVE = ("var_low", "lowvar_mid", "max_low_t0")
WORKERS = 5
PACKAGES = FORUM_PACKAGES / "step40d"
OUTPUT = step_dir(40) / "lp_predictor_confirm.json"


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
    fresh40b = [i for i in range(len(lines)) if i not in used34 | used40]
    used40b = set(Random(step40b.SAMPLE_SEED).sample(fresh40b, step40b.SAMPLE))
    fresh = [i for i in range(len(lines)) if i not in used34 | used40 | used40b]
    return [(i + 1, lines[i][:81]) for i in sorted(Random(SAMPLE_SEED).sample(fresh, SAMPLE))]


def ablate(rows, initial, reference):
    kept, checks = set(initial), []
    for a in reversed(initial):
        trial = [b for b in initial if b in kept and b != a]
        t = perf_counter()
        try:
            wrong, error = check(rows, trial, reference), None
        except Exception as exc:  # recorded, counts as not removable
            wrong, error = None, f"{type(exc).__name__}: {exc}"
        removed = wrong is not None and wrong <= step40.ZERO
        if removed:
            kept.discard(a)
        checks.append({"anchor_rank": initial.index(a), "wrong_mass": wrong, "removed": removed,
                       "seconds": perf_counter() - t, **({"error": error} if error else {})})
    return [a for a in initial if a in kept], checks


def job(task):
    line, givens_text = task
    started = perf_counter()
    out = {"collection": step40.COLLECTION, "line": line, "givens": givens_text}
    step40.SIZES = (K,)
    step40.PACKAGES = PACKAGES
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
        size = len(rows.candidates)
        out["candidates"] = size
        points = step40.base_points(rows)
        orders, out["diagnostics"] = step40b.orderings(points)
        null, out["rank"] = rel.null_rows(rows.groups, size)
        member = rel.classes(null)
        out["relations"], out["constants"], out["class_sizes"] = rel.relations(rows, member, points.mean(axis=0))
        out["implicit_zero_candidates"] = int(np.sum(points.max(axis=0) <= step40.ZERO))
        PACKAGES.mkdir(parents=True, exist_ok=True)
        out["orderings"] = {kind: step40.prove(rows, reference, givens_text, domains_text, orders[kind],
                                               f"{step40.COLLECTION}_{line}_step40d_{kind}") for kind in PROVE}
        out["proved64"] = {kind: out["orderings"][kind].get("proved_at") == K for kind in PROVE}
        if out["proved64"]["lowvar_mid"]:
            initial = list(orders["lowvar_mid"][:K])
            t = perf_counter()
            final, out["checks"] = ablate(rows, initial, reference)
            out["ablation_seconds"] = perf_counter() - t
            out["kept"] = len(final)
            step40.SIZES = (len(final),)
            out["ablation_exact"] = step40.prove(rows, reference, givens_text, domains_text, final,
                                                 f"{step40.COLLECTION}_{line}_step40d_ablation")
        out["outcome"] = "analysed"
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def summarise(results):
    done = [r for r in results if r.get("outcome") == "analysed"]
    abl = [r for r in done if "kept" in r]
    local = lambda r: r["relations"]["sum_local"]  # noqa: E731

    def rho(xs, ys):
        if len(xs) < 3 or len(set(xs)) < 2 or len(set(ys)) < 2:
            return {"n": len(xs), "rho": None, "p_less": 1.0}
        res = spearmanr(xs, ys, alternative="less")
        return {"n": len(xs), "rho": float(res.statistic), "p_less": float(res.pvalue)}

    def split(kind):
        yes = [local(r) for r in done if r["proved64"][kind]]
        no = [local(r) for r in done if not r["proved64"][kind]]
        p = float(mannwhitneyu(yes, no, alternative="greater").pvalue) if yes and no else 1.0
        return {"proved_n": len(yes), "not_n": len(no), "proved_mean": float(np.mean(yes)) if yes else None,
                "not_mean": float(np.mean(no)) if no else None, "p_greater": p}

    h1 = rho([local(r) for r in abl], [r["kept"] for r in abl])
    h2 = rho([sum(r["proved64"].values()) for r in abl], [r["kept"] for r in abl])
    h3 = split("lowvar_mid")
    pairs = {}
    for other in ("var_low", "max_low_t0"):
        wins = sum(r["proved64"]["lowvar_mid"] and not r["proved64"][other] for r in done)
        losses = sum(r["proved64"][other] and not r["proved64"]["lowvar_mid"] for r in done)
        pairs[f"lowvar_mid_vs_{other}"] = {"wins": wins, "losses": losses, "p_one_sided": step40b.sign_test(wins, losses)}
    return {"sampled": len(results), "analysed": len(done),
            "preprocessing": {o: sum(r.get("outcome") == o for r in results) for o in ("propagation", "conditioning")},
            "errors": [(r["line"], r["error"]) for r in results if "error" in r],
            "P64": {k: sum(r["proved64"][k] for r in done) for k in PROVE},
            "pairs": pairs, "kept_sizes": sorted(r["kept"] for r in abl),
            "ablation_exact_ok": sum(r["ablation_exact"].get("proved_at") == r["kept"] for r in abl),
            "H1_local_vs_kept": h1, "H2_orderings_vs_kept": h2, "H3_local_split_lowvar_mid": h3,
            "split_var_low": split("var_low"),
            "verdict": {"H1": h1["p_less"] < 0.05, "H2": h2["p_less"] < 0.05, "H3": h3["p_greater"] < 0.05}}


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
            log.write(f"{count}/{len(todo)} line {item['line']} {item.get('error') or item.get('outcome')} "
                      f"{item.get('proved64')} kept={item.get('kept')} {item['seconds']:.0f}s\n")
            log.flush()
    results = sorted(resume_latest(resume_load(partial, key, lambda r: True)[0], key), key=key)
    report = {**summarise(results), "results": results}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
