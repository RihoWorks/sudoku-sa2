"""Cross-check unit support with forced-edge bipartite matching in SciPy."""

import json

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS
from sudoku_lp.lp_experiment_rules_9x9 import BASELINE, apply_locked_candidates, decode, matching_support, stronger_domains


def verify_unit(options):
    supported = []
    for cell, digits in enumerate(options):
        supported_digits = set()
        for digit in digits:
            remaining = csr_matrix([[value in other for value in DIGITS if value != digit]
                                    for index, other in enumerate(options) if index != cell])
            matching = maximum_bipartite_matching(remaining)
            if all(index >= 0 for index in matching):
                supported_digits.add(digit)
        supported.append(supported_digits)
    if matching_support(options) != supported:
        raise RuntimeError(f"Unit support disagrees with independent matching: {options}")


def verify_locked_directions():
    pointing = [set(DIGITS) for _ in range(81)]
    for cell in (9, 10, 11, 18, 19, 20):
        pointing[cell].remove(0)
    apply_locked_candidates(pointing)
    if [cell for cell, domain in enumerate(pointing) if 0 not in domain] != [*range(3, 9), 9, 10, 11, 18, 19, 20]:
        raise RuntimeError("Unexpected pointing elimination")

    claiming = [set(DIGITS) for _ in range(81)]
    for cell in range(3, 9):
        claiming[cell].remove(0)
    apply_locked_candidates(claiming)
    if claiming != pointing:
        raise RuntimeError("Unexpected claiming elimination")


def main():
    verify_locked_directions()
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    units_checked = 0
    for puzzle in baseline["puzzles"]:
        if puzzle["group"] != "stalled":
            continue
        clues = {cell: digit for cell, digit in enumerate(decode(puzzle["givens"])) if digit >= 0}
        singles = propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS)
        locked = stronger_domains(singles, use_matching=False)
        for unit in UNITS:
            verify_unit([locked[cell] for cell in unit])
            units_checked += 1
    print(f"Verified both locked-candidate directions and matching support in {units_checked} units.")


if __name__ == "__main__":
    main()
