"""Compute common-axis 2D projections of archived nested Sudoku LPs."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from highspy import Highs, HighsModelStatus
from scipy.optimize import linprog
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.lp_lookahead_warm import _Warm, _ok
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible
from verifier.verify_adaptive_certificate import check_preprocessing, verify

CERTIFICATES = ROOT / "certificates"
UNIQUE = CERTIFICATES / "adaptive_certificate.json"
TRIANGLE = "forum1106_187_minus_64_count_certificate.json"
DATA_PATH = ROOT / "demo/geometry-data.js"
POINTS_PATH = ROOT / "demo/geometry-points.npz"
DECLARATION = "globalThis.SUDOKU_GEOMETRY = "
SEED = 26012026
TOL = 1e-7


def hull(points):
    unique = np.unique(np.round(points, 10), axis=0)
    if len(unique) < 3 or np.linalg.matrix_rank(unique - unique[0], tol=TOL) < 2:
        return unique[[0, -1]] if len(unique) > 1 else unique
    return unique[ConvexHull(unique).vertices]


def area(points):
    x, y = points.T
    return abs(float(x @ np.roll(y, -1) - y @ np.roll(x, -1))) / 2


def outer_polygon(directions, supports):
    # Start with a box strictly enclosing the four cardinal supports.
    radius = max(np.abs(supports)) + 1
    polygon = np.array([[-radius, -radius], [radius, -radius], [radius, radius], [-radius, radius]])
    for direction, bound in zip(directions, supports, strict=True):
        bound += TOL
        clipped = []
        for u, v in zip(polygon, np.roll(polygon, -1, axis=0), strict=True):
            a, b = u @ direction - bound, v @ direction - bound
            if a <= 0:
                clipped.append(u)
            if (a <= 0) != (b <= 0):
                clipped.append(u + (v-u) * a / (a-b))
        polygon = np.array(clipped)
    return polygon


def collect(rows, model, objectives):
    matrix, rhs, _ = model
    n = len(rows.candidates)
    solver = _Warm(rows, model, np.zeros(matrix.shape[1]), 90)
    indices = np.arange(n, dtype=np.int32)
    points = []
    for cost in objectives:
        _ok(solver.highs.changeColsCost(n, indices, -cost))
        optimum = -solver._run()
        point = np.array(solver.highs.getSolution().col_value)
        if np.max(np.abs(matrix @ point - rhs)) > TOL or point.min() < -TOL:
            raise RuntimeError("Projected point fails the primal residual check")
        x = point[:n]
        if abs(x @ cost - optimum) > TOL:
            raise RuntimeError("Wrong support objective")
        points.append(x)
    return np.array(points)


def collect_ipm(model, objectives):
    """Use the interior-point solver without crossover for the larger prefixes."""
    matrix, rhs, _ = model
    solver = Highs()
    for key, value in (("output_flag", False), ("solver", "ipm"), ("threads", 1),
                       ("run_crossover", "off"), ("ipm_optimality_tolerance", 1e-10),
                       ("primal_feasibility_tolerance", 1e-8), ("dual_feasibility_tolerance", 1e-8)):
        _ok(solver.setOptionValue(key, value))
    n = matrix.shape[1]
    _ok(solver.addVars(n, np.zeros(n), np.full(n, solver.getInfinity())))
    rhs = np.asarray(rhs, dtype=float)
    _ok(solver.addRows(len(rhs), rhs, rhs, matrix.nnz, matrix.indptr, matrix.indices, matrix.data))
    indices = np.arange(objectives.shape[1], dtype=np.int32)
    points = []
    for direction in objectives:
        _ok(solver.clearSolver())
        _ok(solver.changeColsCost(len(indices), indices, -direction))
        _ok(solver.setOptionValue("time_limit", solver.getRunTime() + 40.0))
        _ok(solver.run())
        if solver.getModelStatus() == HighsModelStatus.kOptimal:
            solution = np.asarray(solver.getSolution().col_value)
        else:
            cost = np.zeros(n)
            cost[:len(indices)] = -direction
            fallback = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs-ipm",
                               options={"time_limit": 40})
            solution = fallback.x if fallback.success else None
        if solution is None or np.max(np.abs(matrix @ solution-rhs)) > TOL or solution.min() < -TOL:
            points.append(None)
        else:
            points.append(solution[:len(indices)])
    return points


def dense_triangle(stages, rows, keys, anchors, directions, axes, origin, solution_xy, points, stem):
    """Equal endpoint supports determine every intervening support by nesting."""
    costs = directions @ axes
    measurements = {}
    upper_bounds = {}
    by_step = {stage["anchors"]: stage for stage in stages}

    def support_values(feasible):
        return np.einsum("ij,ij->i", feasible-origin, costs)

    for step in by_step:
        feasible = points[f"{stem}_{step}_support"]
        if step == len(anchors):
            feasible = feasible[np.argmax(feasible @ costs.T, axis=0)]
        measurements[step] = feasible
        upper_bounds[step] = support_values(feasible)

    def scan(lo, hi):
        if lo+1 == hi:
            return
        upper = upper_bounds[lo]
        lower = support_values(measurements[hi])
        differing = (upper - lower) > TOL
        middle = (lo + hi) // 2
        for step in range(lo+1, hi) if not differing.any() else (middle,):
            enabled = set(anchors[:step])
            stage_keys = [key for key in keys if key[0] is None or key[0] in enabled]
            row_count = len(stage_keys)
            # Rows.terms gives the structurally present pair variables even when all
            # geometric bounds can be inherited from the tighter prefix.
            pair_count = len({c for key in stage_keys if key[0] is not None
                              for c, _ in rows.terms(key) if isinstance(c, tuple)})
            feasible = measurements[hi].astype(float, copy=True)
            measured = np.zeros(len(costs), dtype=bool)
            if differing.any():
                model = rows.assemble(stage_keys)
                direction_ids = np.flatnonzero(differing)
                for i, point in zip(direction_ids, collect_ipm(model, costs[differing]), strict=True):
                    if point is None:
                        continue
                    value = (point-origin) @ costs[i]
                    if lower[i]-TOL <= value <= upper[i]+TOL:
                        feasible[i] = point
                        measured[i] = True
            supports = support_values(feasible)
            if np.any(supports > upper+TOL) or np.any(supports < lower-TOL):
                raise RuntimeError(f"Intermediate support at {step} outside [{lo}, {hi}]: "
                                   f"above by {max(supports-upper):.3g}, below by {max(lower-supports):.3g}")
            bounds = np.where(measured, supports, upper)
            xy = (feasible-origin) @ axes.T
            inner = hull(np.vstack([xy, solution_xy]))
            outer = outer_polygon(directions, bounds)
            by_step[step] = {"anchors": step, "rows": row_count, "pairs": pair_count,
                            "exact": False, "samples": xy.round(8).tolist(), "inner": inner.round(8).tolist(),
                            "outer": outer.round(8).tolist(), "area": [area(inner), area(outer)],
                            "directDirections": int(measured.sum()),
                            "bracketedDirections": int((differing & ~measured).sum())}
            points[f"{stem}_{step}_samples"] = feasible
            points[f"{stem}_{step}_support"] = feasible
            measurements[step] = feasible
            upper_bounds[step] = bounds
            if differing.any():
                print(stem, step, "anchors", int(measured.sum()), "new support solves",
                      int((differing & ~measured).sum()), "bracketed", flush=True)
        if differing.any():
            scan(lo, middle)
            scan(middle, hi)

    for lo, hi in zip(stages, stages[1:]):
        scan(lo["anchors"], hi["anchors"])
    return [by_step[i] for i in sorted(by_step)]


def solve_round(task):
    rows, keys, anchors, step, objectives = task
    enabled = set(anchors[:step])
    model = rows.assemble([key for key in keys if key[0] is None or key[0] in enabled])
    points = collect(rows, model, objectives)
    return model[0].shape[0], len(model[2]), points


def build(path, steps, samples, angles, all_points, workers):
    verify(path)
    raw = path.read_bytes()
    proof = json.loads(raw)
    domains, _, _ = check_preprocessing(proof, path.with_name(proof["base_matrix"]))
    rows = Rows.from_domains(domains)
    solutions = proof.get("solutions") or [proof["solution"]]
    vectors = np.array([[int(int(s[c])-1 == d) for c, d in rows.candidates] for s in solutions])
    assert rows.candidates == [tuple(item) for item in proof["projection_columns"]]
    group_map = {g: i for i, g in enumerate(rows.original_groups)}
    keys = [(a, group_map[g]) for a, g in proof["rows"]]
    anchors = sorted({a for a, _ in keys if a is not None}, key=lambda a: next(
        i for i, (other, _) in enumerate(keys) if other == a))
    assert len(anchors) == steps[-1]
    rng = np.random.default_rng(SEED)
    objectives = rng.normal(size=(samples, len(rows.candidates)))
    final = rows.assemble(keys)
    for solution in solutions:
        exact_feasible(rows, final, [int(d)-1 for d in solution])

    origin = vectors.mean(axis=0)
    samples_by_step = {steps[-1]: vectors}
    if len(vectors) > 1:
        fit = vectors
        axis_name = "PCA in the affine plane of the solutions"
    else:
        for step in (0, 8, 16):
            _, _, sample = solve_round((rows, keys, anchors, step, objectives))
            samples_by_step[step] = sample
        fit = np.vstack(list(samples_by_step.values()))
        axis_name = "Common PCA of the points from random LP objectives"
    _, _, axes = np.linalg.svd(fit-fit.mean(axis=0), full_matrices=False)
    axes = axes[:2]
    axes *= np.sign(axes[np.arange(2), np.abs(axes).argmax(axis=1)])[:, None]
    radians = np.arange(angles) * 2 * np.pi / angles
    directions = np.column_stack((np.cos(radians), np.sin(radians)))
    solution_xy = (vectors-origin) @ axes.T
    stages, prior = [], None
    tasks = []
    for step in steps[:-1]:
        fresh = objectives[:8] if len(vectors) == 1 else objectives
        search = directions @ axes
        if step not in samples_by_step:
            search = np.vstack((fresh, search))
        tasks.append((rows, keys, anchors, step, search))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        measurements = list(pool.map(solve_round, tasks))
    measurements.append((final[0].shape[0], len(final[2]), vectors))
    for step, (nrows, npairs, measured) in zip(steps, measurements, strict=True):
        exact = step == steps[-1]
        sample = samples_by_step.get(step, measured[:-angles])
        if exact:
            support_points = vectors
            supports = (solution_xy @ directions.T).max(axis=0)
        else:
            support_points = measured[-angles:]
            supports = np.einsum("ij,ij->i", (support_points-origin) @ axes.T, directions)
        if prior is not None and np.max(supports - prior) > TOL:
            raise RuntimeError("Nested supports increased")
        if np.max(solution_xy @ directions.T - supports) > TOL:
            raise RuntimeError("A known solution exceeded a support")
        prior = supports
        xy = (sample-origin) @ axes.T
        inner = hull(np.vstack([xy, (support_points-origin) @ axes.T, solution_xy]))
        outer = inner if exact else outer_polygon(directions, supports)
        lo, hi = area(inner), area(outer)
        if lo > hi + TOL:
            raise RuntimeError("Inner polygon exceeds the outer polygon")
        stages.append({"anchors": step, "rows": nrows, "pairs": npairs,
                       "exact": exact, "samples": xy.round(8).tolist(), "inner": inner.round(8).tolist(),
                       "outer": outer.round(8).tolist(), "area": [lo, hi]})
        all_points[f"{path.stem}_{step}_samples"] = sample
        all_points[f"{path.stem}_{step}_support"] = support_points
        print(path.stem, step, "anchors area", lo, hi, flush=True)
    all_points[path.stem + "_candidates"] = np.array(rows.candidates)
    all_points[path.stem + "_axes"] = axes
    all_points[path.stem + "_origin"] = origin
    if len(vectors) == 3:
        stages = dense_triangle(stages, rows, keys, anchors, directions, axes, origin, solution_xy, all_points, path.stem)
    return {"id": "triangle" if len(vectors)>1 else "single", "axisName": axis_name,
            "certificateSha256": sha256(raw).hexdigest(),
            "solutions": solution_xy.round(8).tolist(), "stages": stages}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--angles", type=int, default=64)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--densify-triangle", action="store_true",
                        help="Reuse the saved projections and refine the three-solution board")
    args = parser.parse_args()
    if args.samples < 3 or args.angles < 8 or args.angles % 4:
        parser.error("Use at least three samples and a multiple of four angles (at least eight)")
    if args.workers < 1:
        parser.error("Use at least one worker")
    points = {}
    with TemporaryDirectory() as work, ZipFile(ROOT / "demo/triangle-proof.zip") as archive:
        path = Path(work) / TRIANGLE
        path.write_bytes(archive.read(TRIANGLE))
        proof = json.loads(path.read_bytes())
        for key in ("base_matrix", "matrix"):
            name = Path(proof[key]).name
            path.with_name(name).write_bytes(archive.read(name))
        assert len(proof["solutions"]) == 3
        if args.densify_triangle:
            data, points = refine_existing(path)
        else:
            cases = [build(UNIQUE, range(25), args.samples, args.angles, points, args.workers),
                     build(path, (0, 8, 24, 96), args.samples, args.angles, points, args.workers)]
            data = {"angles": args.angles, "seed": SEED, "samples": args.samples, "cases": cases}
    write_output(data, points)


def read_output():
    source = DATA_PATH.read_text(encoding="utf-8").strip()
    data = json.loads(source.removeprefix(DECLARATION).removesuffix(";"))
    with np.load(POINTS_PATH) as archive:
        return data, dict(archive)


def write_output(data, points):
    # A point feasible with more anchors is also feasible with fewer anchors.
    # Keep it in every less constrained inner hull to avoid sampling artefacts
    # in which an inner hull grows as anchors are added.
    stems = {"single": UNIQUE.stem, "triangle": Path(TRIANGLE).stem}
    for case in data["cases"]:
        stem = stems[case["id"]]
        origin, axes = points[stem+"_origin"], points[stem+"_axes"]
        inner = np.array(case["solutions"])
        for stage in reversed(case["stages"]):
            key = f"{stem}_{stage['anchors']}"
            found = np.vstack([points[key+"_samples"], points[key+"_support"]])
            inner = hull(np.vstack([inner, (found-origin) @ axes.T]))
            stage["area"][0] = area(inner)
            stage["inner"] = inner.round(8).tolist()
            if stage["area"][0] > stage["area"][1] + TOL:
                raise RuntimeError(f"Inner hull exceeds the directional envelope: {key}")
    DATA_PATH.write_bytes((DECLARATION + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n").encode())
    np.savez_compressed(POINTS_PATH, **points)


def refine_existing(path):
    verify(path)
    data, points = read_output()
    triangle = next(case for case in data["cases"] if case["id"] == "triangle")
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == triangle["certificateSha256"]
    proof = json.loads(raw)
    domains, _, _ = check_preprocessing(proof, path.with_name(proof["base_matrix"]))
    rows = Rows.from_domains(domains)
    group_map = {g: i for i, g in enumerate(rows.original_groups)}
    keys = [(a, group_map[g]) for a, g in proof["rows"]]
    anchors = list(dict.fromkeys(a for a, _ in keys if a is not None))
    stage_numbers = (0, 8, 24, 96)
    stage_refs = [stage for stage in triangle["stages"] if stage["anchors"] in stage_numbers]
    assert [stage["anchors"] for stage in stage_refs] == list(stage_numbers)
    radians = np.arange(data["angles"]) * 2 * np.pi / data["angles"]
    directions = np.column_stack((np.cos(radians), np.sin(radians)))
    stem = path.stem
    axes, origin = points[stem + "_axes"], points[stem + "_origin"]
    solution_xy = (points[f"{stem}_96_support"] - origin) @ axes.T
    triangle["stages"] = dense_triangle(stage_refs, rows, keys, anchors, directions,
                                        axes, origin, solution_xy, points, stem)
    return data, points


if __name__ == "__main__":
    main()
