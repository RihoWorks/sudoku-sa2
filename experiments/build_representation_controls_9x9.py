"""Freeze the same puzzle inputs and domains for future representation experiments."""

from sudoku_lp.paths import artifact
import json

from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS, analyze_puzzle
from sudoku_lp.lp_experiment_rules_9x9 import BASELINE, STAGES, decode, removed_candidates, stronger_domains


RULES_REPORT = artifact("lp_results_rules_9x9.json")
LP_POSITIVE_CONTROL = 12


def freeze(puzzle, record):
    attempt = puzzle["generation_attempt"]
    givens = decode(puzzle["givens"])
    solution = decode(puzzle["unique_solution"])
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    initial = propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS)
    if initial is None:
        raise RuntimeError(f"Singles found a contradiction on puzzle {attempt}")
    domains = stronger_domains(initial, use_matching=True)
    if any(digit not in domain for digit, domain in zip(solution, domains)):
        raise RuntimeError(f"Strong propagation removed the known solution for puzzle {attempt}")
    if removed_candidates(initial, domains) != record["additional_eliminations_by_rules_since_singles"]:
        raise RuntimeError(f"Strong propagation no longer matches the report for puzzle {attempt}")

    checked = analyze_puzzle(attempt, puzzle["group"], givens, solution, domains)
    expected = (record["unresolved_after_rules"], record["wrong_candidates_after_rules"],
                record["additional_lp_eliminations"], record["extra_cells_fixed_by_lp"])
    actual = (checked["unresolved_after_singles"], checked["wrong_candidates_after_singles"],
              checked["additional_lp_eliminations"], checked["extra_cells_fixed_by_lp"])
    if actual != expected:
        raise RuntimeError(f"LP recheck disagrees with the report for puzzle {attempt}")

    return {
        "generation_attempt": attempt,
        "givens": puzzle["givens"],
        "candidate_domains": ["".join(str(digit + 1) for digit in sorted(domain)) for domain in domains],
        "unresolved_cells": expected[0],
        "wrong_candidates_after_rules": expected[1],
        "baseline_lp_eliminations": len(expected[2]),
        "baseline_lp_fixed_cells": expected[3],
    }


def main():
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    rules = json.loads(RULES_REPORT.read_text(encoding="utf-8"))
    if baseline["seed"] != rules["seed"] or rules["baseline"] != BASELINE.name:
        raise RuntimeError("The two source reports describe different samples")
    by_attempt = {puzzle["generation_attempt"]: puzzle for puzzle in baseline["puzzles"]}
    groups = {"solved_by_strong_rules": [], "unresolved_with_no_lp_eliminations": []}
    positive_control = None
    stage = STAGES[-1]
    for result in rules["puzzles"]:
        if result["group"] != "stalled":
            continue
        attempt = result["generation_attempt"]
        record = result["stages"][stage]
        if attempt == LP_POSITIVE_CONTROL:
            positive_control = freeze(by_attempt[attempt], record)
        elif not record["additional_lp_eliminations"]:
            key = "unresolved_with_no_lp_eliminations" if record["unresolved_after_rules"] else "solved_by_strong_rules"
            groups[key].append(freeze(by_attempt[attempt], record))

    counts = {key: len(puzzles) for key, puzzles in groups.items()}
    if counts != {"solved_by_strong_rules": 8, "unresolved_with_no_lp_eliminations": 12}:
        raise RuntimeError(f"Control membership changed: {counts}")
    if positive_control is None or (positive_control["unresolved_cells"], positive_control["baseline_lp_eliminations"],
                                    positive_control["baseline_lp_fixed_cells"]) != (49, 94, 49):
        raise RuntimeError("The positive LP control changed")
    print(json.dumps({
        "schema_version": 1,
        "seed": baseline["seed"],
        "board_encoding": "81 cells in row-major order; givens uses '.' for blanks; domains use digits 1-9.",
        "source_reports": [BASELINE.name, RULES_REPORT.name],
        "rule_stage": stage,
        "counts": counts,
        "control_sets": groups,
        "positive_lp_control": positive_control,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
