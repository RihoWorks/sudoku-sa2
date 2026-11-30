"""Exploratory profile of warm lookahead trials and of a sound zero-move screen (step 18).

States are prefixes of the recorded step 14 anchor sequences on the three hard boards, all in the
scout phase. For every unused anchor we time the warm trial in parts and compare its move with
a screen: fix x and the current pair values y*, and ask whether the anchor's new pair columns
alone can satisfy its product rows. A feasible screen proves the move is exactly zero.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path
from random import Random
from time import perf_counter

from highspy import HighsModelStatus
import numpy as np
from scipy.optimize import linprog

from sudoku_lp.export_adaptive_certificate import LOOKAHEAD_SOURCES
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from lp_blind_lookahead_experiment import solve
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows
from lp_lookahead_warm import WarmMove, _ok, screen_zero

def timed_trial(mover, anchor):
    """Copy of _Warm.trial with timers around its parts."""
    times = {}
    t = perf_counter()
    new_pairs, starts, indices, values = {}, [0], [], []
    keys = list(mover.rows.anchor_keys(anchor))
    for key in keys:
        terms = {}
        for column, coefficient in mover.rows.terms(key):
            if isinstance(column, tuple):
                column = mover.pairs.get(column) or new_pairs.setdefault(column, mover.base_cols + len(new_pairs))
            terms[column] = terms.get(column, 0) + coefficient
        for column in sorted(terms):
            indices.append(column)
            values.append(terms[column])
        starts.append(len(indices))
    times["build"] = perf_counter() - t
    t = perf_counter()
    count = len(new_pairs)
    if count:
        _ok(mover.highs.addCols(count, np.zeros(count), np.zeros(count), np.full(count, mover.highs.getInfinity()),
                                0, np.zeros(count + 1, dtype=np.int32), np.array([], dtype=np.int32),
                                np.array([], dtype=float)))
    zeros = np.zeros(len(keys))
    _ok(mover.highs.addRows(len(keys), zeros, zeros, len(values), np.array(starts, dtype=np.int32),
                            np.array(indices, dtype=np.int32), np.array(values, dtype=float)))
    times["add"] = perf_counter() - t
    t = perf_counter()
    value = mover._run()
    times["simplex"] = perf_counter() - t
    times["iterations"] = mover.highs.getInfo().simplex_iteration_count
    t = perf_counter()
    _ok(mover.highs.deleteRows(len(keys), np.arange(mover.base_rows, mover.base_rows + len(keys), dtype=np.int32)))
    if count:
        _ok(mover.highs.deleteCols(count, np.arange(mover.base_cols, mover.base_cols + count, dtype=np.int32)))
    _ok(mover.highs.setBasis(mover.basis))
    times["restore"] = perf_counter() - t
    return value, times


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    proofs = json.loads(artifact("lp_blind_lookahead_proofs.json").read_text(encoding="utf-8"))["proofs"]
    report = []
    for entry in proofs:
        source = json.loads(artifact(LOOKAHEAD_SOURCES[entry["dataset"], entry["line"]]).read_text(encoding="utf-8"))
        rows = Rows.from_domains([{int(d) - 1 for d in x}
                                  for x in source["results"][0]["lift"]["domains_after_certified_zeros"]])
        by_label = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
        sequence = [by_label[label] for label in entry["anchors"]]
        rng = Random(0)
        scout = [rng.randint(-100, 100) for _ in rows.candidates]
        final = len(sequence)
        for prefix in sorted({0, final // 3, 2 * final // 3, final - 1}):
            selected = sequence[:prefix]
            keys = keys_for(rows, selected)
            model = rows.assemble(keys)
            result = solve(model, np.array(scout + [0] * len(model[2])))
            size = len(rows.candidates)
            point, y_star = result.x[:size], result.x[size:]
            t = perf_counter()
            mover = WarmMove(rows, model, point, 15)
            setup = perf_counter() - t
            totals = {"build": 0.0, "add": 0.0, "simplex": 0.0, "restore": 0.0, "iterations": 0}
            zero = screened = screen_false_zero = 0
            screen_seconds = 0.0
            unused = [a for a in range(size) if a not in selected]
            for a in unused:
                value, times = timed_trial(mover, a)
                for key in totals:
                    totals[key] += times[key]
                t = perf_counter()
                passed = screen_zero(rows, model[2], y_star, point, a)
                screen_seconds += perf_counter() - t
                is_zero = round(value, 7) <= 0
                zero += is_zero
                screened += passed
                if passed and not is_zero:
                    screen_false_zero += 1
            item = {"dataset": entry["dataset"], "line": entry["line"], "anchors": prefix, "unused": len(unused),
                    "rows": model[0].shape[0], "pairs": len(model[2]), "setup_seconds": setup, **totals,
                    "zero_move": zero, "screened_zero": screened, "screen_unsound": screen_false_zero,
                    "screen_seconds": screen_seconds}
            report.append(item)
            print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in item.items()}), flush=True)
    args.output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
