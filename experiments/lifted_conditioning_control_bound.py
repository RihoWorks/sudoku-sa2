"""Step 42c, post hoc (not pre-registered): how loose is the control LP without the target rows?

For the 5 format 1 boards: the control model of lifted_conditioning.py (strong domains, original
anchors only) is solved for max total weight on wrong candidates and the largest weight on a
conditional target. Writes results/step42/lifted_conditioning_control_bound.json.
"""

from sudoku_lp.paths import step_dir
import json

import numpy as np
from scipy.optimize import linprog

import export_count_certificates as export
import lp_multi_solution as ms
from lifted_conditioning import SOURCES
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for


def main():
    out = []
    for name in [b for b in SOURCES if SOURCES[b].parent != export.FOLDER]:
        source = json.loads(SOURCES[name].read_text(encoding="utf-8"))
        _, strong, _, conditioning, _ = export.preprocessing_certificates(source["givens"])
        columns = [tuple(c) for c in source["projection_columns"]]
        anchors = list(dict.fromkeys(columns[a] for a, _ in source["rows"] if a is not None))
        rows = ms.Rows.from_domains(strong)
        index = {tuple(c): i for i, c in enumerate(rows.candidates)}
        matrix, rhs, _ = rows.assemble(keys_for(rows, [index[a] for a in anchors]))
        solution = [int(c) - 1 for c in source["solution"]]
        n = len(rows.candidates)
        cost = np.zeros(matrix.shape[1])
        cost[:n] = [-int(solution[cell] != digit) for cell, digit in rows.candidates]
        result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs")
        targets = [index[tuple(step["candidate"])] for batch in conditioning for step in batch]
        out.append({"board": name, "status": int(result.status), "max_wrong_weight": -float(result.fun),
                    "max_target_weight_at_optimum": float(max(result.x[t] for t in targets)),
                    "rows": int(matrix.shape[0]), "columns": int(matrix.shape[1])})
        print(out[-1])
    (step_dir(42) / "lifted_conditioning_control_bound.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8",
                                                                         newline="\n")


if __name__ == "__main__":
    main()
