"""Export adaptive proofs, including all preprocessing certificates.

Without arguments this writes the step 10 package for Tdoku 1106 #1 (seed 0). With
``--lookahead`` it also packages the three step 14 hard-board proofs in the same format, so
``verify_adaptive_certificate.py`` can check each one from the givens onward.
"""

from sudoku_lp.paths import CERTIFICATES, artifact
from argparse import ArgumentParser
import json

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.board import BOARD9
from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, Rows, exact_feasible
from sudoku_lp.lp_experiment_quadratic_9x9 import candidate_list, project_by_conditioning
from sudoku_lp.lp_experiment_rules_9x9 import stronger_domains
from sudoku_lp.lp_strict_dual import zero_dual_certificate


LOOKAHEAD_SOURCES = {("norvig_hardest", 2): "lp_external_hardest_line2_reduced.json",
                     ("norvig_hardest", 6): "lp_external_hardest_line6_reduced.json",
                     ("tdoku_1106", 2): "lp_external_forum_line2_reduced.json"}


def write_matrix(path, matrix):
    coordinates = matrix.tocoo()
    with path.open("w", encoding="ascii", newline="\n") as stream:
        stream.write("%%MatrixMarket matrix coordinate integer general\n")
        stream.write(f"{matrix.shape[0]} {matrix.shape[1]} {matrix.nnz}\n")
        for row, column, value in zip(coordinates.row, coordinates.col, coordinates.data):
            stream.write(f"{row + 1} {column + 1} {int(value)}\n")


def export(source, anchor_labels, solution, dual, *, certificate_name, matrix_name, base_name, folder=CERTIFICATES,
           board=BOARD9):
    """Write a format 1 package. ``board`` gives the size (9 × 9 by default; other sizes add a "size" field)."""
    givens = {cell: digit for cell, digit in enumerate(board.decode(source["givens"])) if digit >= 0}
    initial = [{givens[cell]} if cell in givens else set(board.digits) for cell in board.cells]
    singles = propagate(givens, units=board.units, peers=board.peers, digits=board.digits)
    strong = stronger_domains(singles, use_matching=True, units=board.units, peers=board.peers,
                              digits=board.digits, overlaps=board.overlaps)
    variables = candidate_list(initial)
    ordinary, _ = board.build_matrix(variables)
    ordinary_rhs = np.ones(ordinary.shape[0], dtype=int)
    objective = np.array([-int(digit not in strong[cell]) for cell, digit in variables])
    result = linprog(objective, A_eq=ordinary, b_eq=ordinary_rhs, method="highs")
    if not result.success or abs(result.fun) > 1e-8:
        raise RuntimeError("Strong propagation does not have a zero LP bound")
    strong_dual, _ = zero_dual_certificate(result.eqlin.marginals, ordinary, ordinary_rhs, objective)
    if strong_dual is None:
        raise RuntimeError("Could not reconstruct the exact strong propagation certificate")
    conditioning = []
    domains, _ = project_by_conditioning(strong, matrix_builder=board.build_matrix, label=board.label,
                                         certificate_sink=conditioning.append)
    archived = source["lift"]["domains_after_certified_zeros"]
    if domains != [{board.symbols.index(symbol) for symbol in domain} for domain in archived]:
        raise RuntimeError("Preprocessing disagrees with the archived proof")

    rows = Rows.from_domains(domains, matrix_builder=board.build_matrix)
    by_label = {board.label(*candidate): index for index, candidate in enumerate(rows.candidates)}
    keys = [(None, group) for group in range(len(rows.groups))]
    for label in anchor_labels:
        keys.extend(rows.anchor_keys(by_label[label]))
    model = rows.assemble(keys)
    matrix, rhs, pairs = model
    cost = exact_feasible(rows, model, board.decode(solution))
    folder.mkdir(parents=True, exist_ok=True)  # certificates/forum_sample/ is git-ignored, so absent in a fresh clone
    write_matrix(folder / base_name, ordinary)
    write_matrix(folder / matrix_name, matrix)
    package = {
        "format_version": 1, "matrix": matrix_name, "base_matrix": base_name, "givens": source["givens"],
        "solution": solution, "strong_domains": [sorted(domain) for domain in strong],
        "strong_dual": strong_dual, "conditional_passes": conditioning,
        "projection_columns": rows.candidates, "pair_columns": list(pairs),
        "rows": [[anchor, rows.original_groups[group]] for anchor, group in keys],
        "rhs": rhs.tolist(), "objective": cost.tolist(), "dual": dual,
    }
    if board.size != 9:  # 9 x 9 packages keep their original form
        package = {"format_version": 1, "size": board.size, **{k: v for k, v in package.items() if k != "format_version"}}
    (folder / certificate_name).write_text(json.dumps(package, separators=(",", ":")) + "\n",
                                         encoding="utf-8", newline="\n")
    print(f"{certificate_name}: {matrix.shape[0]} equations, {matrix.shape[1]} columns, "
          f"{sum(map(len, conditioning))} conditional eliminations.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--lookahead", action="store_true", help="Package the step 14 hard-board proofs")
    args = parser.parse_args()
    if not args.lookahead:
        source = json.loads(REFERENCE.read_text(encoding="utf-8"))["results"][0]
        proof = json.loads(artifact("lp_adaptive_blind.json").read_text(encoding="utf-8"))["result"]
        labels = [label for step in proof["rounds"] for label in step.get("added_anchors", [])]
        export(source, labels, proof["solution"], proof["zero_dual"], certificate_name="adaptive_certificate.json",
               matrix_name="adaptive_certificate.mtx", base_name="adaptive_base_matrix.mtx")
        return
    proofs = json.loads(artifact("lp_blind_lookahead_proofs.json").read_text(encoding="utf-8"))["proofs"]
    for entry in proofs:
        if not entry["exact_certificate"]:
            raise RuntimeError(f"No exact proof for {entry['dataset']} #{entry['line']}")
        stem = f"lookahead_{entry['dataset']}_{entry['line']}"
        source = json.loads(artifact(LOOKAHEAD_SOURCES[entry["dataset"], entry["line"]]).read_text(encoding="utf-8"))
        export(source["results"][0], entry["anchors"], entry["solution"], entry["zero_dual"],
               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
               base_name=f"{stem}_base_matrix.mtx")


if __name__ == "__main__":
    main()
