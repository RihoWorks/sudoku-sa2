"""Rebuild, package and verify the step 24b proofs for forum boards #33 and #88 (step 25).

Step 26 reuses it for the portfolio run: --source lp_portfolio_benchmark.json --output lp_portfolio_proofs.json
(sequences of two-anchor rounds are flattened in the order the anchors were added).

The step 24b benchmark stored each run's anchor sequence but not its dual. For every C-board run
that ended with an exact proof, this script reassembles the final model from the anchor labels
alone, solves the uniqueness LP, rationalizes the dual (l1 recovery of step 10 as fallback),
checks it with exact fractions, packages it in the step 10 format and checks the package with the
standard-library verifier (python -I -S verify_adaptive_certificate.py works on the same files).
"""

from sudoku_lp.paths import FORUM_PACKAGES, artifact
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.analyze_adaptive_structure import verify_and_select
from sudoku_lp.diagnose_adaptive_duals import recover
from sudoku_lp.export_adaptive_certificate import export
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_experiment import TOLERANCE
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, exact_feasible
from sudoku_lp.lp_experiment_rules_9x9 import decode
from verifier.verify_adaptive_certificate import verify

PACKAGE_DIR = FORUM_PACKAGES


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="lp_ids_benchmark.json", help="benchmark results with anchor sequences")
    parser.add_argument("--output", default="lp_ids_proofs.json")
    args = parser.parse_args()
    sweep = {r["number"]: r for r in map(json.loads, artifact("lp_forum_sweep.jsonl").read_text().splitlines())}
    runs = json.loads(artifact(args.source).read_text(encoding="utf-8"))["results"]
    PACKAGE_DIR.mkdir(exist_ok=True)
    proofs = []
    for run in runs:
        if run.get("group", "C") != "C" or not run.get("exact_dual"):
            continue
        record = sweep[run["line"]]
        domains = [{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]]
        rows = Rows.from_domains(domains)
        solution = decode(record["solution"])
        index = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
        labels = [label for step in run["sequence"] for label in (step if isinstance(step, list) else [step])]
        anchors = [index[label] for label in labels]
        keys = keys_for(rows, anchors)
        model = rows.assemble(keys)
        matrix, rhs, pairs = model
        cost = exact_feasible(rows, model, solution)
        result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs")
        if not result.success or -result.fun > TOLERANCE:
            raise RuntimeError(f"Rebuilt model for #{run['line']} {run['variant']} is not zero")
        certificate, method = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost), "rationalized_highs_dual"
        if certificate is None:
            x = (cost[:len(rows.candidates)] == 0).astype(int)
            rank_one = np.concatenate((x, [x[a] * x[b] for a, b in pairs]))
            diagnostic = recover(matrix, rhs, cost, result.eqlin.marginals, rank_one)
            for attempt in ("l1_recovery", "l1_with_known_tight_columns"):
                found = diagnostic.get(attempt, {}).get("exact_certificate")
                if certificate is None and found:
                    certificate, method = found, attempt
        if certificate is None:
            raise RuntimeError(f"No exact dual for #{run['line']} {run['variant']}")
        support = verify_and_select(rows, keys, certificate, solution)
        stem = f"forum1106_{run['line']}_{run['variant']}"
        source = {"givens": record["givens"], "lift": {"domains_after_certified_zeros": record["domains_after_certified_zeros"]}}
        export(source, labels, record["solution"], certificate, folder=PACKAGE_DIR,
               certificate_name=f"{stem}_certificate.json", matrix_name=f"{stem}_certificate.mtx",
               base_name=f"{stem}_base_matrix.mtx")
        verify(PACKAGE_DIR / f"{stem}_certificate.json")
        proofs.append({"board": run["line"], "variant": run["variant"], "anchors": labels,
                       "rows": matrix.shape[0], "pair_variables": len(pairs), "method": method,
                       "nonzero_dual_rows": len(certificate), "verified_support_rows": len(support),
                       "package": f"{stem}_certificate.json", "solution": record["solution"], "zero_dual": certificate})
    artifact(args.output).write_text(json.dumps({"proofs": proofs}, indent=1) + "\n", encoding="utf-8",
                                             newline="\n")
    for p in proofs:
        print(p["board"], p["variant"], len(p["anchors"]), "anchors", p["method"], p["nonzero_dual_rows"], "dual rows")


if __name__ == "__main__":
    main()
