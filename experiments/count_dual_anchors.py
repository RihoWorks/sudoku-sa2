"""Step 45a: how many anchors carry a nonzero dual multiplier in a format-1 proof package?

Standard library only. For each package: rows, nonzero dual entries, anchors in the model, and
anchors with at least one nonzero multiplier. Base rows (anchor None) are not counted as anchors.

Usage from the repository root:
    python experiments/count_dual_anchors.py PACKAGE.json [PACKAGE.json ...]
"""

from fractions import Fraction
import json
import sys


def count(path):
    proof = json.load(open(path, encoding="utf-8"))
    rows = proof["rows"]
    dual = {index: Fraction(value) for index, value in proof["dual"]}
    anchors = {anchor for anchor, _ in rows if anchor is not None}
    used = {rows[index][0] for index, value in dual.items() if value != 0 and rows[index][0] is not None}
    return {"package": path, "rows": len(rows), "nonzero_dual": sum(value != 0 for value in dual.values()),
            "anchors": len(anchors), "anchors_used": len(used)}


if __name__ == "__main__":
    for argument in sys.argv[1:]:
        print(json.dumps(count(argument)))
