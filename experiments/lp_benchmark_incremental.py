"""Replay one recorded adaptive trajectory with and without a simplex basis."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from functools import partial
import json
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter

from highspy import Highs, HighsModelStatus, HighsStatus
import numpy as np
from scipy.optimize import linprog

from sudoku_lp.lp_benchmark_external import SYMBOLS, board_geometry, board_lines
from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_9x9 import build_matrix, candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, ROOT, Rows
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains


PROOF = artifact("lp_adaptive_blind.json")
INT_EMPTY = np.array([], dtype=np.int32)
FLOAT_EMPTY = np.array([], dtype=float)


def require_ok(status):
    if status != HighsStatus.kOk:
        raise RuntimeError(f"HiGHS operation failed: {status}")


class IncrementalModel:
    def __init__(self, rows, *, keep_basis, presolve, limit):
        self.rows = rows
        self.highs = Highs()
        self.keep_basis = keep_basis
        self.pairs = {}
        self.x_count = len(rows.candidates)
        self.x_columns = np.arange(self.x_count, dtype=np.int32)
        for name, value in (("output_flag", False), ("solver", "simplex"), ("simplex_strategy", 1),
                            ("threads", 1), ("presolve", "on" if presolve else "off"), ("time_limit", limit)):
            require_ok(self.highs.setOptionValue(name, value))
        self.add_variables(self.x_count)
        self.append([(None, group) for group in range(len(rows.groups))])

    def add_variables(self, count):
        if count:
            zeros = np.zeros(count)
            require_ok(self.highs.addCols(count, zeros, zeros, np.full(count, self.highs.getInfinity()),
                                          0, np.zeros(count + 1, dtype=np.int32), INT_EMPTY, FLOAT_EMPTY))

    def append(self, keys):
        pair_count_before = len(self.pairs)
        starts, columns, values = [0], [], []
        for key in keys:
            terms = []
            for column, coefficient in self.rows.terms(key):
                if isinstance(column, tuple):
                    column = self.pairs.setdefault(column, self.x_count + len(self.pairs))
                terms.append((column, coefficient))
            for column, coefficient in sorted(terms):
                columns.append(column)
                values.append(coefficient)
            starts.append(len(columns))
        self.add_variables(len(self.pairs) - pair_count_before)
        rhs = np.array([int(anchor is None) for anchor, _ in keys], dtype=float)
        require_ok(self.highs.addRows(len(keys), rhs, rhs, len(values), np.array(starts, dtype=np.int32),
                                     np.array(columns, dtype=np.int32), np.array(values, dtype=float)))

    def solve(self, cost):
        require_ok(self.highs.changeColsCost(self.x_count, self.x_columns, cost))
        if not self.keep_basis:
            require_ok(self.highs.clearSolver())
        previous_basis_valid = bool(self.highs.getBasis().valid)
        started = perf_counter()
        status = self.highs.run()
        solve_seconds = perf_counter() - started
        if status == HighsStatus.kError:
            raise RuntimeError("HiGHS failed while running simplex")
        model_status = self.highs.getModelStatus()
        return {"status": self.highs.modelStatusToString(model_status),
                "basis_valid_at_entry": previous_basis_valid,
                "iterations": self.highs.getInfo().simplex_iteration_count,
                "seconds": solve_seconds, "rows": self.highs.getNumRow(), "pairs": len(self.pairs),
                "objective": self.highs.getObjectiveValue() if model_status == HighsModelStatus.kOptimal else None}


def replay(rows, archived, *, keep_basis, presolve, limit):
    started = perf_counter()
    model = IncrementalModel(rows, keep_basis=keep_basis, presolve=presolve, limit=limit)
    rng = Random(archived["scout_seed"])
    scout = np.array([rng.randint(-100, 100) for _ in rows.candidates], dtype=float)
    solution = [SYMBOLS.index(value) for value in archived["solution"]]
    uniqueness = np.array([-int(solution[cell] != digit) for cell, digit in rows.candidates], dtype=float)
    by_label = {candidate_label(*item): index for index, item in enumerate(rows.candidates)}
    rounds = []
    for previous in archived["rounds"]:
        result = model.solve(scout if previous["phase"] == "scout" else uniqueness)
        if "rows" in previous and (result["rows"], result["pairs"]) != (previous["rows"], previous["pair_variables"]):
            raise RuntimeError("The replay model does not match the archived trajectory")
        rounds.append(result)
        if result["objective"] is None:
            break
        added = previous.get("anchor_indices")
        if added is None:
            added = [by_label[label] for label in previous.get("added_anchors", [])]
        if added:
            model.append([key for anchor in added for key in rows.anchor_keys(anchor)])
    return {"seconds": perf_counter() - started, "solver_seconds": sum(item["seconds"] for item in rounds),
            "iterations": sum(item["iterations"] for item in rounds), "rounds": rounds}


def scaled_prefix():
    size = 16
    given = {cell: SYMBOLS.index(symbol) for cell, symbol in enumerate(board_lines("scaled16")[0]) if symbol != "."}
    units, peers, cell_units, overlaps = board_geometry(size)
    digits = range(size)
    singles = propagate(given, units=units, peers=peers, digits=digits)
    domains = stronger_domains(singles, use_matching=True, units=units, peers=peers, digits=digits, overlaps=overlaps)
    rows = Rows.from_domains(domains, matrix_builder=partial(build_matrix, size=size, cell_units=cell_units))
    matrix, rhs, _ = rows.assemble([(None, group) for group in range(len(rows.groups))])
    rng = Random(0)
    cost = [rng.randint(-100, 100) for _ in rows.candidates]
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs")
    if not result.success:
        raise RuntimeError("Could not select the fixed 16×16 prefix")
    fractionality = np.minimum(result.x, 1 - result.x)
    anchors = sorted(range(len(cost)), key=lambda index: -fractionality[index])[:24]
    trajectory = [{"phase": "scout", "anchor_indices": anchors[index:index + 8]} for index in (0, 8, 16)]
    trajectory.append({"phase": "scout"})
    reference = artifact("scaled_16x16_reference.txt").read_text().split()
    return rows, {"scout_seed": 0, "solution": "".join(SYMBOLS[int(digit) - 1] for digit in reference),
                  "rounds": trajectory}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--output", type=artifact)
    parser.add_argument("--size", type=int, choices=(9, 16), default=9)
    parser.add_argument("--limit", type=float, default=15.0)
    args = parser.parse_args()
    if args.repeats < 1 or args.limit <= 0:
        parser.error("At least one repeat and a positive time limit are required")
    if args.size == 9:
        archive = json.loads(PROOF.read_text(encoding="utf-8"))["result"]
        source = json.loads(REFERENCE.read_text(encoding="utf-8"))["results"][0]
        rows = Rows.from_domains([{int(digit) - 1 for digit in domain}
                                  for domain in source["lift"]["domains_after_certified_zeros"]])
    else:
        rows, archive = scaled_prefix()
    modes = {"warm": (True, False), "cold_same_options": (False, False), "cold_with_presolve": (False, True),
             "warm_with_presolve": (True, True)}
    replicate = {name: [] for name in modes}
    for _ in range(args.repeats):
        for name, (keep, presolve) in modes.items():
            replicate[name].append(replay(rows, archive, keep_basis=keep, presolve=presolve, limit=args.limit))
    reference_rounds = replicate["cold_same_options"][0]["rounds"]
    for runs in replicate.values():
        for run in runs:
            if args.size == 9 and (len(run["rounds"]) != len(archive["rounds"]) or
                                   any(step["objective"] is None for step in run["rounds"])):
                raise RuntimeError("A 9×9 benchmark replay did not reach every recorded optimum")
            for expected, actual in zip(reference_rounds, run["rounds"]):
                if (expected["objective"] is not None and actual["objective"] is not None
                        and abs(expected["objective"] - actual["objective"]) > 1e-6):
                    raise RuntimeError("Warm and cold simplex optima disagree")
    output = json.dumps({"highs_version": Highs().version(), "repeats": args.repeats, "size": args.size,
                      "solver_time_budget_seconds": args.limit, "scout_trajectory": archive["rounds"] if args.size == 16 else None,
                      "seed": archive["scout_seed"], "modes": {
                          name: {"median_seconds": median(run["seconds"] for run in runs),
                                 "median_solver_seconds": median(run["solver_seconds"] for run in runs),
                                 "median_iterations": median(run["iterations"] for run in runs),
                                 "runs": runs} for name, runs in replicate.items()}}, indent=2)
    if args.output is None:
        print(output)
    else:
        args.output.write_text(output + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
