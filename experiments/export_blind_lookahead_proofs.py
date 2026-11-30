"""Rebuild the exploratory lookahead models from their logged anchors and export exact proofs.

The step 14 run recorded which anchors were chosen but not the dual multipliers. This script
reassembles each final model from the anchor labels alone, solves the uniqueness LP once, and
rationalizes the dual. If plain rationalization fails it tries the l1 dual recovery of step 10.
Every exported certificate is checked with exact fractions before it is written.
"""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.analyze_adaptive_structure import load, verify_and_select
from sudoku_lp.diagnose_adaptive_duals import recover
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from sudoku_lp.lp_benchmark_external import exact_zero_dual
from lp_blind_lookahead_experiment import EXPLORATORY
from sudoku_lp.lp_experiment import TOLERANCE
from sudoku_lp.lp_experiment_9x9 import candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible
from sudoku_lp.lp_experiment_rules_9x9 import decode


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=artifact, default=artifact("lp_blind_lookahead_exploratory.json"))
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    report = load(args.results.name)
    exported = []
    for (dataset, line, name), case in zip(EXPLORATORY, report["cases"]):
        if (case["dataset"], case["line"]) != (dataset, line):
            raise RuntimeError("Board order changed")
        source = load(name)["results"][0]
        rows = Rows.from_domains([{int(d) - 1 for d in domain} for domain in source["lift"]["domains_after_certified_zeros"]])
        solution = decode(source["reference_solution"])
        by_label = {candidate_label(*candidate): index for index, candidate in enumerate(rows.candidates)}
        for run in case["runs"]:
            if run["selector"] != "lookahead" or not run["solution_found"]:
                continue
            anchors = [by_label[step["added"]] for step in run["rounds"] if "added" in step]
            keys = keys_for(rows, anchors)
            model = rows.assemble(keys)
            matrix, rhs, pairs = model
            cost = exact_feasible(rows, model, solution)
            result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": 60})
            entry = {"dataset": dataset, "line": line, "anchors": [candidate_label(*rows.candidates[a]) for a in anchors],
                     "rows": matrix.shape[0], "pair_variables": len(pairs), "status": int(result.status),
                     "wrong_mass": max(0.0, float(-result.fun)) if result.success else None}
            certificate = method = None
            if result.success and entry["wrong_mass"] <= TOLERANCE:
                certificate = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost)
                method = "rationalized_highs_dual" if certificate is not None else None
                if certificate is None:
                    x = (cost[:len(rows.candidates)] == 0).astype(int)
                    rank_one = np.concatenate((x, [x[a] * x[b] for a, b in pairs]))
                    diagnostic = recover(matrix, rhs, cost, result.eqlin.marginals, rank_one)
                    entry["dual_diagnostic"] = {k: {kk: vv for kk, vv in v.items() if kk != "exact_certificate"}
                                                if isinstance(v, dict) else v for k, v in diagnostic.items()}
                    for attempt in ("l1_recovery", "l1_with_known_tight_columns"):
                        if certificate is None and diagnostic.get(attempt, {}).get("exact_certificate"):
                            certificate, method = diagnostic[attempt]["exact_certificate"], attempt
            if certificate is not None:
                support = verify_and_select(rows, keys, certificate, solution)
                entry.update({"exact_certificate": True, "method": method, "nonzero_dual_rows": len(certificate),
                              "verified_support_rows": len(support), "zero_dual": certificate,
                              "solution": source["reference_solution"]})
            else:
                entry["exact_certificate"] = False
            exported.append(entry)
    args.output.write_text(json.dumps({"source": args.results.name, "proofs": exported}, indent=1) + "\n",
                           encoding="utf-8", newline="\n")
    for entry in exported:
        print(entry["dataset"], entry["line"], entry["exact_certificate"], entry.get("method"),
              entry.get("nonzero_dual_rows"), entry["wrong_mass"])


if __name__ == "__main__":
    main()
