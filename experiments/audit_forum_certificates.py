"""Recheck which sampled boards the archived exact certificates cover."""

from sudoku_lp.paths import FORUM_PACKAGES, artifact
from argparse import ArgumentParser
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.optimize import linprog

from sudoku_lp.analyze_adaptive_structure import domains_for, verify_and_select
from sudoku_lp.export_adaptive_certificate import export
from sudoku_lp.lp_benchmark_external import exact_zero_dual
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for
from sudoku_lp.lp_experiment_9x9 import build_matrix, candidate_label
from sudoku_lp.lp_experiment_adaptive_9x9 import Rows, exact_feasible
from sudoku_lp.lp_experiment_quadratic_9x9 import candidate_list, project_by_conditioning
from sudoku_lp.lp_experiment_rules_9x9 import decode
from verifier.verify_adaptive_certificate import check_base_dual, columns_of, groups_for


ROOT = Path(__file__).resolve().parents[1]
FOLLOWUP = {33: "ids", 62: "ids_batch2", 88: "ids", 219: "ids", 239: "batch2",
            274: "batch2", 311: "ids", 343: "ids_batch2"}


def require(check, message):
    if not check:
        raise RuntimeError(message)


def audit_conditioning(board):
    givens = decode(board["givens"])
    initial = [{digit} if digit >= 0 else set(range(9)) for digit in givens]
    strong = domains_for(givens)
    columns = candidate_list(initial)
    matrix, _ = build_matrix(columns)
    rhs = np.ones(matrix.shape[0], dtype=int)
    removed = {(cell, digit) for cell, digit in columns if digit not in strong[cell]}
    objective = np.array([-int(candidate in removed) for candidate in columns])
    result = linprog(objective, A_eq=matrix, b_eq=rhs, method="highs")
    require(result.success, "Base LP did not return a dual")
    dual = exact_zero_dual(result.eqlin.marginals, matrix, rhs, objective)
    require(dual is not None and check_base_dual(columns_of(initial), dual, removed) == 0,
            "Strong propagation eliminations lack an exact bound")

    certificates = []
    final, _ = project_by_conditioning(strong, certificate_sink=certificates.append)
    replay = [set(domain) for domain in strong]
    for batch in certificates:
        columns = columns_of(replay)
        for item in batch:
            target = tuple(item["candidate"])
            require(target in columns and check_base_dual(columns, item["dual"], {target}) > -1,
                    "Conditioning elimination lacks an exact bound")
        for item in batch:
            cell, digit = item["candidate"]
            replay[cell].remove(digit)

    solution = decode(board["solution"])
    require(replay == final == [{digit} for digit in solution], "Conditioning did not prove the archived solution")
    counts = [0] * 324
    for cell, digit in enumerate(solution):
        for group in groups_for(cell, digit):
            counts[group] += 1
    require(counts == [1] * 324 and all(given < 0 or given == digit for given, digit in zip(givens, solution)),
            "Invalid archived Sudoku solution")
    return {"propagated": len(removed), "conditioned": sum(map(len, certificates))}


def verify_package(package, board):
    contents = json.loads(package.read_text(encoding="utf-8"))
    number = board["number"]
    require(contents["givens"] == board["givens"] and contents["solution"] == board["solution"],
            f"Certificate differs from the sampled puzzle or archived solution: {number}")
    result = subprocess.run([sys.executable, "-I", "-S", "-B", str(ROOT / "verifier" / "verify_adaptive_certificate.py"), str(package)],
                            capture_output=True)
    require(result.returncode == 0, f"Certificate failed on {number}: {result.stderr.decode(errors='replace')}")


def recover_board_62(board):
    report = json.loads(artifact("lp_ids_batch_benchmark.json").read_text(encoding="utf-8"))
    run, = [item for item in report["results"] if item["line"] == 62 and item["group"] == "C" and item["exact_dual"]]
    anchors = [label for batch in run["sequence"] for label in batch]
    require(len(anchors) == len(set(anchors)) == run["anchors"], "Board 62's archived anchor sequence is inconsistent")
    stored = board["domains_after_certified_zeros"]
    rows = Rows.from_domains([{int(digit) - 1 for digit in domain} for domain in stored])
    index = {candidate_label(*candidate): i for i, candidate in enumerate(rows.candidates)}
    keys = keys_for(rows, [index[label] for label in anchors])
    model = rows.assemble(keys)
    matrix, rhs, _ = model
    solution = decode(board["solution"])
    cost = exact_feasible(rows, model, solution)
    result = linprog(cost, A_eq=matrix, b_eq=rhs, method="highs", options={"time_limit": 60})
    require(result.success, "The board 62 fixed model did not return a dual")
    dual = exact_zero_dual(result.eqlin.marginals, matrix, rhs, cost)
    require(dual is not None, "Could not reconstruct the exact board 62 certificate")
    verify_and_select(rows, keys, dual, solution)
    with TemporaryDirectory(prefix="sudoku-audit-") as temporary:
        folder = Path(temporary)
        source = {"givens": board["givens"], "lift": {"domains_after_certified_zeros": stored}}
        name = "board62_certificate.json"
        export(source, anchors, board["solution"], dual, folder=folder, certificate_name=name,
               matrix_name="board62_matrix.mtx", base_name="board62_base.mtx")
        verify_package(folder / name, board)
    return {"anchors": anchors, "zero_dual": dual}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact)
    args = parser.parse_args()
    sample = {int(number): givens for number, givens in
              (line.split() for line in artifact("tdoku_forum_1106_sample50.txt").read_text().splitlines())}
    expected = sorted(Random(20261128).sample(range(4, 376), 50))
    require(sorted(sample) == expected and len(set(sample.values())) == 50, "Sample membership differs")
    records = [json.loads(line) for line in artifact("lp_forum_sweep.jsonl").read_text(encoding="utf-8").splitlines()]
    require(sorted(record["number"] for record in records) == expected, "Sweep results do not cover the sample once")
    audit = []
    for board in sorted(records, key=lambda item: item["number"]):
        number = board["number"]
        require(sample[number] == board["givens"], f"Sweep givens differ on board {number}")
        if board["outcome"] == "conditioning":
            audit.append({"board": number, "type": "conditioning", **audit_conditioning(board)})
            continue
        if board["outcome"] == "lookahead_proof":
            suffix, kind = "", "lookahead"
        elif number in FOLLOWUP:
            require(board["outcome"] == "unresolved_budget", f"Unexpected follow-up board: {number}")
            suffix, kind = "_" + FOLLOWUP[number], "followup"
        else:
            require(board["outcome"] == "unresolved_budget", f"Unexpected full-lift board: {number}")
            suffix, kind = "_fullstrict", "full_lift"
        package = FORUM_PACKAGES / f"forum1106_{number}{suffix}_certificate.json"
        if number == 62 and not package.exists():
            audit.append({"board": number, "type": kind, "reconstructed": recover_board_62(board)})
        else:
            verify_package(package, board)
            audit.append({"board": number, "type": kind, "package": package.name})
        print(f"Verified {number} ({kind})", file=sys.stderr, flush=True)
    report = json.dumps({"sample_seed": 20261128, "sample_size": len(sample), "verified": audit}, indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8", newline="\n")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
