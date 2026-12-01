"""Compute common-axis 2D projections of archived nested Sudoku LPs."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.lp_lookahead_warm import _Warm, _ok
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible
from verifier.verify_adaptive_certificate import check_preprocessing, verify

CERTIFICATES = ROOT / "certificates"
UNIQUE = CERTIFICATES / "adaptive_certificate.json"
TRIANGLE = "forum1106_187_minus_64_count_certificate.json"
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


def build(path, steps, samples, angles, all_points):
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
    model_data = []
    rng = np.random.default_rng(SEED)
    objectives = rng.normal(size=(samples, len(rows.candidates)))
    for step in steps:
        enabled = set(anchors[:step])
        model = rows.assemble([key for key in keys if key[0] is None or key[0] in enabled])
        if step == steps[-1]:
            for solution in solutions:
                exact_feasible(rows, model, [int(d)-1 for d in solution])
            sample = vectors
        else:
            sample = collect(rows, model, objectives)
        model_data.append((model, sample))
        print(path.stem, step, "anchors: samples ready", flush=True)

    origin = vectors.mean(axis=0)
    if len(vectors) > 1:
        fit = vectors
        axis_name = "PCA lahendite afiinses tasandis"
    else:
        fit = np.vstack([sample for _, sample in model_data])
        axis_name = "Ühine PCA juhuslike LP-sihtide punktidest"
    _, _, axes = np.linalg.svd(fit-fit.mean(axis=0), full_matrices=False)
    axes = axes[:2]
    axes *= np.sign(axes[np.arange(2), np.abs(axes).argmax(axis=1)])[:, None]
    radians = np.arange(angles) * 2 * np.pi / angles
    directions = np.column_stack((np.cos(radians), np.sin(radians)))
    solution_xy = (vectors-origin) @ axes.T
    stages, prior = [], None
    for step, (model, sample) in zip(steps, model_data, strict=True):
        exact = step == steps[-1]
        if exact:
            support_points = vectors
            supports = (solution_xy @ directions.T).max(axis=0)
        else:
            support_points = collect(rows, model, directions @ axes)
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
        stages.append({"anchors": step, "rows": model[0].shape[0], "pairs": len(model[2]),
                       "exact": exact, "samples": xy.round(8).tolist(), "inner": inner.round(8).tolist(),
                       "outer": outer.round(8).tolist(), "area": [lo, hi]})
        all_points[f"{path.stem}_{step}_samples"] = sample
        all_points[f"{path.stem}_{step}_support"] = support_points
        print(path.stem, step, "anchors area", lo, hi, flush=True)
    all_points[path.stem + "_candidates"] = np.array(rows.candidates)
    all_points[path.stem + "_axes"] = axes
    all_points[path.stem + "_origin"] = origin
    return {"id": "triangle" if len(vectors)>1 else "single", "axisName": axis_name,
            "certificateSha256": sha256(raw).hexdigest(),
            "solutions": solution_xy.round(8).tolist(), "stages": stages}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--angles", type=int, default=64)
    args = parser.parse_args()
    if args.samples < 3 or args.angles < 8 or args.angles % 4:
        parser.error("Use at least three samples and a multiple of four angles (at least eight)")
    points = {}
    with TemporaryDirectory() as work, ZipFile(ROOT / "demo/triangle-proof.zip") as archive:
        path = Path(work) / TRIANGLE
        path.write_bytes(archive.read(TRIANGLE))
        proof = json.loads(path.read_bytes())
        for key in ("base_matrix", "matrix"):
            name = Path(proof[key]).name
            path.with_name(name).write_bytes(archive.read(name))
        assert len(proof["solutions"]) == 3
        cases = [build(UNIQUE, (0, 8, 16, 24), args.samples, args.angles, points),
                 build(path, (0, 8, 24, 96), args.samples, args.angles, points)]
    data = {"angles": args.angles, "seed": SEED, "samples": args.samples, "cases": cases}
    (ROOT / "demo/geometry-data.js").write_bytes(
        ("globalThis.SUDOKU_GEOMETRY = " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n").encode())
    np.savez_compressed(ROOT / "demo/geometry-points.npz", **points)


if __name__ == "__main__":
    main()
