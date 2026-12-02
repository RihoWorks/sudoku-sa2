"""Audit a saved dual and build selected degree-two rows on demand."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import json
from pathlib import Path
from random import Random
from time import perf_counter

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from sudoku_lp.lp_benchmark_external import exact_zero_dual, peak_memory
from sudoku_lp.lp_experiment import TOLERANCE
from sudoku_lp.lp_experiment_9x9 import build_matrix, candidate_label
from sudoku_lp.lp_experiment_quadratic_9x9 import build_quadratic_lift, candidate_list
from sudoku_lp.lp_experiment_rules_9x9 import decode


REFERENCE = artifact("lp_external_forum_line1_reduced.json")


@dataclass
class Rows:
    candidates: list
    groups: list
    original_groups: list
    memberships: list
    fixed: dict

    @classmethod
    def from_domains(cls, domains, *, matrix_builder=build_matrix):
        candidates = [item for item in candidate_list(domains) if len(domains[item[0]]) > 1]
        fixed = [item for item in candidate_list(domains) if len(domains[item[0]]) == 1]
        base, constraints = matrix_builder(candidates)
        fixed_matrix, _ = matrix_builder(fixed)
        active_rows = base.getnnz(axis=1) > 0
        if np.any(np.asarray(fixed_matrix.sum(axis=1)).ravel() + active_rows != 1):
            raise RuntimeError("Candidate rows cannot be separated from fixed cells")
        original_groups = np.flatnonzero(active_rows).tolist()
        groups = [tuple(base.getrow(row).indices.tolist()) for row in original_groups]
        return cls(candidates, groups, original_groups, [set(rows) for rows in constraints], dict(fixed))

    def keys(self):
        """Enumerate the old report's row order without allocating pair columns."""
        yield from ((None, group) for group in range(len(self.groups)))
        for anchor in range(len(self.candidates)):
            yield from self.anchor_keys(anchor)

    def anchor_keys(self, anchor):
        for group, members in enumerate(self.groups):
            if anchor not in members:
                yield anchor, group

    def terms(self, key):
        anchor, group = key
        if anchor is None:
            yield from ((candidate, 1) for candidate in self.groups[group])
            return
        yield anchor, -1
        for candidate in self.groups[group]:
            if self.memberships[candidate].isdisjoint(self.memberships[anchor]):
                yield (min(anchor, candidate), max(anchor, candidate)), 1

    def assemble(self, keys):
        """Create only the auxiliary columns reached by selected equations."""
        pairs = {}
        ri, ci, values = [], [], []
        for row, key in enumerate(keys):
            for column, coefficient in self.terms(key):
                if isinstance(column, tuple):
                    column = pairs.setdefault(column, len(self.candidates) + len(pairs))
                ri.append(row)
                ci.append(column)
                values.append(coefficient)
        matrix = coo_matrix((np.array(values, dtype=np.int64), (ri, ci)),
                            shape=(len(keys), len(self.candidates) + len(pairs))).tocsr()
        rhs = np.array([int(anchor is None) for anchor, _ in keys], dtype=np.int64)
        return matrix, rhs, pairs


def exact_feasible(rows, model, solution):
    matrix, rhs, pairs = model
    if any(solution[cell] != digit for cell, digit in rows.fixed.items()):
        raise RuntimeError("The completion disagrees with a fixed candidate")
    x = [int(solution[cell] == digit) for cell, digit in rows.candidates]
    rank_one = np.array(x + [x[a] * x[b] for a, b in pairs], dtype=np.int64)
    if not np.array_equal(matrix @ rank_one, rhs):
        raise RuntimeError("The reference completion has no rank-one lift")
    return np.array([value - 1 for value in x] + [0] * len(pairs), dtype=np.int64)


def strictly_positive_dual_slacks(matrix, rhs, cost, multipliers):
    if sum(y * int(b) for y, b in zip(multipliers, rhs)) != 0:
        raise RuntimeError("The dual has a nonzero objective")
    columns = matrix.tocsc()
    forced = set()
    for column, (low, high, upper) in enumerate(zip(columns.indptr[:-1], columns.indptr[1:], cost)):
        total = sum(multipliers[row] * int(value)
                    for row, value in zip(columns.indices[low:high], columns.data[low:high]))
        if total > int(upper):
            raise RuntimeError("The dual is infeasible")
        if total < int(upper):
            forced.add(column)
    return forced


