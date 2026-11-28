"""Export the seed-zero proof, including all preprocessing certificates."""

import json

import numpy as np
from scipy.optimize import linprog

from lp_benchmark_external import exact_zero_dual
from lp_experiment import propagate
from lp_experiment_9x9 import DIGITS, PEERS, UNITS, build_matrix, candidate_label
from lp_experiment_adaptive_9x9 import REFERENCE, ROOT, Rows, exact_feasible
from lp_experiment_quadratic_9x9 import candidate_list, project_by_conditioning
from lp_experiment_rules_9x9 import decode, stronger_domains


def write_matrix(path, matrix):
    coordinates = matrix.tocoo()
    with path.open("w", encoding="ascii", newline="\n") as stream:
        stream.write("%%MatrixMarket matrix coordinate integer general\n")
        stream.write(f"{matrix.shape[0]} {matrix.shape[1]} {matrix.nnz}\n")
        for row, column, value in zip(coordinates.row, coordinates.col, coordinates.data):
            stream.write(f"{row + 1} {column + 1} {int(value)}\n")


def main():
    source = json.loads(REFERENCE.read_text(encoding="utf-8"))["results"][0]
    proof = json.loads((ROOT / "lp_adaptive_blind.json").read_text(encoding="utf-8"))["result"]
    givens = {cell: digit for cell, digit in enumerate(decode(source["givens"])) if digit >= 0}
    initial = [{givens[cell]} if cell in givens else set(DIGITS) for cell in range(81)]
    singles = propagate(givens, units=UNITS, peers=PEERS, digits=DIGITS)
    strong = stronger_domains(singles, use_matching=True)
    variables = candidate_list(initial)
    ordinary, _ = build_matrix(variables)
    ordinary_rhs = np.ones(ordinary.shape[0], dtype=int)
    objective = np.array([-int(digit not in strong[cell]) for cell, digit in variables])
    result = linprog(objective, A_eq=ordinary, b_eq=ordinary_rhs, method="highs")
    if not result.success or abs(result.fun) > 1e-8:
        raise RuntimeError("Strong propagation does not have a zero LP bound")
    strong_dual = exact_zero_dual(result.eqlin.marginals, ordinary, ordinary_rhs, objective)
    if strong_dual is None:
        raise RuntimeError("Could not reconstruct the exact strong propagation certificate")
    conditioning = []
    domains, _ = project_by_conditioning(strong, certificate_sink=conditioning.append)
    if domains != [{int(digit) - 1 for digit in domain} for domain in source["lift"]["domains_after_certified_zeros"]]:
        raise RuntimeError("Preprocessing disagrees with the archived proof")

    rows = Rows.from_domains(domains)
    by_label = {candidate_label(*candidate): index for index, candidate in enumerate(rows.candidates)}
    keys = [(None, group) for group in range(len(rows.groups))]
    for step in proof["rounds"]:
        for label in step.get("added_anchors", []):
            keys.extend(rows.anchor_keys(by_label[label]))
    model = rows.assemble(keys)
    matrix, rhs, pairs = model
    cost = exact_feasible(rows, model, decode(proof["solution"]))
    matrix_path = ROOT / "adaptive_certificate.mtx"
    base_path = ROOT / "adaptive_base_matrix.mtx"
    write_matrix(base_path, ordinary)
    write_matrix(matrix_path, matrix)
    export = {
        "format_version": 1, "matrix": matrix_path.name, "base_matrix": base_path.name, "givens": source["givens"],
        "solution": proof["solution"], "strong_domains": [sorted(domain) for domain in strong],
        "strong_dual": strong_dual, "conditional_passes": conditioning,
        "projection_columns": rows.candidates, "pair_columns": list(pairs),
        "rows": [[anchor, rows.original_groups[group]] for anchor, group in keys],
        "rhs": rhs.tolist(), "objective": cost.tolist(), "dual": proof["zero_dual"],
    }
    (ROOT / "adaptive_certificate.json").write_text(json.dumps(export, separators=(",", ":")) + "\n",
                                                   encoding="utf-8", newline="\n")
    print(f"Exported {matrix.shape[0]} equations, {matrix.shape[1]} columns, and all preprocessing proofs.")


if __name__ == "__main__":
    main()
