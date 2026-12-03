"""Step 45b: how few of the 96 lowvar_mid anchors does the proof of 16 x 16 board puzzle-000146 need?

Pre-registered before the run (step 45b of RESEARCH_LOG.md). Board: Scaled Sudoku Instances
base/16x16 puzzle-000146 (commit a8596cc); the pipeline of step 44b proved it with the first 96
lowvar_mid anchors (package user_puzzle-000146.sdk_pipeline_lowvar_mid_96_certificate.json).

Rebuild: preprocessing, the 128 base points and the lowvar_mid order exactly as in
lp_lowvar_pipeline.collection_job; the 96 anchor labels must equal those recorded in
results/step44/sa2.progress.jsonl, else the run stops. The completion is the one in the package.

Part A, anchor-group reweighting (the method of step 30a, lp_group_sparse_dual.group_sparse_dual,
unchanged) on the 96-anchor model: round 0 w_a = 1, then w_a = 1 / (t_a + 1e-3); at most
ROUNDS rounds, stop early when the set does not shrink. Set S_r = anchors with t_a > 1e-6.
Each S_r: uniqueness LP (maximum wrong mass, HiGHS IPM as in the pipeline); zero means wrong mass <= 1e-6 (ZERO of step 31).
Part B, ablation of the smallest zero set of part A: anchors are tried for removal one by one in
reverse lowvar_mid order (as in step 40c (c)); an anchor is dropped when the set without it still
has zero wrong mass.
Part C, the same ablation started from all 96 anchors (comparison with step 40c (c)).
Final: the smallest set from B and C gets an exact dual (rationalization, else strict slack), a
format-1 package, and the standard-library verifier.

H1: part A gives a zero set with fewer than 96 anchors.  H1b: at most 64 anchors.
H2: part B removes at least one anchor (reweighting alone is not 1-minimal).
H3: the final smallest set has an exact proof that the verifier accepts.
Descriptive: set sizes per round and part, overlap of the B and C sets, LP times.
Every LP result is appended to a JSONL file as it finishes; an LP error is recorded for that step
and the step counts as "not zero" (no run-wide abort). Time limit per LP 4 h (a safety net only).

Usage from the repository root:
    python experiments/anchor_minimal_000146.py CORPUS_PATH [--smoke]
"""

from sudoku_lp.paths import ROOT, step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import sys  # noqa: E402
from time import perf_counter, strftime  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lp_group_sparse_dual import group_sparse_dual  # noqa: E402
from lp_doubling import ZERO  # noqa: E402
from lp_full_sa2_check import PACKAGE_DIR  # noqa: E402
from lp_lowvar_pipeline import base_points, make_order  # noqa: E402
from sudoku_lp.analyze_adaptive_structure import verify_and_select  # noqa: E402
from sudoku_lp.board import Board  # noqa: E402
from sudoku_lp.export_adaptive_certificate import export  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_benchmark_external import exact_zero_dual  # noqa: E402
from sudoku_lp.lp_experiment import propagate  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains  # noqa: E402
from sudoku_lp.lp_strict_dual import exact_certificate, solution_support, strict_slack_dual_robust  # noqa: E402
from verifier.verify_adaptive_certificate import verify  # noqa: E402

BOARD = Board(16)
NAME = "puzzle-000146"
ANCHORS = 96
ROUNDS = 6
THRESHOLD = 1e-6
LP_LIMIT = 4 * 3600
OUT = None  # set in main()
SMOKE = False  # --smoke: one round, two ablation steps per part, no certificate, separate output


def log(**event):
    with OUT.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps({"time": strftime("%Y-%m-%d %H:%M:%S"), **event}) + "\n")
    print(json.dumps({k: v for k, v in event.items() if k not in ("anchors", "labels")}), flush=True)


def wrong_mass(rows, solution, anchors):
    """Maximum wrong mass of the sparse lift on ``anchors``; None if the LP did not finish."""
    model = rows.assemble(keys_for(rows, anchors))
    cost = exact_feasible(rows, model, solution)
    started = perf_counter()
    result = linprog(cost, A_eq=model[0], b_eq=model[1], method="highs-ipm", options={"time_limit": LP_LIMIT})
    seconds = perf_counter() - started
    if result.status != 0:
        return None, seconds, result.message
    return float(-result.fun), seconds, None


def ablate(rows, solution, start, order, part):
    """Drop anchors one by one in reverse ``order``; keep the drop when the wrong mass stays zero."""
    kept = list(start)
    for step, anchor in enumerate(sorted(start, key=order.index, reverse=True)):
        if SMOKE and step == 2:
            break
        trial = [a for a in kept if a != anchor]
        mass, seconds, error = wrong_mass(rows, solution, trial)
        dropped = mass is not None and mass <= ZERO
        if dropped:
            kept = trial
        log(part=part, event="ablation_step", anchor=BOARD.label(*rows.candidates[anchor]), wrong_mass=mass,
            error=error, dropped=dropped, size=len(kept), lp_seconds=round(seconds, 1))
    return kept