def audit(rows, source, solution):
    count = source["lift"]["equalities"]
    stored = {int(row): Fraction(value) for row, value in source["lift"]["exact_zero_dual_nonzeros"]}
    keys = []
    multipliers = []
    rows_seen = 0
    for index, key in enumerate(rows.keys()):
        rows_seen += 1
        if index in stored:
            multipliers.append(stored[index])
            keys.append(key)
    if rows_seen != count or len(keys) != len(stored):
        raise RuntimeError("Stored dimensions do not match the row enumeration")
    model = rows.assemble(keys)
    cost = exact_feasible(rows, model, solution)
    matrix, rhs, pairs = model
    forced = strictly_positive_dual_slacks(matrix, rhs, cost, multipliers)
    # Omitted columns are absent from every retained row and have zero objective.
    anchors = Counter(anchor for anchor, _ in keys if anchor is not None)
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs")
    if not result.success or abs(result.fun) > TOLERANCE:
        raise RuntimeError("The restricted LP did not reproduce the bound")
    label = [candidate_label(*candidate) for candidate in rows.candidates]
    retained_by_anchor = {label[anchor]: [] for anchor in anchors}
    partners = {}
    forced_zero_partners = {}
    for anchor, group in keys:
        if anchor is not None:
            retained_by_anchor[label[anchor]].append(rows.original_groups[group])
    for a, b in sorted(pairs):
        partners.setdefault(label[a], []).append(label[b])
        if pairs[a, b] in forced:
            forced_zero_partners.setdefault(label[a], []).append(label[b])
    return {
        "rows": matrix.shape[0], "base_rows": int(rhs.sum()), "pair_variables": len(pairs),
        "nonzeros": matrix.nnz, "anchor_count": len(anchors), "matrix_bytes": matrix_bytes(matrix),
        "base_groups": [rows.original_groups[group] for anchor, group in keys if anchor is None],
        "groups_by_anchor": retained_by_anchor, "pair_partners": partners,
        "forced_zero_partners": forced_zero_partners,
        "pairs_forced_to_zero_by_strict_dual_slack": sum(column in forced for column in pairs.values()),
        "exact_zero_certificate": True,
    }


def per_row_violation(rows, anchor, point):
    # Full SA implies each y[a,b] <= x[b], so a row of compatible partners
    # whose combined x mass is too small proves this anchor cannot extend.
    for _, group in rows.anchor_keys(anchor):
        capacity = sum(point[member] for member in rows.groups[group]
                       if rows.memberships[member].isdisjoint(rows.memberships[anchor]))
        if capacity + TOLERANCE < point[anchor]:
            return True
    return False


def matrix_bytes(matrix):
    return matrix.data.nbytes + matrix.indices.nbytes + matrix.indptr.nbytes


def integral_completion(rows, point):
    x = np.round(point).astype(int)
    if not np.allclose(x, point, atol=TOLERANCE, rtol=0):
        return None
    if any(sum(x[candidate] for candidate in group) != 1 for group in rows.groups):
        raise RuntimeError("Rounded point is inconsistent with a Sudoku constraint")
    digits = dict(rows.fixed)
    digits.update((cell, digit) for index, (cell, digit) in enumerate(rows.candidates) if x[index] == 1)
    return tuple(digits[cell] for cell in sorted(digits))  # every cell of an n x n board


def conflict_neighborhoods(rows):
    neighbors = [set() for _ in rows.candidates]
    for group in rows.groups:
        for candidate in group:
            neighbors[candidate].update(group)
    for candidate, neighborhood in enumerate(neighbors):
        neighborhood.discard(candidate)
    return neighbors


def network_links(anchor, neighbors, cache):
    """Build the compatible-pair weights for one chosen anchor on demand."""
    if anchor not in cache:
        neighborhood = neighbors[anchor]
        weights = np.zeros(len(neighbors))
        if neighborhood:
            for other, adjacent in enumerate(neighbors):
                if other != anchor and other not in neighborhood and adjacent:
                    weights[other] = len(neighborhood & adjacent) / len(neighborhood | adjacent)
        cache[anchor] = weights
    return cache[anchor]


