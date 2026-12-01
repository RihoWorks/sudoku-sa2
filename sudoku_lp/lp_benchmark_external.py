"""Measure degree-two Sudoku LPs on published 9×9 and 16×16 boards."""

from sudoku_lp.paths import artifact
from argparse import SUPPRESS, ArgumentParser
from fractions import Fraction
from functools import partial
from itertools import product
import json
from math import isqrt
import os
from pathlib import Path
import platform
import subprocess
import sys
from time import perf_counter

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix

from sudoku_lp.lp_experiment import TOLERANCE, propagate
from sudoku_lp.lp_experiment_9x9 import build_matrix, completions
from sudoku_lp.lp_experiment_quadratic_9x9 import build_quadratic_lift, candidate_list, project_by_conditioning
from sudoku_lp.lp_experiment_rules_9x9 import overlapping_units, stronger_domains


ROOT = Path(__file__).resolve().parents[1]
DATA = {"hardest": "norvig_hardest.txt", "top95": "norvig_top95.txt",
        "forum": "tdoku_forum_1106_first3.txt", "scaled16": "scaled_16x16_000001.sdk.txt"}
SYMBOLS = "123456789ABCDEFG"


def peak_memory():
    if os.name != "nt":
        import resource

        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return peak if sys.platform == "darwin" else peak * 1024

    import ctypes
    from ctypes import wintypes

    class MemoryCounters(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in (
                "peak_working_set", "working_set", "peak_paged", "paged", "peak_nonpaged",
                "nonpaged", "pagefile", "peak_pagefile",
            )
        ]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    counters = MemoryCounters()
    counters.size = ctypes.sizeof(counters)
    kernel.K32GetProcessMemoryInfo.argtypes = (wintypes.HANDLE, ctypes.POINTER(MemoryCounters), wintypes.DWORD)
    if not kernel.K32GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counters), counters.size):
        raise ctypes.WinError(ctypes.get_last_error())
    return counters.peak_working_set


def board_lines(dataset):
    lines = artifact(DATA[dataset]).read_text(encoding="utf-8").splitlines()
    if dataset == "scaled16":
        return ["".join(line for line in lines if not line.startswith("#"))]
    return lines


def board_geometry(size):
    digits = range(size)
    box_size = isqrt(size)
    rows = [tuple(size * row + col for col in digits) for row in digits]
    cols = list(zip(*rows))
    boxes = [tuple((row + dr) * size + col + dc for dr, dc in product(range(box_size), repeat=2))
             for row, col in product(range(0, size, box_size), repeat=2)]
    units = rows + cols + boxes
    cell_units = [tuple(index for index, unit in enumerate(units) if cell in unit) for cell in range(size**2)]
    peers = [set().union(*(units[index] for index in indices)) - {cell}
             for cell, indices in enumerate(cell_units)]
    return units, peers, cell_units, overlapping_units(boxes, rows + cols)


def exact_witness(point, matrix, rhs, wrong):
    for denominator in (10_000, 100_000, 1_000_000):
        fractions = [rational.limit_denominator(denominator) for rational in map(Fraction, point.tolist())]
        if any(value < 0 for value in fractions):
            continue
        mass = sum(fractions[index] for index in wrong)
        if mass <= 0:
            continue
        if all(sum(int(value) * fractions[col] for col, value in
                   zip(matrix.indices[start:end].tolist(), matrix.data[start:end].tolist())) == int(target)
               for start, end, target in zip(matrix.indptr[:-1], matrix.indptr[1:], rhs)):
            return {"wrong_mass": str(mass), "nonzero_columns": [
                [index, str(value)] for index, value in enumerate(fractions) if value
            ]}
    return None


def exact_zero_dual(marginals, matrix, rhs, cost):
    columns = matrix.tocsc()
    if len(marginals) != matrix.shape[0] or len(rhs) != matrix.shape[0] or len(cost) != matrix.shape[1]:
        raise ValueError("Dual, matrix and objective dimensions differ")
    if any(not np.isfinite(values).all() for values in (marginals, columns.data, rhs, cost)):
        return None

    def exact(value):
        return int(value) if int(value) == value else Fraction(value)

    coefficients = list(map(exact, columns.data.tolist()))
    rhs = list(map(exact, np.asarray(rhs).tolist()))
    cost = list(map(exact, np.asarray(cost).tolist()))
    for denominator in (10_000, 100_000, 1_000_000):
        dual = [value.limit_denominator(denominator) for value in map(Fraction, np.asarray(marginals).tolist())]
        if sum(value * target for value, target in zip(dual, rhs, strict=True)) != 0:
            continue
        if all(sum(value * dual[row] for row, value in
                   zip(columns.indices[start:end], coefficients[start:end], strict=True)) <= target
               for start, end, target in zip(columns.indptr[:-1], columns.indptr[1:], cost)):
            return [[row, str(value)] for row, value in enumerate(dual) if value]
    return None