def certify(rows, solution, anchors, givens, domains_text, order):
    anchors = sorted(anchors, key=order.index)
    keys = keys_for(rows, anchors)
    model = rows.assemble(keys)
    cost = exact_feasible(rows, model, solution)
    result = linprog(cost, A_eq=model[0], b_eq=model[1], method="highs-ipm", options={"time_limit": LP_LIMIT})
    certificate, method = exact_zero_dual(result.eqlin.marginals, model[0], model[1], cost), "rationalized"
    if certificate is None:
        support = solution_support(cost, model[2], len(rows.candidates))
        y, info = strict_slack_dual_robust(model[0], cost, support, time_limit=LP_LIMIT)
        if y is None or info["status"] != "Optimal" or info["delta"] <= 1e-9:
            return {"exact": False, "strict_slack": info}
        certificate, _ = exact_certificate(model[0], cost, support, y)
        method = "strict_slack"
    verify_and_select(rows, keys, certificate, solution)
    labels = [BOARD.label(*rows.candidates[a]) for a in anchors]
    name = f"step45b_{NAME}_minimal_{len(anchors)}"
    export({"givens": givens, "lift": {"domains_after_certified_zeros": domains_text}}, labels,
           BOARD.encode(solution), certificate, folder=PACKAGE_DIR, certificate_name=f"{name}_certificate.json",
           matrix_name=f"{name}_certificate.mtx", base_name=f"{name}_base_matrix.mtx", board=BOARD)
    verify(PACKAGE_DIR / f"{name}_certificate.json")
    return {"exact": True, "method": method, "package": f"{name}_certificate.json", "rows": model[0].shape[0],
            "nonzero_dual": len(certificate), "labels": labels}


def main():
    parser = ArgumentParser()
    parser.add_argument("corpus")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    global OUT, SMOKE
    SMOKE = args.smoke
    OUT = step_dir(45) / ("anchor_minimal_000146_smoke.jsonl" if SMOKE else "anchor_minimal_000146.jsonl")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sidecar = next((Path(args.corpus) / "base" / "16x16").glob(f"chunk-*/{NAME}.sdk.json"))
    lines = sidecar.with_name(f"{NAME}.sdk.txt").read_text(encoding="utf-8").splitlines()
    givens_text = "".join(line.strip() for line in lines if not line.startswith("#"))
    givens = BOARD.decode(givens_text)
    solution = [value - 1 for value in json.loads(sidecar.read_text(encoding="utf-8"))["solution_grid"]]
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    singles = propagate(clues, units=BOARD.units, peers=BOARD.peers, digits=BOARD.digits)
    strong = stronger_domains(singles, use_matching=True, units=BOARD.units, peers=BOARD.peers,
                              digits=BOARD.digits, overlaps=BOARD.overlaps)
    domains, _ = project_by_conditioning(strong, matrix_builder=BOARD.build_matrix, label=BOARD.label)
    domains_text = ["".join(BOARD.symbols[d] for d in sorted(domain)) for domain in domains]
    rows = Rows.from_domains(domains, matrix_builder=BOARD.build_matrix)
    order = make_order(base_points(rows), "lowvar_mid")
    first = order[:ANCHORS]
    recorded = next(json.loads(line)["anchor_labels"] for line in
                    (ROOT / "results" / "step44" / "sa2.progress.jsonl").read_text(encoding="utf-8").splitlines()
                    if json.loads(line).get("anchor_labels") and json.loads(line)["ordering"] == "lowvar_mid")
    labels = [BOARD.label(*rows.candidates[a]) for a in first]
    if labels != recorded:
        raise RuntimeError("Rebuilt lowvar_mid anchors differ from step 44b")
    size = len(rows.candidates)
    mass, seconds, error = wrong_mass(rows, solution, first)
    log(part="setup", event="rebuilt", candidates=size, anchors_match=True, wrong_mass_96=mass,
        error=error, lp_seconds=round(seconds, 1))

    # Part A: reweighting on the 96-anchor model.
    keys = keys_for(rows, first)
    model = rows.assemble(keys)
    cost = exact_feasible(rows, model, solution)
    support = solution_support(cost, model[2], size)
    weights = np.ones(size)
    best = list(first)
    previous = len(first)
    for round_index in range(1 if SMOKE else ROUNDS):
        started = perf_counter()
        y, t, status = group_sparse_dual(model[0], cost, support, keys, size, weights, LP_LIMIT)
        lp_seconds = perf_counter() - started
        if t is None:
            log(part="A", event="round", round=round_index, status=status, lp_seconds=round(lp_seconds, 1))
            break
        chosen = sorted((int(a) for a in np.flatnonzero(t > THRESHOLD)), key=order.index)
        mass, check_seconds, error = wrong_mass(rows, solution, chosen)
        zero = mass is not None and mass <= ZERO
        log(part="A", event="round", round=round_index, status=status, size=len(chosen), wrong_mass=mass,
            error=error, zero=zero, lp_seconds=round(lp_seconds, 1), check_seconds=round(check_seconds, 1),
            labels=[BOARD.label(*rows.candidates[a]) for a in chosen])
        if zero and len(chosen) < len(best):
            best = chosen
        if len(chosen) >= previous:
            break
        previous = len(chosen)
        weights = 1.0 / (t + 1e-3)

    # Part B: ablation of the smallest zero set of part A.  Part C: ablation from all 96.
    after_b = ablate(rows, solution, best, order, "B")
    log(part="B", event="done", start=len(best), size=len(after_b),
        labels=[BOARD.label(*rows.candidates[a]) for a in after_b])
    after_c = ablate(rows, solution, first, order, "C")
    log(part="C", event="done", start=len(first), size=len(after_c),
        labels=[BOARD.label(*rows.candidates[a]) for a in after_c], overlap_with_b=len(set(after_b) & set(after_c)))

    smallest = min((after_b, after_c), key=len)
    if SMOKE:
        return
    try:
        log(part="final", event="certificate", size=len(smallest),
            **certify(rows, solution, smallest, givens_text, domains_text, order))
    except Exception as failure:  # recorded, not raised
        log(part="final", event="certificate", size=len(smallest), error=f"{type(failure).__name__}: {failure}")


if __name__ == "__main__":
    main()
