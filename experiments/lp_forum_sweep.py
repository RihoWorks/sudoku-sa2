"""Search a random sample of the hardest forum Sudokus for a degree-two counterexample.

Pre-registered before the first board was run (step 16 of RESEARCH_LOG.md):

* Source: ``data/puzzles6_forum_hardest_1106`` in Tdoku ``data.zip`` at commit af42618
  (zip SHA-256 and inner-file SHA-256 below). The 375 puzzles are numbered 1..375 in file order;
  puzzles 1-3 were used in step 08 and are excluded. ``Random(SAMPLE_SEED).sample`` draws 50 of 4..375.
* Pipeline per board: exhaustive uniqueness check (verification only), strong propagation (step 04),
  conditional LPs (step 06), and if cells stay open the fully blind ``lookahead`` of step 14 with
  scout seed 0 and at most 48 anchors. If the uniqueness LP reaches zero wrong mass but the HiGHS
  dual does not rationalize, the step 10 l1 dual recovery is tried on the same model.
* Outcome classes: ``propagation``, ``conditioning``, ``lookahead_proof`` (exact dual),
  ``lookahead_no_dual`` (zero wrong mass, no exact dual) and ``unresolved`` (no solution or positive
  wrong mass at the anchor limit). Only ``unresolved`` boards are candidate counterexamples; they get
  a separate follow-up and are not counted as counterexamples here.
* H1: every sampled board ends in ``propagation``, ``conditioning`` or ``lookahead_proof``.
* Every lookahead proof is packaged and checked with the standard-library verifier of step 10.

Amendment 1, committed after stopping the first serial run and before any board had finished
(no result was recorded or seen): boards run in parallel in 14 single-threaded worker processes,
each round logs its progress, and each board gets a wall-clock budget of 1200 seconds counted
from the start of its pipeline. A board whose lookahead stops on that budget is classified as
``unresolved_budget``; like ``unresolved`` it is a candidate for a follow-up, not a counterexample.
H1 is unchanged, so an ``unresolved_budget`` board counts against it.
"""

from sudoku_lp.paths import FORUM_PACKAGES, artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import hashlib  # noqa: E402
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter
import zipfile

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.analyze_adaptive_structure import verify_and_select
from sudoku_lp.diagnose_adaptive_duals import recover
from sudoku_lp.export_adaptive_certificate import export
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from lp_blind_lookahead_experiment import run as lookahead
from sudoku_lp.lp_experiment import TOLERANCE, propagate
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS, candidate_label, completions
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, exact_feasible
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning
from sudoku_lp.lp_experiment_rules_9x9 import decode, stronger_domains
from verifier.verify_adaptive_certificate import verify


ZIP_SHA256 = "9be0601c721ac4e702e3fe097576f025fcb99b216aabfe9dbea37cac43e6bc4f"
MEMBER = "data/puzzles6_forum_hardest_1106"
MEMBER_SHA256 = "45d0afc5892d6797621d7c00f518df8f1483eceb921416984b8687e16128eb06"
SAMPLE_SEED = 20261128
SAMPLE_SIZE = 50
EXCLUDED = (1, 2, 3)
ANCHOR_LIMIT = 48
BOARD_BUDGET = 1200
WORKERS = 14
SAMPLE_FILE = artifact("tdoku_forum_1106_sample50.txt")
PACKAGE_DIR = FORUM_PACKAGES


def make_sample(zip_path):
    if hashlib.sha256(zip_path.read_bytes()).hexdigest() != ZIP_SHA256:
        raise RuntimeError("data.zip differs from the pre-registered file")
    raw = zipfile.ZipFile(zip_path).read(MEMBER)
    if hashlib.sha256(raw).hexdigest() != MEMBER_SHA256:
        raise RuntimeError("The puzzle file differs from the pre-registered file")
    puzzles = [line for line in raw.decode("ascii").splitlines() if line and not line.startswith("#")]
    if len(puzzles) != 375 or any(len(p) != 81 or set(p) - set(".123456789") for p in puzzles):
        raise RuntimeError("Unexpected puzzle file layout")
    pool = [number for number in range(1, len(puzzles) + 1) if number not in EXCLUDED]
    chosen = sorted(Random(SAMPLE_SEED).sample(pool, SAMPLE_SIZE))
    SAMPLE_FILE.write_text("".join(f"{n} {puzzles[n - 1]}\n" for n in chosen), encoding="ascii", newline="\n")
    print(f"Wrote {len(chosen)} puzzles: {chosen}")


def recover_dual(rows, anchors, solution):
    keys = keys_for(rows, anchors)
    model = rows.assemble(keys)
    matrix, rhs, pairs = model
    cost = exact_feasible(rows, model, solution)
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": 60})
    if not result.success or -result.fun > TOLERANCE:
        return None
    x = (cost[:len(rows.candidates)] == 0).astype(int)
    rank_one = np.concatenate((x, [x[a] * x[b] for a, b in pairs]))
    diagnostic = recover(matrix, rhs, cost, result.eqlin.marginals, rank_one)
    for attempt in ("l1_recovery", "l1_with_known_tight_columns"):
        certificate = diagnostic.get(attempt, {}).get("exact_certificate")
        if certificate:
            verify_and_select(rows, keys, certificate, solution)
            return certificate
    return None


