"""Are all degree-two product rows needed? Full-model test of reduced row kinds (step 24a).

Pre-registered before the first run (step 24 of RESEARCH_LOG.md), motivated by step 23: in all 28
certificates box product rows were under-represented and cell product rows over-represented.

Each product row (anchor a, group G) is classed by the kind of G (cell, row, column, box). Base rows
are always kept. Representations, all with every open candidate as an anchor (full model):
  R0  all product rows (the degree-two Sherali-Adams model of steps 06-08)
  R1  without box product rows
  R2  cell product rows only
R1 and R2 are relaxations of R0, so their maximal wrong mass can only be larger. A zero wrong mass
with an exact rational dual proves that the reduced kinds alone determine the solution.

Boards: Tdoku 1106 #1 after its certified conditional zeros; Norvig hardest #3, 7, 8, 10, 11 after
strong propagation (step 11); Norvig hardest #2, #6 and Tdoku 1106 #2 after certified zeros (their
degree-two uniqueness is proven in steps 14-15). LP time limit 600 s per model; 14 workers.
H_a1: R1 reaches an exact zero on every board where R0 does (or where step 15 proved it).
H_a2: the same holds for R2.
Model sizes and solve times are reported; times are measured under parallel load.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

from scipy.optimize import linprog  # noqa: E402

from sudoku_lp.analyze_adaptive_structure import domains_for, load  # noqa: E402
from sudoku_lp.lp_benchmark_external import exact_zero_dual  # noqa: E402
from sudoku_lp.lp_experiment import TOLERANCE  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import REFERENCE, Rows, exact_feasible  # noqa: E402
from sudoku_lp.lp_experiment_rules_9x9 import decode  # noqa: E402

KINDS = ("cell", "row", "column", "box")
REPRESENTATIONS = {"R0": set(KINDS), "R1": {"cell", "row", "column"}, "R2": {"cell"}}
TIME_LIMIT = 600


class KindRows(Rows):
    allowed = set(KINDS)

    def anchor_keys(self, anchor):
        for key in super().anchor_keys(anchor):
            if KINDS[min(self.original_groups[key[1]] // 81, 3)] in self.allowed:
                yield key


def boards():
    source = load(REFERENCE.name)["results"][0]
    yield "tdoku_1106", 1, [{int(d) - 1 for d in x} for x in source["lift"]["domains_after_certified_zeros"]], \
        decode(source["reference_solution"])
    hardest = {c["line"]: c for c in load("lp_external_hardest.json")["results"]}
    for line in (3, 7, 8, 10, 11):
        yield "norvig_hardest", line, domains_for(decode(hardest[line]["givens"])), decode(hardest[line]["reference_solution"])
    for dataset, line, name in (("norvig_hardest", 2, "lp_external_hardest_line2_reduced.json"),
                                ("norvig_hardest", 6, "lp_external_hardest_line6_reduced.json"),
                                ("tdoku_1106", 2, "lp_external_forum_line2_reduced.json")):
        src = load(name)["results"][0]
        yield dataset, line, [{int(d) - 1 for d in x} for x in src["lift"]["domains_after_certified_zeros"]], \
            decode(src["reference_solution"])


def job(task):
    dataset, line, domains, reference, name = task
    rows = KindRows.from_domains(domains)
    rows.allowed = REPRESENTATIONS[name]
    started = perf_counter()
    keys = list(rows.keys())
    model = rows.assemble(keys)
    matrix, rhs, pairs = model
    cost = exact_feasible(rows, model, reference)
    built = perf_counter() - started
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": TIME_LIMIT})
    solved = perf_counter() - started - built
    entry = {"dataset": dataset, "line": line, "representation": name, "rows": matrix.shape[0],
             "pair_variables": len(pairs), "nonzeros": int(matrix.nnz), "build_seconds": built,
             "solve_seconds": solved, "status": int(result.status)}
    if result.success:
        wrong = max(0.0, float(-result.fun))
        entry["wrong_mass"] = wrong
        if wrong <= TOLERANCE:
            entry["exact_zero_dual"] = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost) is not None
    return entry


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact, required=True)
    args = parser.parse_args()
    tasks = [(d, l, dom, ref, name) for d, l, dom, ref in boards() for name in REPRESENTATIONS]
    partial = args.output.with_suffix(".jsonl")
    done = [json.loads(x) for x in partial.read_text(encoding="utf-8").splitlines()] if partial.exists() else []
    finished = {(r["dataset"], r["line"], r["representation"]) for r in done}
    tasks = [t for t in tasks if (t[0], t[1], t[4]) not in finished]
    results = list(done)
    with ProcessPoolExecutor(max_workers=14) as pool:
        futures = {pool.submit(job, t): t for t in tasks}
        for future in as_completed(futures):
            t = futures[future]
            try:
                item = future.result()
            except Exception as error:
                item = {"dataset": t[0], "line": t[1], "representation": t[4], "error": f"{type(error).__name__}: {error}"}
            results.append(item)
            with partial.open("a", encoding="utf-8", newline="\n") as stream:
                stream.write(json.dumps(item) + "\n")
            print(json.dumps(item), file=sys.stderr, flush=True)
    results.sort(key=lambda r: (r["dataset"], r["line"], r["representation"]))
    args.output.write_text(json.dumps({"representations": {k: sorted(v) for k, v in REPRESENTATIONS.items()},
                                       "results": results}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
