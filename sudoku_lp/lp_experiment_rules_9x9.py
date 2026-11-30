"""Compare LP deductions after stronger rules on the same 40 9×9 puzzles."""

from sudoku_lp.paths import artifact
from functools import cache
from itertools import product
import json
from pathlib import Path
from statistics import median

from sudoku_lp.lp_experiment import propagate, propagate_domains
from sudoku_lp.lp_experiment_9x9 import (
    BOXES, COLS, DIGITS, PEERS, ROWS, UNITS, analyze_puzzle, candidate_label,
)


BASELINE = artifact("lp_results_9x9.json")
STAGES = ("locked_candidates", "locked_candidates_and_unit_matching")

def overlapping_units(boxes, lines):
    overlaps = []
    for box, line in product(boxes, lines):
        common = set(box) & set(line)
        if common:
            overlaps.extend(((box, line, common), (line, box, common)))
    return overlaps


OVERLAPS = overlapping_units(BOXES, ROWS + COLS)


def apply_locked_candidates(domains, *, overlaps=OVERLAPS, digits=DIGITS):
    for source, target, common in overlaps:
        for digit in digits:
            positions = {cell for cell in source if digit in domains[cell]}
            if not positions:
                raise RuntimeError("A unit lost every position for a digit")
            if positions <= common:
                for cell in target:
                    if cell not in common:
                        domains[cell].discard(digit)


def matching_support(options):
    """Return the digits usable at each position in at least one perfect matching."""
    size = len(options)

    @cache
    def can_finish(index, used):
        return index == size or any(can_finish(index + 1, used | (1 << digit))
                                    for digit in options[index] if not used & (1 << digit))

    if not can_finish(0, 0):
        return None
    supported = []
    prefixes = {0}
    for index, digits in enumerate(options):
        next_prefixes = set()
        usable_digits = set()
        for used, digit in product(prefixes, digits):
            bit = 1 << digit
            if not used & bit and can_finish(index + 1, used | bit):
                usable_digits.add(digit)
                next_prefixes.add(used | bit)
        supported.append(usable_digits)
        prefixes = next_prefixes
    return supported


def apply_unit_matching(domains, *, units=UNITS):
    for unit in units:
        order = sorted(unit, key=lambda cell: len(domains[cell]))
        supported = matching_support([domains[cell] for cell in order])
        if supported is None:
            raise RuntimeError("A unit lost every perfect matching")
        for cell, digits in zip(order, supported):
            domains[cell].intersection_update(digits)


def stronger_domains(initial, *, use_matching, units=UNITS, peers=PEERS, digits=DIGITS, overlaps=OVERLAPS):
    domains = [set(domain) for domain in initial]
    while True:
        before = sum(map(len, domains))
        apply_locked_candidates(domains, overlaps=overlaps, digits=digits)
        if use_matching:
            apply_unit_matching(domains, units=units)
        if propagate_domains(domains, units=units, peers=peers, digits=digits) is None:
            raise RuntimeError("Propagation found a contradiction on a known puzzle")
        if sum(map(len, domains)) == before:
            return domains


def decode(board):
    return tuple(-1 if value == "." else int(value) - 1 for value in board)


def removed_candidates(before, after):
    return sorted(candidate_label(cell, digit) for cell, (old, new) in enumerate(zip(before, after))
                  for digit in old - new)


def compare(puzzle):
    givens = decode(puzzle["givens"])
    solution = decode(puzzle["unique_solution"])
    group = puzzle["group"]
    attempt = puzzle["generation_attempt"]
    singles = propagate({cell: digit for cell, digit in enumerate(givens) if digit >= 0},
                        units=UNITS, peers=PEERS, digits=DIGITS)
    if singles is None:
        raise RuntimeError("Original singles have a contradiction")
    original_zeros = set(puzzle["additional_lp_eliminations"])
    domains = singles
    records = {}
    for stage, use_matching in zip(STAGES, (False, True)):
        domains = stronger_domains(domains, use_matching=use_matching)
        if any(solution[cell] not in domain for cell, domain in enumerate(domains)):
            raise RuntimeError(f"A rule removed the known solution for puzzle {attempt}")
        eliminated_by_rules = removed_candidates(singles, domains)
        rule_zeros = set(eliminated_by_rules)
        lp = analyze_puzzle(attempt, group, givens, solution, domains)
        residual = set(lp["additional_lp_eliminations"])
        if rule_zeros & residual or (rule_zeros | residual) != original_zeros:
            raise RuntimeError(f"Original LP zero bounds do not partition for puzzle {attempt}")
        if lp["wrong_candidates_still_possible_in_lp"] != puzzle["wrong_candidates_still_possible_in_lp"]:
            raise RuntimeError(f"Rules changed the LP candidate support for puzzle {attempt}")
        records[stage] = {
            "additional_eliminations_by_rules_since_singles": eliminated_by_rules,
            "unresolved_after_rules": lp["unresolved_after_singles"],
            "wrong_candidates_after_rules": lp["wrong_candidates_after_singles"],
            "additional_lp_eliminations": lp["additional_lp_eliminations"],
            "extra_cells_fixed_by_lp": lp["extra_cells_fixed_by_lp"],
            "lp_calls": lp["lp_calls"],
        }
    return {"generation_attempt": attempt, "group": group, "stages": records}


def summarize(comparisons, stage):
    records = [puzzle["stages"][stage] for puzzle in comparisons]
    counts = [len(record["additional_lp_eliminations"]) for record in records]
    return {
        "puzzles": len(records),
        "puzzles_solved_by_rules": sum(record["unresolved_after_rules"] == 0 for record in records),
        "eliminations_by_rules_since_singles": sum(len(record["additional_eliminations_by_rules_since_singles"])
                                                  for record in records),
        "wrong_candidates_after_rules": sum(record["wrong_candidates_after_rules"] for record in records),
        "total_lp_eliminations": sum(counts),
        "puzzles_with_lp_eliminations": sum(count > 0 for count in counts),
        "lp_eliminations_min_median_max": [min(counts), median(counts), max(counts)],
        "puzzles_with_extra_cells_fixed_by_lp": sum(record["extra_cells_fixed_by_lp"] > 0 for record in records),
        "puzzles_completed_by_lp_after_rules": sum(
            record["unresolved_after_rules"] == record["extra_cells_fixed_by_lp"] > 0 for record in records
        ),
        "extra_cells_fixed_by_lp": sum(record["extra_cells_fixed_by_lp"] for record in records),
        "lp_calls": sum(record["lp_calls"] for record in records),
    }


def main():
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    comparisons = [compare(puzzle) for puzzle in baseline["puzzles"]]
    groups = {
        group: {stage: summarize([puzzle for puzzle in comparisons if puzzle["group"] == group], stage)
                for stage in STAGES}
        for group in baseline["groups"]
    }
    print(json.dumps({"baseline": BASELINE.name, "seed": baseline["seed"], "groups": groups,
                      "puzzles": comparisons}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