def measure_case(dataset, number, limit, method, conditioning_only, witness_feasibility, apply_certified_zeros=False):
    started = perf_counter()
    initial_memory = peak_memory()
    encoded = board_lines(dataset)[number - 1]
    size = isqrt(len(encoded))
    givens = tuple(-1 if value == "." else SYMBOLS.index(value) for value in encoded)
    units, peers, cell_units, overlaps = board_geometry(size)
    digits = range(size)
    builder = partial(build_matrix, size=size, cell_units=cell_units)
    if size == 9:
        found = completions(givens, limit=2)
        if len(found) != 1:
            raise RuntimeError(f"Expected one exact completion on {dataset} #{number}")
        solution = found[0]
    else:
        solution = tuple(int(value) - 1 for value in artifact("scaled_16x16_reference.txt").read_text().split())
    if (len(solution) != len(givens) or any(value >= 0 and solution[cell] != value for cell, value in enumerate(givens))
            or any({solution[cell] for cell in unit} != set(digits) for unit in units)):
        raise RuntimeError(f"Invalid reference solution on {dataset} #{number}")
    reference_seconds = perf_counter() - started

    started = perf_counter()
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    initial = propagate(clues, units=units, peers=peers, digits=digits)
    domains = stronger_domains(initial, use_matching=True, units=units, peers=peers, digits=digits, overlaps=overlaps)
    open_before = sum(len(domain) > 1 for domain in domains)
    propagation_seconds = perf_counter() - started
    started = perf_counter()
    candidates = candidate_list(domains)
    matrix, _ = builder(candidates)
    objective = np.array([-int(digit != solution[cell]) for cell, digit in candidates])
    plain = linprog(objective, A_eq=matrix, b_eq=np.ones(matrix.shape[0]), method="highs")
    if not plain.success:
        raise RuntimeError(plain.message)
    plain_seconds = perf_counter() - started
    plain_peak = peak_memory()

    started = perf_counter()
    reduced, passes = project_by_conditioning(domains, matrix_builder=builder,
                                             label=lambda cell, digit: f"r{cell // size + 1}c{cell % size + 1}={SYMBOLS[digit]}")
    conditioning_seconds = perf_counter() - started
    conditioning_peak = peak_memory()
    open_after = sum(len(domain) > 1 for domain in reduced)
    if any(solution[cell] not in domain for cell, domain in enumerate(reduced)):
        raise RuntimeError("Conditioning removed the reference solution")
    result = {
        "dataset": dataset, "line": number, "size": size, "givens": encoded,
        "reference_solution": "".join(SYMBOLS[digit] for digit in solution),
        "reference_check": "exact_enumeration" if size == 9 else "published_solution_validated",
        "open_after_propagation": open_before, "open_after_conditioning": open_after,
        "conditioning_eliminations_by_pass": [len(item["strict_upper_bounds_in_current_linear_relaxation"])
                                             for item in passes],
        "conditioning_lp_queries": sum(item["lp_calls"] for item in passes),
        "base_lp_wrong_mass": round(-plain.fun, 8), "base_lp_variables": matrix.shape[1],
        "base_lp_equalities": matrix.shape[0], "base_lp_nonzeros": matrix.nnz,
        "reference_seconds": reference_seconds, "propagation_seconds": propagation_seconds,
        "base_lp_seconds": plain_seconds, "conditioning_seconds": conditioning_seconds,
        "initial_peak_bytes": initial_memory, "base_lp_peak_bytes": plain_peak,
        "conditioning_peak_bytes": conditioning_peak,
    }
    if conditioning_only or open_before == 0:
        return result

    started = perf_counter()
    lift_domains = reduced if apply_certified_zeros and open_after else domains
    x_columns, pairs, lift, rhs = build_quadratic_lift(lift_domains, matrix_builder=builder)
    build_seconds = perf_counter() - started
    build_peak = peak_memory()
    x = np.array([int(solution[cell] == digit) for cell, digit in x_columns], dtype=np.int64)
    rank_one = np.concatenate((x, [x[a] * x[b] for a, b in pairs]))
    if not np.array_equal(lift @ rank_one, rhs):
        raise RuntimeError("Exact reference lift is infeasible")
    cost = np.zeros(lift.shape[1])
    cost[:len(x)] = x - 1
    started = perf_counter()
    if witness_feasibility and open_after:
        lifted = linprog(np.zeros(lift.shape[1]), A_eq=lift, b_eq=rhs, A_ub=csr_matrix(cost.reshape(1, -1)),
                         b_ub=[-1], method=method, options={"time_limit": limit})
    else:
        lifted = linprog(cost, A_eq=lift, b_eq=rhs, method=method, options={"time_limit": limit})
    solve_seconds = perf_counter() - started
    solve_peak = peak_memory()
    wrong = np.flatnonzero(cost).tolist()
    mass = max(0, float(-cost @ lifted.x)) if lifted.success else None
    witness = exact_witness(lifted.x, lift, rhs, wrong) if mass is not None and mass > TOLERANCE else None
    if witness is not None and open_after == 0:
        raise RuntimeError("A fractional witness contradicts the exact conditional proof")
    result["lift"] = {
        "original_variables": len(x_columns), "pair_variables": len(pairs),
        "equalities": lift.shape[0], "nonzeros": lift.nnz,
        "csr_bytes": lift.data.nbytes + lift.indices.nbytes + lift.indptr.nbytes,
        "build_seconds": build_seconds, "solve_seconds": solve_seconds,
        "build_peak_bytes": build_peak, "solve_peak_bytes": solve_peak,
        "status": int(lifted.status), "wrong_mass_at_returned_point": mass,
        "exact_fractional_witness": witness,
    }
    if apply_certified_zeros and open_after:
        result["lift"]["domains_after_certified_zeros"] = [
            "".join(SYMBOLS[digit] for digit in sorted(domain)) for domain in lift_domains
        ]
        if lifted.success and not witness_feasibility and mass <= 1e-6:
            certificate = exact_zero_dual(lifted.eqlin.marginals, lift, rhs, cost)
            result["lift"]["exact_zero_dual_verified"] = certificate is not None
            if certificate is not None:
                result["lift"]["exact_zero_dual_nonzeros"] = certificate
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=DATA)
    parser.add_argument("--line", type=int)
    parser.add_argument("--direct-limit", type=float, default=20)
    parser.add_argument("--method", choices=("highs", "highs-ipm", "highs-ds"), default="highs")
    parser.add_argument("--conditioning-only", action="store_true")
    parser.add_argument("--witness-feasibility", action="store_true")
    parser.add_argument("--apply-certified-zeros", action="store_true")
    parser.add_argument("--worker", action="store_true", help=SUPPRESS)
    args = parser.parse_args()
    board_count = len(board_lines(args.dataset))
    if args.line is not None and not 1 <= args.line <= board_count:
        parser.error(f"Line must be between 1 and {board_count}")
    numbers = [args.line] if args.line is not None else range(1, board_count + 1)
    if args.worker:
        print(json.dumps(measure_case(args.dataset, args.line, args.direct_limit, args.method,
                                      args.conditioning_only, args.witness_feasibility, args.apply_certified_zeros)))
        return
    results = []
    for number in numbers:
        if args.conditioning_only:
            result = measure_case(args.dataset, number, args.direct_limit, args.method, True, False)
            for metric in ("initial_peak_bytes", "base_lp_peak_bytes", "conditioning_peak_bytes"):
                del result[metric]
        else:
            command = [sys.executable, "-B", str(Path(__file__).resolve()), args.dataset, "--line", str(number),
                       "--direct-limit", str(args.direct_limit), "--method", args.method, "--worker"]
            if args.witness_feasibility:
                command.append("--witness-feasibility")
            if args.apply_certified_zeros:
                command.append("--apply-certified-zeros")
            result = json.loads(subprocess.check_output(command, text=True))
        results.append(result)
        print(f"{args.dataset} #{number}: {result['open_after_propagation']} -> {result['open_after_conditioning']} cells, "
              f"direct status {result.get('lift', {}).get('status', '-')}", file=sys.stderr, flush=True)
    print(json.dumps({"platform": platform.platform(), "processor": platform.processor(),
                      "direct_limit_seconds": args.direct_limit, "method": args.method,
                      "witness_feasibility": args.witness_feasibility, "results": results}, indent=2))


if __name__ == "__main__":
    main()
