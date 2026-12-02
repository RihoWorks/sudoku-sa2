"""Verify the exported Sudoku proof with only the Python standard library.

Exit status: 0 VALID (the claim is proved), 1 INVALID (the package or its proof is malformed or
wrong: every such case raises ValueError), 2 ERROR (an unexpected exception, i.e. a bug in this
verifier; the package is then neither accepted nor rejected).
"""

from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import re
import sys
import traceback


def require(condition, message):
    if not condition:
        raise ValueError(message)


RATIONAL = re.compile(r"-?[0-9]+(/[0-9]+)?")


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def int_list(value, size=None):
    return isinstance(value, list) and (size is None or len(value) == size) and all(is_int(v) for v in value)


def rational_text(text):
    """An exact rational written as "p" or "p/q" with q > 0 (no floats, no zero denominator)."""
    if not isinstance(text, str) or RATIONAL.fullmatch(text) is None:
        return False
    _, slash, denominator = text.partition("/")
    return not slash or int(denominator) > 0


def dual_entries(value):
    """A sparse dual: [[row, "p/q"], ...] with integer rows."""
    return isinstance(value, list) and all(
        isinstance(entry, list) and len(entry) == 2 and is_int(entry[0]) and rational_text(entry[1])
        for entry in value)


def file_name(value):
    return (isinstance(value, str) and bool(value) and value not in (".", "..")
            and not any(ch in value for ch in "/\\:\0"))


SYMBOLS = "123456789ABCDEFGHIJKLMNOP"
SIZES = (4, 9, 16, 25)  # n x n boards with sqrt(n) x sqrt(n) boxes; packages without "size" are 9 x 9


def check_schema(proof):
    """Every field the verifier reads must have the expected type, so that a malformed package is
    rejected with ValueError before any arithmetic (and never crashes with another exception)."""
    require(isinstance(proof, dict), "Package is not a JSON object")
    version = proof.get("format_version")
    require(is_int(version) and version in (1, 2), "Unsupported certificate format")
    common = ["givens", "strong_domains", "strong_dual", "conditional_passes", "base_matrix", "matrix",
              "projection_columns", "pair_columns", "rows", "rhs"]
    extra = ["solution", "objective", "dual"] if version == 1 else ["claim", "solutions", "checks"]
    missing = [key for key in common + extra if key not in proof]
    require(not missing, f"Missing fields: {missing}")
    require("size" not in proof or (is_int(proof["size"]) and proof["size"] in SIZES), "Unsupported board size")
    require(isinstance(proof["givens"], str), "Invalid givens")
    require(isinstance(proof["strong_domains"], list) and all(int_list(d) for d in proof["strong_domains"]),
            "Invalid strong domains")
    require(dual_entries(proof["strong_dual"]), "Invalid strong dual")
    passes = proof["conditional_passes"]
    require(isinstance(passes, list) and all(
        isinstance(batch, list) and all(isinstance(step, dict) and int_list(step.get("candidate"), 2)
                                        and dual_entries(step.get("dual")) for step in batch)
        for batch in passes), "Invalid conditional passes")
    require(file_name(proof["base_matrix"]) and file_name(proof["matrix"]), "Invalid matrix file name")
    require(isinstance(proof["projection_columns"], list) and all(int_list(c, 2) for c in proof["projection_columns"]),
            "Invalid projection columns")
    require(isinstance(proof["pair_columns"], list) and all(int_list(c, 2) and c[0] < c[1] for c in proof["pair_columns"]),
            "Invalid pair columns (each must be [a, b] with integers a < b)")
    require(isinstance(proof["rows"], list) and all(
        isinstance(row, list) and len(row) == 2 and (row[0] is None or is_int(row[0])) and is_int(row[1])
        for row in proof["rows"]), "Invalid rows")
    require(int_list(proof["rhs"]), "Invalid right-hand side")
    if version == 1:
        require(isinstance(proof["solution"], str), "Invalid solution")
        require(int_list(proof["objective"]), "Invalid objective")
        require(dual_entries(proof["dual"]), "Invalid lift dual")
    else:
        require(isinstance(proof["solutions"], list) and all(isinstance(s, str) for s in proof["solutions"]),
                "Invalid solutions")
        require(isinstance(proof["checks"], list) and all(
            isinstance(c, dict) and is_int(c.get("beta")) and dual_entries(c.get("dual"))
            and isinstance(c.get("cost"), list) and all(int_list(e, 2) for e in c["cost"])
            for c in proof["checks"]), "Invalid checks")


