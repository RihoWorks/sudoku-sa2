"""The low-variance doubling pipeline with exact proofs: 30 budget boards and two other collections (step 34).

Pre-registered before any result of this script was seen (step 34 of RESEARCH_LOG.md). By the
user's request no commit is made until the morning; the SHA-256 of this file is appended to
preregistration_hashes.txt before each stage, and the commits follow in the morning.

Pipeline per board, blind except for asserting that a self-found solution is the known one:
  1. 128 LP points of the base model with Gaussian objectives (seeds 0-127) -> C_ii, mu (step 33);
  2. ordering: var_low (smallest C_ii first) or lowvar_mid (mu in [0.1, 0.9] first, then by C_ii);
  3. models of the first 64, 96, 128 anchors, then all candidates; at each size the seed-0 scouting
     LP; if its point is integral, the uniqueness LP with that solution; wrong mass <= 1e-6 ->
  4. exact dual (rationalisation, else the strict-slack dual with an escalating box, step 29 and
     the Codex fixes), verify_and_select, package, and the standard-library verifier; stop.
Every LP: HiGHS IPM with crossover, 3600 s limit. Total time includes the 128 point LPs.
5 workers, nothing else running.

Stage "budget": the 30 step 16 budget boards (22 with full-lift proofs, 8 with sparse proofs),
  orderings var_low and lowvar_mid.
  H1: var_low gives an exact, verifier-accepted proof on 30 of 30 boards.
  H2: var_low proves at <= 96 anchors on >= 25 of 30 boards.
  lowvar_mid and total times are reported descriptively.
Stage "collections": Norvig hardest (11) and top95 (95), files norvig_hardest.txt and
  norvig_top95.txt. Each puzzle: unique completion check, strong propagation and the step 6
  conditioning (as in step 16); if cells stay open, the var_low pipeline.
  H3: every puzzle that propagation and conditioning leave open gets an exact, verifier-accepted
      proof from the var_low pipeline.
  H4: >= 80% of those are proved at <= 96 anchors.

Amendment 1 (after the collections stage: only 2 of the 106 Norvig puzzles survived propagation
and conditioning, so that stage is a weak test; before the stage below was run):
Stage "tdoku": two harder collections from the step 16 Tdoku data.zip (zip SHA-256 9be0601c...):
  forum_hardest_1905_11+ (member SHA-256 56236eaf...) and magictour_top1465 (ca0369f5...),
  30 puzzles each, line indices drawn with Random(34).sample over the puzzle lines (comment lines
  skipped). Same preprocessing and var_low pipeline as the collections stage, 5 workers.
  H5: every sampled puzzle left open by propagation and conditioning gets an exact,
      verifier-accepted proof.
  H6: >= 80% of those are proved at <= 96 anchors.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from time import perf_counter, strftime  # noqa: E402

import numpy as np  # noqa: E402

from sudoku_lp.analyze_adaptive_structure import verify_and_select  # noqa: E402
from sudoku_lp.export_adaptive_certificate import export  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for  # noqa: E402
from sudoku_lp.lp_benchmark_external import exact_zero_dual  # noqa: E402
from lp_doubling import ZERO, lp, scout_cost  # noqa: E402
from sudoku_lp.lp_experiment import propagate  # noqa: E402
from sudoku_lp.board import BOARD9, board_for_givens  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible, integral_completion  # noqa: E402
from sudoku_lp.paths import ROOT  # noqa: E402
from sudoku_lp.lp_experiment_quadratic_9x9 import project_by_conditioning  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode, stronger_domains  # noqa: E402
from lp_full_sa2_check import PACKAGE_DIR, records  # noqa: E402
from sudoku_lp.lp_resume import latest as resume_latest, load as resume_load  # noqa: E402
from sudoku_lp.lp_strict_dual import exact_certificate, solution_support, strict_slack_dual_robust  # noqa: E402
from verifier.verify_adaptive_certificate import verify  # noqa: E402

BUDGET_BOARDS = (11, 33, 62, 88, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 219, 221, 239, 251,
                 257, 274, 284, 311, 318, 339, 343, 360, 371)
COLLECTIONS = {"hardest": "norvig_hardest.txt", "top95": "norvig_top95.txt"}
POINTS = 128
TDOKU_ZIP = ROOT.parent / "tdoku_data_placeholder"  # set from --zip
TDOKU = {"forum_hardest_1905_11+": ("data/puzzles5_forum_hardest_1905_11+",
                                    "56236eaf6c7445ea244db3423ec44a102349dbedf6e457af0fcdd3d07cf39996"),
         "magictour_top1465": ("data/puzzles3_magictour_top1465",
                               "ca0369f516dac7dfdd987d2c310ac33dcfc7478db5171bea5bca1f3878758bce")}
ZIP_SHA256 = "9be0601c721ac4e702e3fe097576f025fcb99b216aabfe9dbea37cac43e6bc4f"
WORKERS = 5


def base_points(rows):
    size = len(rows.candidates)
    base = rows.assemble(keys_for(rows, []))
    return np.array([lp(np.concatenate((np.random.default_rng(s).standard_normal(size), np.zeros(len(base[2])))),
                        base).x[:size] for s in range(POINTS)])


def make_order(points, kind):
    mu, var = points.mean(axis=0), points.var(axis=0)
    size = len(mu)
    if kind == "var_low":
        return sorted(range(size), key=lambda a: (var[a], a))
    mid = (mu >= 0.1) & (mu <= 0.9)
    return sorted(range(size), key=lambda a: (not mid[a], var[a], a))


PROGRESS = None  # optional JSONL path: one line per finished step, written as it happens


def note(**event):
    if PROGRESS is not None:
        with open(PROGRESS, "a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps({"time": strftime("%Y-%m-%d %H:%M:%S"), **event}) + "\n")


def pipeline(rows, reference, givens, domains_text, kind, stem, board=BOARD9):
    """Run the pipeline; return a record (stages, proof size, package) without raising.

    ``reference`` may be None (boards larger than 9 × 9, where exhaustive search is slow): the first
    integral scout point is then the reference, and the exact certificate proves it is the only one."""
    started = perf_counter()
    out = {"ordering": kind, "candidates": len(rows.candidates), "stages": [], "lp_calls": 0}
    try:
        points = base_points(rows)
        out["lp_calls"] += POINTS
        out["points_seconds"] = perf_counter() - started
        note(stem=stem, ordering=kind, event="points", seconds=out["points_seconds"])
        order = make_order(points, kind)
        size = len(rows.candidates)
        for k in (*[s for s in (64, 96, 128) if s < size], size):
            t = perf_counter()
            note(stem=stem, ordering=kind, event="stage_start", anchors=k)
            keys = keys_for(rows, order[:k])
            model = rows.assemble(keys)
            point = lp(scout_cost(size, len(model[2])), model).x[:size]
            out["lp_calls"] += 1
            solution = integral_completion(rows, point)
            stage = {"anchors": k, "rows": model[0].shape[0], "columns": model[0].shape[1],
                     "integral": solution is not None,
                     "max_deviation": float(np.max(np.abs(point - np.round(point))))}  # recorded, not used
            if solution is not None:
                if reference is None:
                    reference = tuple(solution)
                    out["reference"] = "self-found"
                if tuple(solution) != tuple(reference):
                    raise RuntimeError("Self-found solution disagrees with the reference")
                cost = exact_feasible(rows, model, solution)
                result = lp(cost, model)
                out["lp_calls"] += 1
                stage["wrong_mass"] = float(-result.fun)
                if stage["wrong_mass"] <= ZERO:
                    stage["lp_seconds"] = perf_counter() - t
                    t = perf_counter()
                    certificate, method = exact_zero_dual(result.eqlin.marginals, model[0], model[1], cost), "rationalized"
                    if certificate is None:
                        support = solution_support(cost, model[2], size)
                        y, info = strict_slack_dual_robust(model[0], cost, support, time_limit=3600)
                        out["lp_calls"] += 1
                        stage["strict_slack"] = info
                        if y is not None and info["status"] == "Optimal" and info["delta"] > 1e-9:
                            certificate, _ = exact_certificate(model[0], cost, support, y)
                            method = "strict_slack"
                    if certificate is not None:
                        verify_and_select(rows, keys, certificate, solution)
                        labels = [board.label(*rows.candidates[a]) for a in order[:k]]
                        source = {"givens": givens, "lift": {"domains_after_certified_zeros": domains_text}}
                        name = f"{stem}_{kind}_{k}"
                        export(source, labels, board.encode(reference), certificate, folder=PACKAGE_DIR,
                               certificate_name=f"{name}_certificate.json", matrix_name=f"{name}_certificate.mtx",
                               base_name=f"{name}_base_matrix.mtx", board=board)
                        verify(PACKAGE_DIR / f"{name}_certificate.json")
                        stage.update(package=f"{name}_certificate.json", anchor_labels=labels)
                    stage.update(certificate_seconds=perf_counter() - t, exact=certificate is not None, method=method)
                    out["stages"].append(stage)
                    note(stem=stem, ordering=kind, event="stage_done", **stage)
                    if certificate is not None:
                        out.update(proved_at=k, exact=True)
                        break
                    continue
            stage["lp_seconds"] = perf_counter() - t
            out["stages"].append(stage)
            note(stem=stem, ordering=kind, event="stage_done", **stage)
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def budget_job(task):
    board, kind = task
    record = records()[board]
    domains = [{int(d) - 1 for d in x} for x in record["domains_after_certified_zeros"]]
    rows = Rows.from_domains(domains)
    result = pipeline(rows, decode(record["solution"]), record["givens"], record["domains_after_certified_zeros"],
                      kind, f"forum1106_{board}_pipeline")
    return {"collection": "forum1106", "line": board, **result}


def collection_job(task):
    """One board of any size n x n (n = 4, 9, 16, 25); the size follows from the givens string."""
    collection, line, givens_text, kind = task
    started = perf_counter()
    out = {"collection": collection, "line": line, "ordering": kind}
    try:
        board = board_for_givens(givens_text)
        out["size"] = board.size
        givens = board.decode(givens_text)
        reference = None
        if board is BOARD9:  # uniqueness pre-check for comparison only; too slow by plain search beyond 9 x 9
            found = board.completions(givens, limit=2)
            if len(found) != 1:
                raise RuntimeError("Puzzle does not have exactly one completion")
            reference = tuple(found[0])
        clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
        singles = propagate(clues, units=board.units, peers=board.peers, digits=board.digits)
        if singles is None:
            raise RuntimeError("Propagation found a contradiction")
        strong = stronger_domains(singles, use_matching=True, units=board.units, peers=board.peers,
                                  digits=board.digits, overlaps=board.overlaps)
        out["open_after_propagation"] = sum(len(d) > 1 for d in strong)
        if out["open_after_propagation"] == 0:
            return {**out, "outcome": "propagation", "seconds": perf_counter() - started}
        domains, _ = project_by_conditioning(strong, matrix_builder=board.build_matrix, label=board.label)
        out["open_after_conditioning"] = sum(len(d) > 1 for d in domains)
        out["preprocessing_seconds"] = perf_counter() - started
        note(line=line, ordering=kind, event="preprocessing", open=out["open_after_conditioning"],
             seconds=out["preprocessing_seconds"])
        if out["open_after_conditioning"] == 0:
            return {**out, "outcome": "conditioning", "seconds": perf_counter() - started}
        domains_text = ["".join(board.symbols[d] for d in sorted(domain)) for domain in domains]
        result = pipeline(Rows.from_domains(domains, matrix_builder=board.build_matrix), reference, givens_text,
                          domains_text, kind, f"{collection}_{line}_pipeline", board=board)
        out.update(result)
        # An exception inside pipeline() (for example while writing the package) is an error, not an open board.
        out["outcome"] = ("pipeline_error" if "error" in result
                          else "pipeline_proof" if result.get("exact") else "pipeline_open")
    except Exception as error:  # recorded, never silently dropped
        out["error"] = f"{type(error).__name__}: {error}"
    out["seconds"] = perf_counter() - started
    return out


def run(tasks, worker, output):
    partial = output.with_suffix(".jsonl")
    key = lambda r: (r["collection"], r["line"], r["ordering"])  # noqa: E731
    done, finished = resume_load(partial, key, lambda r: "error" not in r)
    results = list(done)
    todo = [t for t in tasks if (t[0], t[1], t[-1]) not in finished] if worker is collection_job else \
        [t for t in tasks if ("forum1106", t[0], t[1]) not in finished]
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        for future in as_completed([pool.submit(worker, t) for t in todo]):
            item = future.result()
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(f"{item['collection']} #{item['line']} {item['ordering']}: "
                  f"{item.get('error') or (item.get('outcome'), item.get('proved_at'), round(item['seconds']))}",
                  file=sys.stderr, flush=True)
    results = sorted(resume_latest(results, key), key=lambda r: (r["collection"], r["line"], r["ordering"]))
    output.write_text(json.dumps({"results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("budget", "collections", "tdoku"))
    parser.add_argument("--zip", help="Tdoku data.zip for the tdoku stage")
    args = parser.parse_args()
    if args.stage == "tdoku":
        import hashlib
        import zipfile
        from pathlib import Path
        from random import Random
        raw = Path(args.zip).read_bytes()
        if hashlib.sha256(raw).hexdigest() != ZIP_SHA256:
            raise RuntimeError("data.zip differs from the pre-registered file")
        archive = zipfile.ZipFile(args.zip)
        tasks = []
        for name, (member, digest) in TDOKU.items():
            data = archive.read(member)
            if hashlib.sha256(data).hexdigest() != digest:
                raise RuntimeError(f"{member} differs from the pre-registered file")
            lines = [line.strip() for line in data.decode("ascii").splitlines() if line.strip() and not line.startswith("#")]
            picks = sorted(Random(34).sample(range(len(lines)), 30))
            tasks += [(name, i + 1, lines[i][:81], "var_low") for i in picks]
        run(tasks, collection_job, artifact("lp_lowvar_pipeline_tdoku.json"))
        return
    if args.stage == "budget":
        tasks = [(b, k) for k in ("var_low", "lowvar_mid") for b in BUDGET_BOARDS]
        run(tasks, budget_job, artifact("lp_lowvar_pipeline_budget.json"))
    else:
        tasks = [(name, i + 1, line.strip(), "var_low") for name, path in COLLECTIONS.items()
                 for i, line in enumerate(artifact(path).read_text(encoding="utf-8").splitlines()) if line.strip()]
        run(tasks, collection_job, artifact("lp_lowvar_pipeline_collections.json"))


if __name__ == "__main__":
    main()