def extend_anchor_network(unused, selected, point, priority, neighbors, cache, budget, *, weighted_by_candidate):
    clipped = np.clip(point, 0, 1)
    partner_weight = 4 * clipped * (1 - clipped)
    contribution = np.zeros(len(point))
    for anchor in sorted(selected):
        contribution += network_links(anchor, neighbors, cache) * partner_weight[anchor]
    added = []
    remaining = list(unused)
    for _ in range(budget):
        scores = contribution * np.minimum(clipped, 1 - clipped) if weighted_by_candidate else contribution
        anchor = max(remaining, key=lambda a: (priority[a][0], scores[a], priority[a][2]))
        added.append(anchor)
        remaining.remove(anchor)
        contribution += network_links(anchor, neighbors, cache) * partner_weight[anchor]
    return added


def adaptive(rows, solution, *, batch, maximum, seed, selector="fractionality", diagnostic=None,
             record_selection=False):
    keys = [(None, group) for group in range(len(rows.groups))]
    selected = set()
    history = []
    uses_reference = solution is not None
    rng = Random(seed)
    scout_cost = [rng.randint(-100, 100) for _ in rows.candidates]
    certificate = None
    neighbors = conflict_neighborhoods(rows) if selector in ("network", "network_hybrid") else None
    conflicts = [sorted(group) for group in conflict_neighborhoods(rows)] if selector == "graph" else None
    network_cache = {}
    start = perf_counter()
    while True:
        model = rows.assemble(keys)
        matrix, rhs, pairs = model
        phase = "scout" if solution is None else "uniqueness"
        cost = (np.array(scout_cost + [0] * len(pairs)) if solution is None
                else exact_feasible(rows, model, solution))
        result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": 15})
        record = {"phase": phase, "anchors": len(selected), "rows": matrix.shape[0], "pair_variables": len(pairs),
                  "matrix_bytes": matrix_bytes(matrix), "status": int(result.status)}
        history.append(record)
        if not result.success:
            break
        point = result.x[:len(rows.candidates)]
        if solution is None:
            solution = integral_completion(rows, point)
            if solution is not None:
                record["found_integral_completion"] = True
                continue
        else:
            record["wrong_mass"] = max(0.0, float(-result.fun))
            if record["wrong_mass"] <= TOLERANCE:
                certificate = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost)
                record["exact_zero_certificate"] = certificate is not None
                if certificate is not None:
                    record["nonzero_dual_rows"] = len(certificate)
                if diagnostic is not None and certificate is None:
                    x = (cost[:len(rows.candidates)] == 0).astype(int)
                    rank_one = np.concatenate((x, [x[a] * x[b] for a, b in pairs]))
                    record["dual_diagnostic"] = diagnostic(matrix, rhs, cost, result.eqlin.marginals, rank_one)
                break
        unused = [anchor for anchor in range(len(rows.candidates)) if anchor not in selected]
        budget = min(batch, maximum - len(selected), len(unused))
        if budget <= 0:
            break
        # Selection only reads the current x point and the incidence pattern.
        fractionality = np.minimum(point, 1 - point)
        priority = {}
        for anchor in unused:
            value = fractionality[anchor]
            score = value if selector != "graph" else value * fractionality[conflicts[anchor]].sum()
            priority[anchor] = (per_row_violation(rows, anchor, point), score, value)
        if neighbors is None:
            added = sorted(unused, key=priority.get, reverse=True)[:budget]
        else:
            added = extend_anchor_network(unused, selected, point, priority, neighbors, network_cache, budget,
                                          weighted_by_candidate=selector == "network_hybrid")
        record["added_anchors"] = [candidate_label(*rows.candidates[a]) for a in added]
        record["added_with_capacity_violation"] = sum(priority[a][0] for a in added)
        if record_selection:
            record["added_anchor_weights"] = [float(point[anchor]) for anchor in added]
        for anchor in added:
            keys.extend(rows.anchor_keys(anchor))
        selected.update(added)
    return {"selection_uses_benchmark_reference_objective": uses_reference, "batch": batch, "anchor_limit": maximum,
            "scout_seed": None if uses_reference else seed,
            "solution": "".join(str(digit + 1) for digit in solution) if solution is not None else None,
            "zero_dual": certificate,
            "seconds": perf_counter() - start, "process_peak_bytes": peak_memory(), "rounds": history}


