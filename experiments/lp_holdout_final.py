"""Final hold-out run: the claims of docs/FINAL_CLAIMS.md on the locked hold-out sample.

Pre-registered: the claims were fixed and committed (49679f7) before the hold-out file was opened;
this script is committed and its SHA-256 recorded in docs/preregistration_hashes.txt before the run.
Nothing in the pipeline or the thresholds changes after the run.

Sample: data/holdout_forum_hardest_1905.json (100 one-based line numbers among the non-comment lines
of data/puzzles4_forum_hardest_1905 in the Tdoku data.zip of step 16). Checked before anything runs:
the SHA-256 of the hold-out file (locked value), of data.zip and of the member, and the stored
puzzles_sha256 of the selected puzzles; any mismatch stops the run.

Pipeline per board, unchanged (README section 4, experiments/lp_lowvar_pipeline.py collection_job and
pipeline): uniqueness pre-check (reference only), strong propagation, step 6 conditioning; if cells
stay open: 128 base-LP points (seeds 0-127), the lowvar_mid ordering, SA-2 models of the first 64, 96,
128 anchors and then all candidates; scouting LP, uniqueness LP, exact dual (rationalization, else
strict slack), verify_and_select, package and the in-process verifier. The ordering is the lowvar_mid
of steps 40 and 40b (lp_ordering_compare.orderings: mu in [0.1, 0.9] first, then C_ii, ties by
numpy default_rng(1000)), the one the claims' development numbers come from and that FINAL_CLAIMS.md
names (tie seed 1000); lp_lowvar_pipeline.make_order breaks ties by index instead, so it is replaced
here by that function. Every LP: HiGHS IPM with crossover, 3600 s limit. 5 workers, nothing else.
After all boards: every package is checked again by the standalone verifier in a separate process
(python -I -S verifier/verify_adaptive_certificate.py <package>, exit code 0 = VALID).

Claims (open board = exactly one solution and not solved by propagation or conditioning):
  V1: every open board gets a certificate that the standalone verifier accepts, with the known
      solution; 0 failures (an error, an open pipeline or a rejected package is a failure).
  V2: >= 90 % of the open boards are proved at <= 96 anchors.
  V3: >= 35 % of the open boards are proved at 64 anchors.
  V4: the median time of an open board (whole job: preprocessing, 128 points, models, certificate,
      in-process verifier) is <= 120 s.
  Power condition: with fewer than 20 open boards, V2-V4 are reported but neither confirmed nor
  refuted. Boards without exactly one solution are counted and described, not claimed.
Smoke test before the commit, outside the sample: step 34 line 1814 of puzzles5 (not eligible for
the hold-out, which excludes all puzzles5 puzzles).

Usage from the repository root:
    python experiments/lp_holdout_final.py --zip <path>/data.zip
    python experiments/lp_holdout_final.py --smoke --zip <path>/data.zip
"""

from sudoku_lp.paths import FORUM_PACKAGES, RESULTS, ROOT
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import zipfile  # noqa: E402

import numpy as np  # noqa: E402

import lp_lowvar_pipeline as pipe  # noqa: E402
import lp_ordering_compare as step40  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402

HOLDOUT = ROOT / "data" / "holdout_forum_hardest_1905.json"
HOLDOUT_SHA256 = "aa307d351e6cc6bfa1d71e70901b061c0d6d3e23c8d18b555427ca2c5a3220d1"
PACKAGES = FORUM_PACKAGES / "holdout"
OUTPUT = RESULTS / "final" / "lp_holdout_final.json"
SMOKE_OUTPUT = RESULTS / "final" / "lp_holdout_final_smoke.json"
SMOKE_MEMBER = "data/puzzles5_forum_hardest_1905_11+"
SMOKE_LINE = 1814
COLLECTION = "holdout_forum_hardest_1905"
WORKERS = 5


def lowvar_mid(points, kind):
    """The lowvar_mid ordering of steps 40 and 40b (tie seed 1000)."""
    if kind != "lowvar_mid":
        raise ValueError(kind)
    step40.SIZES = (64, 96, 128)
    return list(step40.orderings(points)[0]["lowvar_mid"])


def job(task):
    pipe.make_order = lowvar_mid
    pipe.PACKAGE_DIR = PACKAGES
    PACKAGES.mkdir(parents=True, exist_ok=True)
    return pipe.collection_job(task)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def holdout_tasks(archive_path):
    raw = HOLDOUT.read_bytes()
    if sha(raw) != HOLDOUT_SHA256:
        raise RuntimeError("The hold-out file differs from the locked one")
    spec = json.loads(raw)
    if sha(Path(archive_path).read_bytes()) != spec["source"]["zip_sha256"]:
        raise RuntimeError("data.zip differs from the one of the hold-out")
    data = zipfile.ZipFile(archive_path).read(spec["source"]["member"])
    if sha(data) != spec["source"]["member_sha256"]:
        raise RuntimeError("The member differs from the one of the hold-out")
    lines = [line.strip() for line in data.decode("ascii").splitlines() if line.strip() and not line.startswith("#")]
    puzzles = [lines[n - 1][:81] for n in spec["lines"]]
    variants = {"joined": "\n".join(puzzles), "joined_nl": "\n".join(puzzles) + "\n", "concat": "".join(puzzles)}
    matched = [name for name, text in variants.items() if sha(text.encode("ascii")) == spec["puzzles_sha256"]]
    if not matched:
        raise RuntimeError("puzzles_sha256 of the hold-out not reproduced")
    return [(COLLECTION, n, p, "lowvar_mid") for n, p in zip(spec["lines"], puzzles)], matched[0]


