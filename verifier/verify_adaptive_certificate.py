"""Verify the exported Sudoku proof with only the Python standard library."""

from fractions import Fraction
import json
from pathlib import Path
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def groups_for(cell, digit):
    row, col = divmod(cell, 9)
    box = 3 * (row // 3) + col // 3
    return {cell, 81 + 9 * row + digit, 162 + 9 * col + digit, 243 + 9 * box + digit}


def columns_of(domains):
    return [(cell, digit) for cell, domain in enumerate(domains) for digit in sorted(domain)]


def sparse_dual(entries, size):
    values = {row: Fraction(value) for row, value in entries}
    require(len(values) == len(entries) and all(0 <= row < size for row in values), "Invalid dual indices")
    return values


def check_base_dual(columns, entries, targets):
    dual = sparse_dual(entries, 324)
    for cell, digit in columns:
        value = sum(dual.get(row, 0) for row in groups_for(cell, digit))
        require(value <= -int((cell, digit) in targets), "Base dual violates a column bound")
    return sum(dual.values())


def check_preprocessing(proof, base_path):
    givens = proof["givens"]
    require(len(givens) == 81 and all(symbol in ".123456789" for symbol in givens), "Invalid givens")
    start = [{int(value) - 1} if value != "." else set(range(9)) for value in givens]
    strong = [set(domain) for domain in proof["strong_domains"]]
    require(len(strong) == 81 and all(new and new <= old for old, new in zip(start, strong)), "Invalid strong domains")
    removed = {(cell, digit) for cell, (old, new) in enumerate(zip(start, strong)) for digit in old - new}
    columns = columns_of(start)
    height, width, entries = read_matrix(base_path)
    expected = {(group, index): 1 for index, item in enumerate(columns) for group in groups_for(*item)}
    require((height, width) == (324, len(columns)) and entries == expected, "Base matrix changed")
    require(check_base_dual(columns, proof["strong_dual"], removed) == 0, "Strong dual is not zero")
    count = 0
    for batch in proof["conditional_passes"]:
        columns = columns_of(strong)
        targets = set()
        for step in batch:
            target = tuple(step["candidate"])
            require(target in columns and target not in targets, "Invalid conditioning target")
            require(check_base_dual(columns, step["dual"], {target}) > -1, "Conditioning bound is not strict")
            targets.add(target)
        for cell, digit in targets:
            strong[cell].remove(digit)
        require(all(strong), "Empty conditioned domain")
        count += len(targets)
    return strong, len(removed), count


def read_matrix(path):
    with path.open(encoding="ascii") as stream:
        require(stream.readline().strip() == "%%MatrixMarket matrix coordinate integer general", "Invalid matrix format")
        height, width, count = map(int, stream.readline().split())
        entries = {}
        for line in stream:
            row, col, value = map(int, line.split())
            require(1 <= row <= height and 1 <= col <= width and value in (-1, 1), "Invalid matrix coordinate")
            require((row - 1, col - 1) not in entries, "Duplicate coordinate")
            entries[row - 1, col - 1] = value
    require(len(entries) == count, "Matrix nonzero count changed")
    return height, width, entries


def expected_matrix(proof, domains):
    candidates = [item for item in columns_of(domains) if len(domains[item[0]]) > 1]
    require(candidates == [tuple(item) for item in proof["projection_columns"]], "Projection columns changed")
    memberships = [groups_for(*item) for item in candidates]
    active_groups = set().union(*memberships)
    fixed_groups = [group for cell, domain in enumerate(domains) if len(domain) == 1
                    for group in groups_for(cell, next(iter(domain)))]
    require(len(fixed_groups) == len(set(fixed_groups)) and active_groups.isdisjoint(fixed_groups)
            and active_groups | set(fixed_groups) == set(range(324)), "Fixed groups do not separate cleanly")
    pairs = {tuple(pair): index for index, pair in enumerate(proof["pair_columns"], start=len(candidates))}
    require(len(pairs) == len(proof["pair_columns"]), "Duplicate pair column")
    entries = {}
    expected_rhs = []
    used_pairs = set()
    for row, (anchor, group) in enumerate(proof["rows"]):
        require(0 <= group < 324, "Invalid original group")
        partners = [i for i, groups in enumerate(memberships) if group in groups]
        require(bool(partners), "Row has no active candidates")
        expected_rhs.append(int(anchor is None))
        if anchor is None:
            for i in partners:
                entries[row, i] = 1
        else:
            require(0 <= anchor < len(candidates) and anchor not in partners, "Invalid anchor row")
            entries[row, anchor] = -1
            for i in partners:
                if memberships[anchor].isdisjoint(memberships[i]):
                    pair = tuple(sorted((anchor, i)))
                    entries[row, pairs[pair]] = 1
                    used_pairs.add(pair)
    require(used_pairs == pairs.keys(), "Unused pair column")
    require(expected_rhs == proof["rhs"], "Right-hand side changed")
    return candidates, entries


def rank(rows):
    """Rank of a list of Fraction rows (Gaussian elimination, exact)."""
    rows = [list(row) for row in rows if any(row)]
    found = 0
    width = len(rows[0]) if rows else 0
    for col in range(width):
        pivot = next((i for i in range(found, len(rows)) if rows[i][col] != 0), None)
        if pivot is None:
            continue
        rows[found], rows[pivot] = rows[pivot], rows[found]
        head = rows[found]
        for i in range(found + 1, len(rows)):
            if rows[i][col] != 0:
                factor = rows[i][col] / head[col]
                rows[i] = [a - factor * b for a, b in zip(rows[i], head)]
        found += 1
    return found


def completion(text, domains):
    digits = [int(symbol) - 1 for symbol in text]
    require(len(digits) == 81 and all(digit in domain for digit, domain in zip(digits, domains)), "Invalid completion")
    group_counts = [0] * 324
    for cell, digit in enumerate(digits):
        for group in groups_for(cell, digit):
            group_counts[group] += 1
    require(group_counts == [1] * 324, "Completion is not a Sudoku solution")
    return digits


def verify_count(proof, path, domains, propagated, conditioned):
    """Format 2: the givens have exactly len(solutions) Sudoku solutions (see docs/ADAPTIVE_CERTIFICATE.md)."""
    require(proof.get("claim") == "count", "Unsupported claim")
    texts = proof["solutions"]
    require(len(texts) >= 1 and len(set(texts)) == len(texts), "Solutions are missing or repeated")
    candidates, expected = expected_matrix(proof, domains)
    height, width, entries = read_matrix(path.with_name(proof["matrix"]))
    require(entries == expected and height == len(proof["rows"]) and
            width == len(candidates) + len(proof["pair_columns"]), "Matrix differs from the Sudoku equations")
    n = len(candidates)
    rhs = proof["rhs"]
    points = []
    for text in texts:
        digits = completion(text, domains)
        x = [int(digits[cell] == digit) for cell, digit in candidates]
        rank_one = x + [x[a] * x[b] for a, b in proof["pair_columns"]]
        rows_value = [0] * height
        for (row, col), value in entries.items():
            rows_value[row] += value * rank_one[col]
        require(rows_value == rhs, "Rank-one solution violates an equality")
        points.append(x)
    # Every check: c . x >= beta on P, proved by M^T y <= (c, 0) and b . y >= beta.
    valid = []
    for check in proof["checks"]:
        cost = [0] * n
        for col, value in check["cost"]:
            require(0 <= col < n and cost[col] == 0 and isinstance(value, int) and value != 0, "Invalid check cost")
            cost[col] = value
        beta = check["beta"]
        require(isinstance(beta, int), "Invalid check bound")
        dual = sparse_dual(check["dual"], height)
        columns = [0] * width
        for (row, col), value in entries.items():
            if row in dual:
                columns[col] += value * dual[row]
        require(all(left <= right for left, right in zip(columns, cost + [0] * (width - n))),
                "Check dual violates a column bound")
        require(sum(dual.get(row, 0) * value for row, value in enumerate(rhs)) >= beta, "Check dual bound too weak")
        valid.append((tuple(cost), beta))
    # The hull argument, derived here from the verified inequalities only.
    k = len(points)
    union = sorted({j for x in points for j in range(n) if x[j]})
    outside = [j for j in range(n) if j not in set(union)]
    if outside:
        support = tuple(-int(j in set(outside)) for j in range(n))
        require((support, 0) in valid, "No support check: candidates outside the solutions are not shown to be 0")
    restrict = lambda vector: [Fraction(vector[j]) for j in union]  # noqa: E731
    origin = restrict(points[0])
    directions = [[a - b for a, b in zip(restrict(x), origin)] for x in points[1:]]
    require(rank(directions) == k - 1, "Solutions are not affinely independent (only simplex hulls are supported)")
    equations = []
    for row, (anchor, group) in enumerate(proof["rows"]):
        if anchor is None:
            equations.append([Fraction(int(entries.get((row, j), 0))) for j in union])
    pairs = set(valid)
    for cost, beta in valid:
        if (tuple(-v for v in cost), -beta) in pairs:
            equations.append(restrict(cost))
    require(rank(equations) == len(union) - (k - 1), "Equalities on P do not cut out the affine hull of the solutions")
    for i in range(k if k > 1 else 0):  # k = 1: aff(S) is the point itself
        require(any(all(sum(c * x for c, x in zip(cost, points[j])) == beta for j in range(k) if j != i) and
                    sum(c * x for c, x in zip(cost, points[i])) > beta for cost, beta in valid),
                f"No facet inequality separates solution {i + 1} from the others")
    print(f"Verified {propagated} propagation eliminations, {conditioned} conditional eliminations, "
          f"{len(valid)} exact {height} × {width} LP checks: exactly {k} solutions.")


def verify(path):
    proof = json.loads(path.read_text(encoding="utf-8"))
    require(proof["format_version"] in (1, 2), "Unsupported certificate format")
    if proof["format_version"] == 2:
        domains, propagated, conditioned = check_preprocessing(proof, path.with_name(proof["base_matrix"]))
        verify_count(proof, path, domains, propagated, conditioned)
        return
    domains, propagated, conditioned = check_preprocessing(proof, path.with_name(proof["base_matrix"]))
    solution = [int(digit) - 1 for digit in proof["solution"]]
    require(len(solution) == 81 and all(digit in domain for digit, domain in zip(solution, domains)), "Invalid completion")
    group_counts = [0] * 324
    for cell, digit in enumerate(solution):
        for group in groups_for(cell, digit):
            group_counts[group] += 1
    require(group_counts == [1] * 324, "Completion is not a Sudoku solution")
    candidates, expected = expected_matrix(proof, domains)
    height, width, entries = read_matrix(path.with_name(proof["matrix"]))
    require(entries == expected and height == len(proof["rows"]) and
            width == len(candidates) + len(proof["pair_columns"]), "Matrix differs from the Sudoku equations")
    x = [int(solution[cell] == digit) for cell, digit in candidates]
    rank_one = x + [x[a] * x[b] for a, b in proof["pair_columns"]]
    objective = [value - 1 for value in x] + [0] * len(proof["pair_columns"])
    require(objective == proof["objective"], "Objective differs from the wrong-candidate test")
    rhs = proof["rhs"]
    dual = sparse_dual(proof["dual"], height)
    primal_rows = [0] * height
    dual_columns = [0] * width
    for (row, col), value in entries.items():
        primal_rows[row] += value * rank_one[col]
        dual_columns[col] += value * dual.get(row, 0)
    require(primal_rows == rhs, "Rank-one solution violates an equality")
    require(all(left <= right for left, right in zip(dual_columns, objective)), "Lift dual violates a column bound")
    require(sum(dual.get(row, 0) * value for row, value in enumerate(rhs)) == 0, "Lift dual objective is nonzero")
    print(f"Verified {propagated} propagation eliminations, {conditioned} conditional eliminations, and the exact {height} × {width} LP proof.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "certificates" / "adaptive_certificate.json")