def full(rows, domains, solution):
    started = perf_counter()
    candidates, pairs, matrix, rhs = build_quadratic_lift(domains)
    if candidates != rows.candidates:
        raise RuntimeError("Direct model candidate indexing changed")
    build_seconds = perf_counter() - started
    cost = exact_feasible(rows, (matrix, rhs, pairs), solution)
    solve_start = perf_counter()
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": 15})
    return {"rows": matrix.shape[0], "pair_variables": len(pairs), "nonzeros": matrix.nnz,
            "matrix_bytes": matrix_bytes(matrix), "build_seconds": build_seconds,
            "solve_seconds": perf_counter() - solve_start, "seconds": perf_counter() - started,
            "process_peak_bytes": peak_memory(), "status": int(result.status),
            "wrong_mass": max(0.0, float(-result.fun)) if result.success else None}


def verify(rows, proof):
    archived = json.loads(proof.read_text(encoding="utf-8"))
    report = archived["result"]
    if archived["source"] != REFERENCE.name or report["zero_dual"] is None:
        raise RuntimeError("Expected an adaptive certificate for the archived board")
    by_label = {candidate_label(*candidate): index for index, candidate in enumerate(rows.candidates)}
    anchors = [by_label[label] for item in report["rounds"] for label in item.get("added_anchors", [])]
    if len(anchors) != len(set(anchors)):
        raise RuntimeError("The proof lists duplicate anchors")
    keys = [(None, group) for group in range(len(rows.groups))]
    for anchor in anchors:
        keys.extend(rows.anchor_keys(anchor))
    model = rows.assemble(keys)
    matrix, rhs, pairs = model
    cost = exact_feasible(rows, model, decode(report["solution"]))
    multipliers = [Fraction(0)] * len(rhs)
    certificate = {row: Fraction(value) for row, value in report["zero_dual"]}
    if len(certificate) != len(report["zero_dual"]) or any(not 0 <= row < len(rhs) for row in certificate):
        raise RuntimeError("The proof contains invalid dual row indices")
    for row, value in certificate.items():
        multipliers[row] = value
    strictly_positive_dual_slacks(matrix, rhs, cost, multipliers)
    # Restrict the proof again to its own nonzero dual support. Every column
    # missing from those equations has zero dual activity.
    support = rows.assemble([keys[row] for row in sorted(certificate)])
    support_cost = exact_feasible(rows, support, decode(report["solution"]))
    support_matrix, support_rhs, support_pairs = support
    strictly_positive_dual_slacks(support_matrix, support_rhs, support_cost,
                                  [certificate[row] for row in sorted(certificate)])
    return {"verified_without_solving_lp": True, "rows": len(keys), "pair_variables": len(pairs),
            "nonzero_dual_rows": len(certificate), "pair_variables_on_dual_support": len(support_pairs)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("audit", "adaptive", "blind", "full", "verify"))
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--anchors", type=int, default=64)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--selector", choices=("fractionality", "graph", "network", "network_hybrid"),
                        default="fractionality")
    parser.add_argument("--proof", type=Path)
    args = parser.parse_args()
    if args.batch < 1 or args.anchors < 0:
        parser.error("Batch must be positive and the anchor limit nonnegative")
    if args.mode == "verify" and args.proof is None:
        parser.error("The verify mode requires --proof")
    source = json.loads(REFERENCE.read_text(encoding="utf-8"))["results"][0]
    domains = [{int(digit) - 1 for digit in domain} for domain in source["lift"]["domains_after_certified_zeros"]]
    rows = Rows.from_domains(domains)
    started = perf_counter()
    if args.mode == "audit":
        result = audit(rows, source, decode(source["reference_solution"]))
        result["seconds"] = perf_counter() - started
        result["process_peak_bytes"] = peak_memory()
    elif args.mode == "full":
        result = full(rows, domains, decode(source["reference_solution"]))
    elif args.mode == "verify":
        result = verify(rows, args.proof)
    else:
        solution = decode(source["reference_solution"]) if args.mode == "adaptive" else None
        result = adaptive(rows, solution, batch=args.batch, maximum=args.anchors, seed=args.seed,
                          selector=args.selector)
        if result["solution"] is not None and result["solution"] != source["reference_solution"]:
            raise RuntimeError("The discovered completion disagrees with the archived solution")
    output = {"source": REFERENCE.name, "mode": args.mode, "projection_variables": len(rows.candidates),
                      "full_rows": source["lift"]["equalities"], "full_pair_variables": source["lift"]["pair_variables"],
                      "result": result}
    if args.selector != "fractionality":
        output["selector"] = args.selector
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
