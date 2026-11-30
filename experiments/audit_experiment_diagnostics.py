"""Reproduce numerical and benchmark audit checks without changing source results."""

from sudoku_lp.paths import artifact
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import warnings

import numpy as np
from scipy.sparse import csr_matrix
from scipy.stats import ConstantInputWarning

import lp_score_stability as stability
from sudoku_lp.lp_strict_dual import strict_slack_dual
from lp_vector_prefilter import FEATURE_FILE, FLAT, K_NEIGHBOURS, USEFUL, random_recall, zscore


ROOT = Path(__file__).resolve().parents[1]


def bounded_dual():
    # x1 + x2 = 1, x2 / 10000 = 0, x >= 0, min -x2.
    # Unique feasible point (1, 0). The dual equality is y1 = 0, and the
    # strict condition is y2 / 10000 + delta <= -1.
    matrix = csr_matrix([[1.0, 1.0], [0.0, 1 / 10_000]])
    cost = np.array([0.0, -1.0])
    support = np.array([1, 0])
    cases = {str(bound): strict_slack_dual(matrix, cost, support, bound=bound)[1]
             for bound in (10_000, 20_000)}
    if abs(cases["10000"]["delta"]) > 1e-8 or cases["20000"]["delta"] < 1 - 1e-8:
        raise RuntimeError("Unexpected bounded-dual demonstration")
    return cases


def rank_diagnostics():
    snapshots = [json.loads(line) for line in stability.RECORD.read_text(encoding="utf-8").splitlines()]
    unfinished = [{"dataset": board["dataset"], "line": board["line"], "phase": step["phase"],
                   "trial_count": len(step["trials"])}
                  for board in snapshots for step in board.get("rounds", [])
                  if step.get("trials") and step["added_index"] is None]
    counts = Counter()
    for board in snapshots:
        for step in board.get("rounds", []):
            if step["phase"] != "scout":
                continue
            for trial in step.get("trials") or []:
                for _, recorded_bound in trial[4] or []:
                    counts["checkpoints"] += 1
                    counts["above_final_by_more_than_1e-7"] += recorded_bound > trial[1] + 1e-7

    class Result:
        def write_text(self, value, **kwargs):
            self.data = json.loads(value)

    original = stability.scored_rounds
    readings = {}
    try:
        for tag, read in (("archived", original), ("completed_only", lambda board: [
            row for row in original(board) if row[3] is not None
        ])):
            stability.scored_rounds = read
            result = Result()
            with redirect_stdout(io.StringIO()), warnings.catch_warnings():
                warnings.simplefilter("ignore", ConstantInputWarning)
                stability.analyze(result)
            readings[tag] = {key: result.data["summary"][key] for key in ("S1", "S2", "H2_two_stage_worth_it")}
    finally:
        stability.scored_rounds = original
    return {"unfinished_rounds": unfinished, "trace_checks": dict(counts), **readings}


def vector_metrics():
    scopes, rounds = {}, []
    with np.load(FEATURE_FILE) as data:
        meta = json.loads(str(data["meta"]))
        for board in meta:
            if not board["valid"]:
                continue
            for index in range(len(board["rounds"])):
                key = f"b{board['board']}_r{index}"
                gains = data[f"{key}_gain"]
                if gains.max() <= FLAT:
                    continue
                x = zscore(data[f"{key}_x"])
                norm = np.linalg.norm(x, axis=1, keepdims=True)
                rounds.append((board["board"], x / np.where(norm > 0, norm, 1),
                               gains >= USEFUL * gains.max(), data[f"{key}_prio"]))
    for k in (20, 60, 80):
        scopes[k] = {name: [] for name in ("knn_hit", "knn_recall", "priority_hit", "priority_recall",
                                          "random_hit", "random_recall")}
    for board in sorted({row[0] for row in rounds}):
        train = [row for row in rounds if row[0] != board]
        x = np.vstack([row[1] for row in train])
        y = np.concatenate([row[2] for row in train])
        for _, unit, useful, priority in (row for row in rounds if row[0] == board):
            nearest = np.argpartition(-(unit @ x.T), K_NEIGHBOURS, axis=1)[:, :K_NEIGHBOURS]
            knn_order = np.lexsort((priority, -y[nearest].mean(axis=1)))
            order = np.argsort(priority)
            for k, metrics in scopes.items():
                for name, rank in (("knn", knn_order), ("priority", order)):
                    selected = useful[rank[:k]].sum()
                    metrics[f"{name}_hit"].append(int(selected > 0))
                    metrics[f"{name}_recall"].append(selected / useful.sum())
                metrics["random_hit"].append(random_recall(len(useful), int(useful.sum()), k))
                metrics["random_recall"].append(min(k, len(useful)) / len(useful))
    return {"rounds": len(rounds), "invalid_boards_in_archive": sum(not board["valid"] for board in meta),
            "metrics": {k: {name: float(np.mean(values)) for name, values in measures.items()}
                        for k, measures in scopes.items()}}


def resume_diagnostics():
    path = artifact("lp_full_sa2_exact.jsonl")
    original = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    timed_out = {item["line"] for item in original if item["slack_lp"]["status"] == "Time limit reached"}
    finished = {item["line"] for item in original}
    return {"stored_records": len(original), "time_limit_boards": sorted(timed_out),
            "new_jobs_if_retrying_timed_out_boards_with_same_output": sorted(timed_out - finished),
            "legacy_time_limit_no_strict_dual_flags": sorted(item["line"] for item in original
                                                            if item["line"] in timed_out and item.get("no_strict_dual"))}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=artifact)
    args = parser.parse_args()
    files = sorted(path for folder in ("sudoku_lp", "verifier", "experiments") for path in (ROOT / folder).glob("*.py"))
    for path in files:
        compile(path.read_bytes(), str(path), "exec")
    report = json.dumps({"python_files_compiled": len(files), "bounded_dual": bounded_dual(),
                         "rank_diagnostics": rank_diagnostics(), "vector_metrics": vector_metrics(),
                         "resume": resume_diagnostics()}, indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8", newline="\n")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