def groups_for(cell, digit, size):
    """Base-matrix rows of a candidate: its cell, then one row per (unit, digit) with units ordered
    rows, columns, boxes. For size 9: {cell, 81 + 9 row + d, 162 + 9 col + d, 243 + 9 box + d}."""
    row, col = divmod(cell, size)
    side = SIZES.index(size) + 2
    box = side * (row // side) + col // side
    cells = size * size
    return {cell, cells + size * row + digit, 2 * cells + size * col + digit, 3 * cells + size * box + digit}


def columns_of(domains):
    return [(cell, digit) for cell, domain in enumerate(domains) for digit in sorted(domain)]


def sparse_dual(entries, size):
    values = {row: Fraction(value) for row, value in entries}
    require(len(values) == len(entries) and all(0 <= row < size for row in values), "Invalid dual indices")
    return values


def check_base_dual(columns, entries, targets, size):
    dual = sparse_dual(entries, 4 * size * size)
    for cell, digit in columns:
        value = sum(dual.get(row, 0) for row in groups_for(cell, digit, size))
        require(value <= -int((cell, digit) in targets), "Base dual violates a column bound")
    return sum(dual.values())


def check_preprocessing(proof, base_path, size):
    givens = proof["givens"]
    symbols = SYMBOLS[:size]
    require(len(givens) == size * size and all(symbol in "." + symbols for symbol in givens), "Invalid givens")
    start = [{symbols.index(value)} if value != "." else set(range(size)) for value in givens]
    strong = [set(domain) for domain in proof["strong_domains"]]
    require(len(strong) == size * size and all(new and new <= old for old, new in zip(start, strong)),
            "Invalid strong domains")
    removed = {(cell, digit) for cell, (old, new) in enumerate(zip(start, strong)) for digit in old - new}
    columns = columns_of(start)
    height, width, entries = read_matrix(base_path)
    expected = {(group, index): 1 for index, item in enumerate(columns) for group in groups_for(*item, size)}
    require((height, width) == (4 * size * size, len(columns)) and entries == expected, "Base matrix changed")
    require(check_base_dual(columns, proof["strong_dual"], removed, size) == 0, "Strong dual is not zero")
    count = 0
    for batch in proof["conditional_passes"]:
        columns = columns_of(strong)
        targets = set()
        for step in batch:
            target = tuple(step["candidate"])
            require(target in columns and target not in targets, "Invalid conditioning target")
            require(check_base_dual(columns, step["dual"], {target}, size) > -1, "Conditioning bound is not strict")
            targets.add(target)
        for cell, digit in targets:
            strong[cell].remove(digit)
        require(all(strong), "Empty conditioned domain")
        count += len(targets)
    return strong, len(removed), count


def read_matrix(path):
    require(path.is_file(), f"Matrix file {path.name} is missing")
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


def expected_matrix(proof, domains, size):
    candidates = [item for item in columns_of(domains) if len(domains[item[0]]) > 1]
    require(candidates == [tuple(item) for item in proof["projection_columns"]], "Projection columns changed")
    memberships = [groups_for(*item, size) for item in candidates]
    group_columns = {}
    for column, groups in enumerate(memberships):
        for group in groups:
            group_columns.setdefault(group, []).append(column)
    active_groups = group_columns.keys()
    fixed_groups = [group for cell, domain in enumerate(domains) if len(domain) == 1
                    for group in groups_for(cell, next(iter(domain)), size)]
    require(len(fixed_groups) == len(set(fixed_groups)) and active_groups.isdisjoint(fixed_groups)
            and active_groups | set(fixed_groups) == set(range(4 * size * size)), "Fixed groups do not separate cleanly")
    pairs = {tuple(pair): index for index, pair in enumerate(proof["pair_columns"], start=len(candidates))}
    require(len(pairs) == len(proof["pair_columns"]), "Duplicate pair column")
    entries = {}
    expected_rhs = []
    used_pairs = set()
    for row, (anchor, group) in enumerate(proof["rows"]):
        require(0 <= group < 4 * size * size, "Invalid original group")
        partners = group_columns.get(group, ())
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
                    require(pair in pairs, f"Missing required pair column {pair}")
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


def eliminate(rows, width):
    """Exact reduced row echelon form; returns (rows, pivot columns)."""
    rows = [list(row) for row in rows]
    pivots = []
    for col in range(width):
        found = len(pivots)
        pivot = next((i for i in range(found, len(rows)) if rows[i][col] != 0), None)
        if pivot is None:
            continue
        rows[found], rows[pivot] = rows[pivot], rows[found]
        head = [value / rows[found][col] for value in rows[found]]
        rows[found] = head
        for i in range(len(rows)):
            if i != found and rows[i][col] != 0:
                factor = rows[i][col]
                rows[i] = [a - factor * b for a, b in zip(rows[i], head)]
        pivots.append(col)
    return rows[:len(pivots)], pivots


def hull_facets(points):
    """All facets of conv(points) inside aff(points), as sets of indices of the points on them.

    Coordinates: x -> (x - x_0) restricted to pivot columns J of the direction rows, an affine
    isomorphism of aff(points) onto R^d. Every facet of the d-dimensional polytope contains d
    affinely independent points, so trying every d-subset finds all of them."""
    origin = points[0]
    directions = [[a - b for a, b in zip(x, origin)] for x in points]
    _, pivots = eliminate(directions[1:], len(origin))
    d = len(pivots)
    if d == 0:
        return 0, set()  # a single point has no facets
    coords = [[row[j] for j in pivots] for row in directions]
    facets = set()
    for subset in combinations(range(len(points)), d):
        base = coords[subset[0]]
        spanning = [[a - b for a, b in zip(coords[i], base)] for i in subset[1:]]
        reduced, free = eliminate(spanning, d)
        if len(free) != d - 1:
            continue  # not affinely independent
        missing = next(col for col in range(d) if col not in free)
        normal = [Fraction(0)] * d
        normal[missing] = Fraction(1)
        for row, col in zip(reduced, free):
            normal[col] = -row[missing]
        values = [sum(n * (a - b) for n, a, b in zip(normal, x, base)) for x in coords]
        if all(v >= 0 for v in values) or all(v <= 0 for v in values):
            facets.add(frozenset(i for i, v in enumerate(values) if v == 0))
    return d, facets


def completion(text, domains, size):
    symbols = SYMBOLS[:size]
    require(len(text) == size * size and all(symbol in symbols for symbol in text), "Invalid completion")
    digits = [symbols.index(symbol) for symbol in text]
    require(all(digit in domain for digit, domain in zip(digits, domains)), "Invalid completion")
    group_counts = [0] * (4 * size * size)
    for cell, digit in enumerate(digits):
        for group in groups_for(cell, digit, size):
            group_counts[group] += 1
    require(group_counts == [1] * (4 * size * size), "Completion is not a Sudoku solution")
    return digits


def verify_count(proof, path, domains, propagated, conditioned, size):
    """Format 2: the givens have exactly len(solutions) Sudoku solutions (see docs/ADAPTIVE_CERTIFICATE.md)."""
    require(proof.get("claim") == "count", "Unsupported claim")
    texts = proof["solutions"]
    require(len(texts) >= 1 and len(set(texts)) == len(texts), "Solutions are missing or repeated")
    candidates, expected = expected_matrix(proof, domains, size)
    height, width, entries = read_matrix(path.with_name(proof["matrix"]))
    require(entries == expected and height == len(proof["rows"]) and
            width == len(candidates) + len(proof["pair_columns"]), "Matrix differs from the Sudoku equations")
    n = len(candidates)
    rhs = proof["rhs"]
    points = []
    for text in texts:
        digits = completion(text, domains, size)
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
    dimension, facets = hull_facets([restrict(x) for x in points])
    equations = []
    for row, (anchor, group) in enumerate(proof["rows"]):
        if anchor is None:
            equations.append([Fraction(int(entries.get((row, j), 0))) for j in union])
    pairs = set(valid)
    for cost, beta in valid:
        if (tuple(-v for v in cost), -beta) in pairs:
            equations.append(restrict(cost))
    require(rank(equations) == len(union) - dimension, "Equalities on P do not cut out the affine hull of the solutions")
    # Each facet of conv(S) needs a verified inequality tight on its solutions and strict on the
    # rest: on aff(S) it is then a positive multiple of the facet's own inequality.
    for facet in sorted(facets, key=sorted):  # dimension 0: no facets, aff(S) is the point itself
        require(any(all((sum(c * x for c, x in zip(cost, points[j])) == beta) == (j in facet) for j in range(k))
                    for cost, beta in valid),
                f"No inequality certifies the facet through solutions {sorted(i + 1 for i in facet)}")
    shape = "simplex" if dimension == k - 1 else f"{dimension}-dimensional polytope with {len(facets)} facets"
    print(f"Verified {propagated} propagation eliminations, {conditioned} conditional eliminations, "
          f"{len(valid)} exact {height} × {width} LP checks: exactly {k} solutions ({shape}).")


def verify(path):
    require(not path.is_dir(), f"Package path {path.name} is a directory")
    try:
        proof = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError) as error:
        raise ValueError(f"Package file {path.name} is missing or is not a file") from error
    except RecursionError as error:
        raise ValueError("Package JSON is nested too deeply") from error
    check_schema(proof)
    size = proof.get("size", 9)
    domains, propagated, conditioned = check_preprocessing(proof, path.with_name(proof["base_matrix"]), size)
    if proof["format_version"] == 2:
        verify_count(proof, path, domains, propagated, conditioned, size)
        return
    solution = completion(proof["solution"], domains, size)
    candidates, expected = expected_matrix(proof, domains, size)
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


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "certificates" / "adaptive_certificate.json"
    try:
        verify(path)
    except ValueError as error:
        print(f"INVALID: {error}")
        return 1
    except Exception:  # not a verdict on the package: a verifier bug, reported as such
        traceback.print_exc()
        print("ERROR: the verifier failed unexpectedly; the package is neither accepted nor rejected")
        return 2
    print("VALID")
    return 0


if __name__ == "__main__":
    sys.exit(main())
