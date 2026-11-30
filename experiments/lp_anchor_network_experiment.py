"""Paired test of choosing fractional candidates or extending the selected network."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from sudoku_lp.analyze_adaptive_structure import METRICS, PairGraph, domains_for, load, proof_keys, verify_and_select
from sudoku_lp.lp_experiment import TOLERANCE
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, Rows, adaptive
from sudoku_lp.lp_experiment_rules_9x9 import decode


TOP95_LINES = (4, 5, 7, 8, 9)
SEED = 0
BATCH = 8
ANCHOR_LIMIT = 32
SELECTORS = ("fractionality", "network", "network_hybrid")


def run_variant(rows, graph, reference, selector):
    run = adaptive(rows, None, batch=BATCH, maximum=ANCHOR_LIMIT, seed=SEED, selector=selector,
                   record_selection=True)
    last = run["rounds"][-1]
    if run["solution"] is not None and run["solution"] != reference:
        raise RuntimeError("Blind solution disagrees with the independently checked reference")
    result = {"solution_found": run["solution"] is not None, "exact_dual": run["zero_dual"] is not None,
              "anchors": last["anchors"], "constructed_pairs": last["pair_variables"], "last_status": last["status"],
              "last_wrong_mass": last.get("wrong_mass"), "rounds": run["rounds"],
              "anchors_with_lp_weight_near_zero_or_one": sum(
                  min(value, 1 - value) <= TOLERANCE for step in run["rounds"]
                  for value in step.get("added_anchor_weights", [])
              )}
    if run["zero_dual"] is not None:
        keys = proof_keys(rows, run)
        support = verify_and_select(rows, keys, run["zero_dual"], decode(run["solution"]))
        result["support_rows"] = len(support)
        result["support_metrics"] = dict(zip(METRICS, graph.metrics(graph.mask(support))))
        result["proof"] = {"solution": run["solution"], "zero_dual": run["zero_dual"]}
    return result


def run_case(dataset, line, domains, source):
    rows = Rows.from_domains(domains)
    graph = PairGraph(rows)
    result = {"dataset": dataset, "line": line, "eligible_pairs": len(graph.edges), "runs": {}}
    for selector in SELECTORS:
        run = run_variant(rows, graph, source["reference_solution"], selector)
        result["runs"][selector] = run
        print(f"{dataset} #{line} {selector}: {run['anchors']} anchors; exact={run['exact_dual']}",
              file=sys.stderr, flush=True)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact)
    args = parser.parse_args()
    source = load(REFERENCE.name)["results"][0]
    frozen = [{int(digit) - 1 for digit in domain} for domain in source["lift"]["domains_after_certified_zeros"]]
    results = [run_case("tdoku_1106", 1, frozen, source)]
    top95 = [case for case in load("lp_external_top95.json")["results"] if case["line"] in TOP95_LINES]
    if tuple(case["line"] for case in top95) != TOP95_LINES:
        raise RuntimeError("The holdout sample changed")
    for case in top95:
        results.append(run_case("norvig_top95", case["line"], domains_for(decode(case["givens"])), case))
    report = json.dumps({"seed": SEED, "batch": BATCH, "anchor_limit": ANCHOR_LIMIT,
                         "exploratory_after_primary_comparison": ["network_hybrid"], "cases": results}, indent=2)
    if args.output is None:
        print(report)
    else:
        args.output.write_text(report + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
