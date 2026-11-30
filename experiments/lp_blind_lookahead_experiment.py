"""Fully blind one-step lookahead for choosing degree-two anchors.

Pre-registered before the first full run (step 14 of RESEARCH_LOG.md):

* Main set: the six boards of steps 12-13, scout seeds 0-4, one anchor per round, at most 32 anchors.
* Selectors. ``fractionality`` is the step 09 priority. ``lookahead`` evaluates every unused anchor:
  during the scout phase the gain is the minimal L1 move of the current scout point; after the LP
  point becomes integral the gain is the drop of the wrong mass relative to that self-found
  solution (ties broken by the move). ``lookahead_top16`` does the same for the first 16 anchors of
  the fractionality priority only. When every gain is zero the fractionality priority decides.
  The reference solution is used only to check the result afterwards.
* H1: summed over the five seeds, ``lookahead`` uses fewer anchors than ``fractionality`` on at
  least four of the six boards.
* H2: the mean (over seeds) total anchors of ``lookahead`` is at most twice the step 13 oracle total (22).
* H3: the mean total anchors of ``lookahead_top16`` is at most 1.25 times that of ``lookahead``.
* Exploratory, seed 0 only: Norvig hardest #2 and #6 and Tdoku 1106 #2 after their certified
  conditional zeros, where step 08 found no degree-two decision within the time limit.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.analyze_adaptive_structure import domains_for, load, verify_and_select
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for, move_distance
from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_experiment import TOLERANCE
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, Rows, exact_feasible, integral_completion, per_row_violation
from sudoku_lp.lp_experiment_rules_9x9 import decode


MAIN = (("tdoku_1106", 1), ("norvig_top95", 4), ("norvig_top95", 5), ("norvig_top95", 7), ("norvig_top95", 8),
        ("norvig_top95", 9))
EXPLORATORY = (("norvig_hardest", 2, "lp_external_hardest_line2_reduced.json"),
               ("norvig_hardest", 6, "lp_external_hardest_line6_reduced.json"),
               ("tdoku_1106", 2, "lp_external_forum_line2_reduced.json"))
SEEDS = (0, 1, 2, 3, 4)
SELECTORS = ("fractionality", "lookahead", "lookahead_top16")
ANCHOR_LIMIT = 32
TIME_LIMIT = 15
GAIN_TOLERANCE = 1e-7


def solve(model, cost, limit=None):
    matrix, rhs, _ = model
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs",
                     options={"time_limit": TIME_LIMIT if limit is None else limit})
    if not result.success:
        raise RuntimeError(f"LP failed with status {result.status}")
    return result


def run(rows, reference, selector, seed, *, limit=ANCHOR_LIMIT, keep_certificate=False, deadline=None, progress=None, warm=False, screen=False,
        batch=1, adaptive_ratio=None, adaptive_cap=4, measure_joint=False, lp_time_limit=None, checkpoints=None,
        scout_mode="random", mix_weight=0.2, prefix=()):
    lp_limit = TIME_LIMIT if lp_time_limit is None else lp_time_limit
    size = len(rows.candidates)
    rng = Random(seed)
    scout = [rng.randint(-100, 100) for _ in rows.candidates]  # identical to adaptive()
    selected, rounds = list(prefix), []  # prefix: anchors forced before the first LP (step 27b)
    solution = certificate = support = None
    lp_count = flat = 0
    iterations = 0
    previous_point = None
    scout_unit = np.array(scout, dtype=float) / np.linalg.norm(scout)
    diagnostic_seconds = 0.0
    multi = batch > 1 or adaptive_ratio is not None
    budget_exhausted = False
    started = perf_counter()
    while True:
        keys = keys_for(rows, selected)
        model = rows.assemble(keys)
        phase = "scout" if solution is None else "uniqueness"
        if solution is not None:
            cost = exact_feasible(rows, model, solution)
        elif scout_mode == "random" or previous_point is None:
            cost = np.array(scout + [0] * len(model[2]))
        else:
            # Linearisation of the integrality measure sum x(1-x) = 81 - |x|^2 (step 24b):
            # maximise 2 x_prev . x, i.e. minimise -x_prev . x, optionally mixed with the scout direction.
            norm = np.linalg.norm(previous_point)
            direction = -previous_point / norm if norm > 0 else np.zeros(size)
            if scout_mode == "ids_mix":
                direction = direction + mix_weight * scout_unit
            elif scout_mode != "ids":
                raise ValueError(f"Unknown scout mode {scout_mode}")
            cost = np.concatenate((direction, np.zeros(len(model[2]))))
        result = solve(model, cost, lp_limit)
        lp_count += 1
        iterations += int(getattr(result, "nit", 0) or 0)
        point = result.x[:size]
        if solution is None:
            previous_point = point.copy()
        record = {"phase": phase, "anchors": len(selected), "pair_variables": len(model[2])}
        rounds.append(record)
        if progress is not None:
            progress(phase, len(selected), None if solution is None else max(0.0, float(-result.fun)),
                     perf_counter() - started)
        if solution is None:
            solution = integral_completion(rows, point)
            if solution is not None:
                if solution != tuple(reference):
                    raise RuntimeError("Blind solution disagrees with the independently checked reference")
                record["found_integral_completion"] = True
                continue
        else:
            wrong = max(0.0, float(-result.fun))
            record["wrong_mass"] = wrong
            if wrong <= TOLERANCE:
                certificate = exact_zero_dual(result.eqlin.marginals, model[0], model[1], cost)
                if certificate is not None:
                    support = len(verify_and_select(rows, keys, certificate, solution))
                break
        if len(selected) >= limit:
            break
        if deadline is not None and perf_counter() > deadline:
            budget_exhausted = True
            break
        unused = [a for a in range(size) if a not in selected]
        fractional = np.minimum(np.clip(point, 0, 1), 1 - np.clip(point, 0, 1))
        prior = {a: (per_row_violation(rows, a, point), float(fractional[a]), -a) for a in unused}
        if selector == "fractionality":
            choice = max(unused, key=prior.get)
        else:
            pool = sorted(unused, key=prior.get, reverse=True)
            if selector == "lookahead_top16":
                pool = pool[:16]
            score = {}
            if warm:
                from lp_lookahead_warm import WarmMove, WarmWrong
                mover = WarmMove(rows, model, point, lp_limit)
                lp_count += 1
                wronger = (None if solution is None else WarmWrong(rows, model, cost, lp_limit))
                trials = [] if checkpoints else None
                lp_count += wronger is not None
            screened = 0
            for a in pool:
                if deadline is not None and perf_counter() > deadline:
                    budget_exhausted = True
                    break
                if screen:
                    from lp_lookahead_warm import screen_zero
                    if screen_zero(rows, model[2], result.x[size:], point, a):
                        score[a] = (0.0, 0.0)
                        screened += 1
                        continue
                if warm:
                    move = mover.trial(a, checkpoints)
                    lp_count += 1
                    entry = [a, None, move, mover.last_iterations, mover.last_trace] if checkpoints else None
                    if solution is None:
                        gain = move
                    else:
                        gain = wrong - max(0.0, float(-wronger.trial(a, checkpoints)))
                        lp_count += 1
                        if checkpoints:
                            entry += [wronger.last_iterations, wronger.last_trace]
                    if checkpoints:
                        entry[1] = gain
                        trials.append(entry)
                    score[a] = (round(gain, 7), round(move, 7))
                    continue
                trial = rows.assemble(keys + list(rows.anchor_keys(a)))
                move = move_distance(trial, size, point)
                lp_count += 1
                if solution is None:
                    gain = move
                else:
                    gain = wrong - max(0.0, float(-solve(trial, exact_feasible(rows, trial, solution)).fun))
                    lp_count += 1
                score[a] = (round(gain, 7), round(move, 7))
            if warm and checkpoints:
                record["trials"] = trials
            if warm:
                iterations += mover.iterations + (wronger.iterations if wronger is not None else 0)
            if budget_exhausted:
                break
            if screen:
                record["screened_zero"] = screened
            if all(value[0] <= GAIN_TOLERANCE for value in score.values()):
                flat += 1
                record["flat"] = True
            choice = max(pool, key=lambda a: (score[a], prior[a]))
            record["chosen_gain"] = score[choice][0]
            if multi:
                ranked = sorted(pool, key=lambda a: (score[a], prior[a]), reverse=True)
                room = limit - len(selected)
                if adaptive_ratio is None:
                    added = ranked[:min(batch, room)]
                elif score[ranked[0]][0] <= GAIN_TOLERANCE:
                    added = ranked[:1]
                else:
                    best = score[ranked[0]][0]
                    added = [a for a in ranked[:min(adaptive_cap, room)] if score[a][0] >= adaptive_ratio * best]
                record["added_all"] = [candidate_label(*rows.candidates[a]) for a in added]
                record["individual_gains"] = [score[a][0] for a in added]
                if measure_joint and len(added) > 1:
                    t = perf_counter()
                    joint_model = rows.assemble(keys + [k for a in added for k in rows.anchor_keys(a)])
                    if solution is None:
                        joint = move_distance(joint_model, size, point)
                    else:
                        joint = wrong - max(0.0, float(-solve(joint_model, exact_feasible(rows, joint_model, solution)).fun))
                    record["joint_gain"] = round(joint, 7)
                    diagnostic_seconds += perf_counter() - t
                record["added"] = record["added_all"][0]
                selected.extend(added)
                continue
        record["added"] = candidate_label(*rows.candidates[choice])
        selected.append(choice)
    return {"selector": selector, "seed": seed, "anchors": len(selected), "solution_found": solution is not None,
            "exact_dual": certificate is not None, "support_rows": support,
            "anchors_at_discovery": next((r["anchors"] for r in rounds if r.get("found_integral_completion")), None),
            "constructed_pairs": rounds[-1]["pair_variables"], "final_wrong_mass": rounds[-1].get("wrong_mass"),
            "lp_solves": lp_count, "flat_rounds": flat, "seconds": perf_counter() - started, "rounds": rounds,
            **({"budget_exhausted": budget_exhausted} if deadline is not None else {}),
            **({"simplex_iterations": iterations} if warm else {}),
            **({"diagnostic_seconds": diagnostic_seconds, "final_rows": sum(1 for _ in keys_for(rows, selected))}
               if multi else {}),
            **({"zero_dual": certificate} if keep_certificate else {})}


def main_boards():
    source = load(REFERENCE.name)["results"][0]
    frozen = [{int(digit) - 1 for digit in domain} for domain in source["lift"]["domains_after_certified_zeros"]]
    yield "tdoku_1106", 1, frozen, decode(source["reference_solution"])
    lines = {line for dataset, line in MAIN if dataset == "norvig_top95"}
    for case in load("lp_external_top95.json")["results"]:
        if case["line"] in lines:
            yield "norvig_top95", case["line"], domains_for(decode(case["givens"])), decode(case["reference_solution"])


def exploratory_boards():
    for dataset, line, name in EXPLORATORY:
        source = load(name)["results"][0]
        domains = [{int(digit) - 1 for digit in domain} for domain in source["lift"]["domains_after_certified_zeros"]]
        yield dataset, line, domains, decode(source["reference_solution"])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("set", choices=("main", "exploratory"))
    parser.add_argument("--output", type=artifact, required=True)
    parser.add_argument("--only", help="dataset:line for a smoke test")
    parser.add_argument("--seeds", type=int, nargs="*")
    args = parser.parse_args()
    boards = main_boards() if args.set == "main" else exploratory_boards()
    seeds = args.seeds if args.seeds is not None else (SEEDS if args.set == "main" else (0,))
    cases = []
    for dataset, line, domains, reference in boards:
        if args.only and args.only != f"{dataset}:{line}":
            continue
        rows = Rows.from_domains(domains)
        case = {"dataset": dataset, "line": line, "open_candidates": len(rows.candidates), "runs": []}
        for seed in seeds:
            for selector in SELECTORS:
                result = run(rows, reference, selector, seed)
                case["runs"].append(result)
                print(f"{dataset} #{line} seed {seed} {selector}: {result['anchors']} anchors, "
                      f"exact={result['exact_dual']}, {result['seconds']:.1f}s", file=sys.stderr, flush=True)
        cases.append(case)
    report = {"preregistered": {"set": args.set, "seeds": list(seeds), "selectors": SELECTORS,
                                "anchor_limit": ANCHOR_LIMIT, "lp_time_limit": TIME_LIMIT}, "cases": cases}
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