def run_board(number, givens_text):
    started = perf_counter()
    givens = decode(givens_text)
    found = completions(givens, limit=2)
    if len(found) != 1:
        raise RuntimeError(f"Puzzle {number} does not have exactly one completion")
    reference = tuple(found[0])
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    strong = stronger_domains(propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS), use_matching=True)
    record = {"number": number, "givens": givens_text, "solution": "".join(str(d + 1) for d in reference),
              "open_after_propagation": sum(len(d) > 1 for d in strong)}
    if record["open_after_propagation"] == 0:
        record.update(outcome="propagation", seconds=perf_counter() - started)
        return record
    domains, passes = project_by_conditioning(strong)
    record["conditional_eliminations"] = sum(len(p["strict_upper_bounds_in_current_linear_relaxation"]) for p in passes)
    record["open_after_conditioning"] = sum(len(d) > 1 for d in domains)
    record["domains_after_certified_zeros"] = ["".join(str(d + 1) for d in sorted(domain)) for domain in domains]
    if record["open_after_conditioning"] == 0:
        record.update(outcome="conditioning", seconds=perf_counter() - started)
        return record
    rows = Rows.from_domains(domains)

    def progress(phase, anchors, wrong, seconds):
        shown = "-" if wrong is None else f"{wrong:.4f}"
        print(f"  #{number} {phase} anchors={anchors} wrong={shown} t={perf_counter() - started:.0f}s",
              file=sys.stderr, flush=True)

    run = lookahead(rows, reference, "lookahead", 0, limit=ANCHOR_LIMIT, keep_certificate=True,
                    deadline=started + BOARD_BUDGET, progress=progress)
    anchors_labels = [step["added"] for step in run["rounds"] if "added" in step]
    record["lookahead"] = {key: run[key] for key in ("anchors", "anchors_at_discovery", "constructed_pairs",
                                                     "final_wrong_mass", "lp_solves", "flat_rounds", "seconds",
                                                     "support_rows", "budget_exhausted")}
    record["anchors"] = anchors_labels
    record["open_candidates"] = len(rows.candidates)
    certificate, method = run["zero_dual"], "rationalized_highs_dual"
    if certificate is None and run["final_wrong_mass"] is not None and run["final_wrong_mass"] <= TOLERANCE:
        by_label = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
        certificate = recover_dual(rows, [by_label[label] for label in anchors_labels], reference)
        method = "l1_recovery"
    if certificate is not None:
        record.update(outcome="lookahead_proof", dual_method=method, zero_dual=certificate)
    elif run["final_wrong_mass"] is not None and run["final_wrong_mass"] <= TOLERANCE:
        record["outcome"] = "lookahead_no_dual"
    elif run["budget_exhausted"]:
        record["outcome"] = "unresolved_budget"
    else:
        record["outcome"] = "unresolved"
    record["seconds"] = perf_counter() - started
    return record


def run_all(output):
    done = set()
    if output.exists():
        done = {json.loads(line)["number"] for line in output.read_text(encoding="utf-8").splitlines() if line}
    todo = [(int(number), givens) for number, givens in
            (line.split() for line in SAMPLE_FILE.read_text(encoding="ascii").splitlines()) if int(number) not in done]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        futures = {pool.submit(run_board, number, givens): number for number, givens in todo}
        for future in as_completed(futures):
            record = future.result()
            with output.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(record) + "\n")
            extra = record.get("lookahead", {})
            print(f"#{record['number']} DONE: {record['outcome']} anchors={extra.get('anchors')} "
                  f"{record['seconds']:.1f}s", file=sys.stderr, flush=True)


def package_all(output):
    PACKAGE_DIR.mkdir(exist_ok=True)
    checked = []
    for line in output.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if record["outcome"] != "lookahead_proof":
            continue
        stem = f"forum1106_{record['number']}"
        source = {"givens": record["givens"], "lift": {"domains_after_certified_zeros": record["domains_after_certified_zeros"]}}
        export(source, record["anchors"], record["solution"], record["zero_dual"], folder=PACKAGE_DIR,
               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
               base_name=f"{stem}_base_matrix.mtx")
        verify(PACKAGE_DIR / f"{stem}_certificate.json")
        checked.append(record["number"])
    print(f"Packaged and verified {len(checked)} proofs: {checked}")


def main():
    parser = ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("sample").add_argument("zip", type=Path)
    sub.add_parser("run").add_argument("--output", type=artifact, default=artifact("lp_forum_sweep.jsonl"))
    sub.add_parser("package").add_argument("--output", type=artifact, default=artifact("lp_forum_sweep.jsonl"))
    sub.add_parser("one").add_argument("number", type=int)
    args = parser.parse_args()
    if args.mode == "sample":
        make_sample(args.zip)
    elif args.mode == "run":
        run_all(args.output)
    elif args.mode == "package":
        package_all(args.output)
    else:
        line = next(l for l in SAMPLE_FILE.read_text(encoding="ascii").splitlines() if l.split()[0] == str(args.number))
        record = run_board(args.number, line.split()[1])
        print(json.dumps({k: v for k, v in record.items() if k != "zero_dual"}, indent=1))


if __name__ == "__main__":
    main()