def smoke_tasks(archive_path):
    data = zipfile.ZipFile(archive_path).read(SMOKE_MEMBER)
    lines = [line.strip() for line in data.decode("ascii").splitlines() if line.strip() and not line.startswith("#")]
    return [("smoke_puzzles5", SMOKE_LINE, lines[SMOKE_LINE - 1][:81], "lowvar_mid")]


def standalone(package):
    result = subprocess.run([sys.executable, "-I", "-S", str(ROOT / "verifier" / "verify_adaptive_certificate.py"),
                             str(PACKAGES / package)], capture_output=True, text=True)
    return result.returncode


def summarise(results):
    unique = [r for r in results if r.get("error") != "RuntimeError: Puzzle does not have exactly one completion"]
    open_ = [r for r in unique if r.get("outcome") not in ("propagation", "conditioning")]
    proved = [r for r in open_ if r.get("outcome") == "pipeline_proof" and r.get("standalone") == 0]
    failures = [(r["line"], r.get("outcome"), r.get("error"), r.get("standalone")) for r in open_ if r not in proved]
    n = len(open_)
    at96 = sum(1 for r in proved if r["proved_at"] <= 96)
    at64 = sum(1 for r in proved if r["proved_at"] == 64)
    median = float(np.median([r["seconds"] for r in open_])) if open_ else None
    powered = n >= 20
    verdict = {"V1": n > 0 and not failures,
               "V2": (at96 >= 0.9 * n) if powered else None,
               "V3": (at64 >= 0.35 * n) if powered else None,
               "V4": (median <= 120) if powered else None}
    sizes = {}
    for r in proved:
        sizes[str(r["proved_at"])] = sizes.get(str(r["proved_at"]), 0) + 1
    return {"boards": len(results), "not_unique": len(results) - len(unique),
            "propagation": sum(r.get("outcome") == "propagation" for r in unique),
            "conditioning": sum(r.get("outcome") == "conditioning" for r in unique),
            "open": n, "proved": len(proved), "failures": failures, "proved_at": sizes,
            "at96": at96, "at64": at64, "median_seconds": median,
            "seconds_p90": float(np.percentile([r["seconds"] for r in open_], 90)) if open_ else None,
            "methods": {m: sum(1 for r in proved for s in r["stages"] if s.get("exact") and s.get("method") == m)
                        for m in ("rationalized", "strict_slack")},
            "lp_calls_median": float(np.median([r["lp_calls"] for r in open_ if "lp_calls" in r])) if open_ else None,
            "powered": powered, "verdict": verdict}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, help="Tdoku data.zip of step 16")
    parser.add_argument("--smoke", action="store_true", help="step 34 line 1814 of puzzles5 only, separate output")
    args = parser.parse_args()
    if args.smoke:
        tasks, recipe = smoke_tasks(args.zip), None
    else:
        tasks, recipe = holdout_tasks(args.zip)
    output = SMOKE_OUTPUT if args.smoke else OUTPUT
    output.parent.mkdir(parents=True, exist_ok=True)
    partial = output.with_suffix(".jsonl")
    progress = output.with_name(output.stem + "_progress.log")
    key = lambda r: (r["collection"], r["line"])  # noqa: E731
    _, finished = resume_load(partial, key, lambda r: "error" not in r or "exactly one completion" in r["error"])
    todo = [t for t in tasks if (t[0], t[1]) not in finished]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool, partial.open("a", encoding="utf-8", newline="\n") as stream, \
            progress.open("a", encoding="utf-8", newline="\n") as log:
        for count, future in enumerate(as_completed([pool.submit(job, t) for t in todo]), 1):
            item = future.result()
            stream.write(json.dumps(item) + "\n")
            stream.flush()
            log.write(f"{count}/{len(todo)} line {item['line']} {item.get('error') or item.get('outcome')} "
                      f"{item.get('proved_at', '')} {item['seconds']:.0f}s\n")
            log.flush()
    results = sorted(resume_latest(resume_load(partial, key, lambda r: True)[0], key), key=key)
    for r in results:
        package = next((s.get("package") for s in r.get("stages", []) if s.get("package")), None)
        if package:
            r["package"] = package
            r["standalone"] = standalone(package)
    report = {**summarise(results), "puzzles_sha256_recipe": recipe, "results": results}
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
