"""Measure exact Sudoku proof supports against matched row samples."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
from random import Random
from statistics import mean

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_experiment import propagate
from sudoku_lp.lp_experiment_9x9 import DIGITS, PEERS, UNITS, candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, ROOT, Rows, adaptive, exact_feasible, strictly_positive_dual_slacks
from sudoku_lp.lp_experiment_quadratic_9x9 import build_quadratic_lift
from sudoku_lp.lp_experiment_rules_9x9 import decode, stronger_domains


ADAPTIVE_PROOFS = ("lp_adaptive_blind.json", "lp_adaptive_guided.json", "lp_adaptive_graph_pilot.json",
                   "lp_seed3_recovered_proof.json")
HOLDOUT_LINES = (3, 7, 8, 10, 11)
NULL_SEED = 291129
METRICS = ("pair_count", "same_unit_share", "same_digit_share", "mean_conflict_neighbor_jaccard",
           "reciprocal_count", "reciprocal_share", "largest_reciprocal_component")


def load(name):
    return json.loads(artifact(name).read_text(encoding="utf-8"))


def proof_keys(rows, proof):
    index = {candidate_label(*item): i for i, item in enumerate(rows.candidates)}
    anchors = [index[label] for step in proof["rounds"] for label in step.get("added_anchors", [])]
    return [(None, group) for group in range(len(rows.groups))] + [
        key for anchor in anchors for key in rows.anchor_keys(anchor)
    ]


class PairGraph:
    def __init__(self, rows):
        self.rows = rows
        conflicts = [{b for b, other in enumerate(rows.memberships) if a != b and groups & other}
                     for a, groups in enumerate(rows.memberships)]
        self.edges = {}
        attributes = []
        for a, b in combinations(range(len(rows.candidates)), 2):
            if b in conflicts[a]:
                continue
            cell_a, digit_a = rows.candidates[a]
            cell_b, digit_b = rows.candidates[b]
            union = conflicts[a] | conflicts[b]
            self.edges[a, b] = len(attributes)
            attributes.append((cell_b in PEERS[cell_a], digit_a == digit_b,
                               len(conflicts[a] & conflicts[b]) / len(union) if union else 0))
        self.endpoints = np.array(list(self.edges), dtype=int)
        self.attributes = np.array(attributes)
        self.encoded = {}

    def encode(self, key):
        if key not in self.encoded:
            anchor, _ = key
            self.encoded[key] = [(self.edges[pair], 1 << int(pair[1] == anchor))
                                 for pair, _ in self.rows.terms(key) if isinstance(pair, tuple)]
        return self.encoded[key]

    def mask(self, keys):
        directions = np.zeros(len(self.edges), dtype=np.uint8)
        entries = [item for key in keys for item in self.encode(key)]
        if entries:
            edges, bits = np.array(entries, dtype=np.int32).T
            np.bitwise_or.at(directions, edges, bits.astype(np.uint8))
        return directions

    def metrics(self, directions):
        active = directions > 0
        count = int(active.sum())
        if not count:
            return [0] * len(METRICS)
        locality, same_digit, common = self.attributes[active].mean(axis=0)
        reciprocal = directions == 3
        largest = 0
        if reciprocal.any():
            a, b = self.endpoints[reciprocal].T
            size = len(self.rows.candidates)
            graph = csr_matrix((np.ones(len(a)), (a, b)), shape=(size, size))
            _, labels = connected_components(graph, directed=False)
            largest = int(np.bincount(labels).max())
        reciprocal_count = int(reciprocal.sum())
        return [count, float(locality), float(same_digit), float(common), reciprocal_count,
                reciprocal_count / count, largest]


def strata(graph, keys, selected, matched):
    choices = defaultdict(list)
    counts = Counter()
    for key in keys:
        anchor, group = key
        if anchor is None:
            continue
        original = graph.rows.original_groups[group]
        signature = (anchor, original // 81, len(graph.encode(key))) if matched else None
        choices[signature].append(key)
        if key in selected:
            counts[signature] += 1
    return [(choices[key], count) for key, count in counts.items()]


def sample_strata(pools, rng):
    return [key for pool, count in pools for key in (pool if len(pool) == count else rng.sample(pool, count))]


def interval(observed, values):
    low, high = np.quantile(values, (0.05, 0.95))
    return {"observed": observed, "null_mean": mean(values), "null_p05": float(low), "null_p95": float(high)}


def thin(mask, count, rng):
    indices = np.flatnonzero(mask).tolist()
    if len(indices) < count:
        raise RuntimeError("Cannot thin a null sample to the observed pair count")
    return np.array(sorted(rng.sample(indices, count)), dtype=np.int32)


def verify_and_select(rows, keys, dual, solution):
    if any(not 0 <= row < len(keys) for row, _ in dual):
        raise RuntimeError("Invalid dual row index")
    selected = {keys[row]: Fraction(value) for row, value in dual}
    if len(selected) != len(dual) or not all(selected.values()):
        raise RuntimeError("Unexpected duplicate or zero dual rows")
    model = rows.assemble(list(selected))
    cost = exact_feasible(rows, model, solution)
    matrix, rhs, _ = model
    strictly_positive_dual_slacks(matrix, rhs, cost, list(selected.values()))
    return set(selected)


def measure(name, graph, keys, dual, solution, samples, rng):
    selected = verify_and_select(graph.rows, keys, dual, solution)
    actual = graph.mask(selected)
    observed = graph.metrics(actual)
    matched_samples, comparisons = [], {}
    for matched in (False, True):
        pools = strata(graph, keys, selected, matched)
        stats = []
        for _ in range(samples):
            directions = graph.mask(sample_strata(pools, rng))
            stats.append(graph.metrics(directions))
            if matched:
                matched_samples.append(directions > 0)
        comparisons["anchor_family_pair_count_matched" if matched else "row_count_only"] = {
            metric: interval(value, [other[index] for other in stats])
            for index, (metric, value) in enumerate(zip(METRICS, observed))
        }
    report = {"name": name, "parent_rows": len(keys), "support_rows": len(selected),
              "support_base_rows": sum(anchor is None for anchor, _ in selected),
              "support_anchors": len({anchor for anchor, _ in selected if anchor is not None}),
              "metrics": comparisons}
    return report, actual > 0, matched_samples


def tdoku(samples, rng):
    source = load(REFERENCE.name)["results"][0]
    rows = Rows.from_domains([{int(digit) - 1 for digit in domain}
                              for domain in source["lift"]["domains_after_certified_zeros"]])
    graph = PairGraph(rows)
    solution = decode(source["reference_solution"])
    cases = [("full_archived", list(rows.keys()), source["lift"]["exact_zero_dual_nonzeros"])]
    for name in ADAPTIVE_PROOFS:
        proof = load(name)["result"]
        cases.append((name, proof_keys(rows, proof), proof["zero_dual"]))
    measured = [measure(name, graph, keys, dual, solution, samples, rng) for name, keys, dual in cases]
    overlaps = []
    thinned = [[thin(mask, int(actual.sum()), rng) for mask in null] for _, actual, null in measured]
    for index_a, index_b in combinations(range(len(measured)), 2):
        report_a, actual_a, null_a = measured[index_a]
        report_b, actual_b, null_b = measured[index_b]
        intersection = int((actual_a & actual_b).sum())
        expected = [int((a & b).sum()) for a, b in zip(null_a, null_b)]
        overlaps.append({"proofs": [report_a["name"], report_b["name"]],
                         "jaccard": interval(intersection / int((actual_a | actual_b).sum()), [
                             common / int((a | b).sum()) for common, a, b in zip(expected, null_a, null_b)
                         ]),
                         "shared_pairs": interval(intersection, expected),
                         "shared_pairs_after_matching_pair_counts": interval(intersection, [
                             len(np.intersect1d(a, b, assume_unique=True))
                             for a, b in zip(thinned[index_a], thinned[index_b])
                         ])})
    return {"eligible_pairs": len(graph.edges), "proofs": [result[0] for result in measured], "overlaps": overlaps}


def domains_for(givens):
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    return stronger_domains(propagate(clues, units=UNITS, peers=PEERS, digits=DIGITS), use_matching=True)


def full_certificate(rows, domains, solution):
    candidates, pairs, matrix, rhs = build_quadratic_lift(domains)
    if candidates != rows.candidates:
        raise RuntimeError("Candidate indices differ between full and sparse construction")
    cost = exact_feasible(rows, (matrix, rhs, pairs), solution)
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": 10})
    if not result.success or abs(result.fun) > 1e-7:
        return None
    return exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost)


def transfer(rows, case, graph):
    run = adaptive(rows, None, batch=8, maximum=32, seed=0)
    last = run["rounds"][-1]
    if run["solution"] is not None and run["solution"] != case["reference_solution"]:
        raise RuntimeError("Blind discovery disagrees with an independently checked solution")
    answer = {"solution_found": run["solution"] is not None, "exact_dual": run["zero_dual"] is not None,
              "anchors": last["anchors"], "constructed_pairs": last["pair_variables"], "last_status": last["status"]}
    if run["zero_dual"] is not None:
        selected = verify_and_select(rows, proof_keys(rows, run), run["zero_dual"], decode(run["solution"]))
        answer["support_pairs"] = int((graph.mask(selected) > 0).sum())
        answer["support_rows"] = len(selected)
        answer["proof"] = {"solution": run["solution"], "zero_dual": run["zero_dual"],
                           "rounds": [{"added_anchors": step.get("added_anchors", [])} for step in run["rounds"]]}
    return answer


def holdout(samples, rng, run_transfer):
    cases = []
    for case in load("lp_external_hardest.json")["results"]:
        name = case["line"]
        if name not in HOLDOUT_LINES:
            continue
        domains = domains_for(decode(case["givens"]))
        rows = Rows.from_domains(domains)
        graph = PairGraph(rows)
        solution = decode(case["reference_solution"])
        dual = full_certificate(rows, domains, solution)
        result = {"norvig_hardest_line": name, "exact_dual": dual is not None, "eligible_pairs": len(graph.edges)}
        if dual is not None:
            analysis, _, _ = measure(f"hardest_{name}", graph, list(rows.keys()), dual, solution, samples, rng)
            result.update(analysis)
            result["full_model_zero_dual"] = dual
        if run_transfer:
            result["blind_transfer"] = transfer(rows, case, graph)
        cases.append(result)
    return cases


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=100)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--output", type=artifact)
    args = parser.parse_args()
    if args.samples < 1:
        parser.error("At least one null sample is required")
    rng = Random(NULL_SEED)
    output = json.dumps({"null_seed": NULL_SEED, "null_samples_per_proof": args.samples,
                         "tdoku": tdoku(args.samples, rng), "holdout": holdout(args.samples, rng, args.transfer)}, indent=2)
    if args.output is None:
        print(output)
    else:
        args.output.write_text(output + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
