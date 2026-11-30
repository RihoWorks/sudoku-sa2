"""Check the 4×4 uniqueness counts by comparing clue signatures directly."""

from collections import Counter
import json
from pathlib import Path

import numpy as np

from sudoku_lp.lp_experiment import CELLS, FULL, complete_grids


def count_unique_puzzles(grids):
    # Encode each digit in two bits so a clue mask can zero all other cells.
    encoded = np.array([
        sum(digit << (2 * cell) for cell, digit in enumerate(grid))
        for grid in grids
    ], dtype=np.uint32)
    counts = Counter()
    batch_size = 1024
    for start in range(0, FULL + 1, batch_size):
        masks = range(start, min(start + batch_size, FULL + 1))
        bit_fields = np.array([
            sum(3 << (2 * cell) for cell in CELLS if mask & (1 << cell))
            for mask in masks
        ], dtype=np.uint32)
        signatures = np.sort(bit_fields[:, None] & encoded, axis=1)
        distinct_neighbors = signatures[:, 1:] != signatures[:, :-1]
        singletons = np.column_stack((
            distinct_neighbors[:, 0],
            distinct_neighbors[:, :-1] & distinct_neighbors[:, 1:],
            distinct_neighbors[:, -1],
        ))
        for mask, count in zip(masks, singletons.sum(axis=1)):
            counts[mask.bit_count()] += int(count)
    return counts


def main():
    report_path = Path(__file__).resolve().parents[1] / "results" / "step02" / "lp_results.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))["unique_puzzles"]
    expected = {int(clues): counts["unique"] for clues, counts in report["by_clue_count"].items()}
    actual = count_unique_puzzles(complete_grids())
    if any(actual[clues] != expected.get(clues, 0) for clues in range(len(CELLS) + 1)):
        raise SystemExit(f"Count mismatch: {dict(sorted(actual.items()))}")
    total = sum(actual.values())
    if total != report["totals"]["unique"]:
        raise SystemExit(f"Total mismatch: {total}")
    print(f"Verified {total:,} unique puzzles across all clue counts.")


if __name__ == "__main__":
    main()
