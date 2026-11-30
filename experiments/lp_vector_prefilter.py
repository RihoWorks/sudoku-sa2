"""Can a cheap anchor vector plus nearest neighbours pre-select the anchors worth a trial LP? (step 28)

Pre-registered before any feature was computed (step 28 of RESEARCH_LOG.md). Retrospective test on
the step 20 record (lp_score_record.jsonl): nine hard boards (three B, six C), the unchanged random-
scouting lookahead with seed 0, and for every round the exact gain of every unused anchor. No new
trial LP is solved.

Reconstruction (``features``): the record does not store the round's LP point, so each scout round
is rebuilt from the recorded anchor sequence (same model, same seed-0 scout cost, same solve()).
Validity check: in three rounds per board the move of the recorded chosen anchor is recomputed
with the cold move LP and must equal the recorded gain within 1e-5; a board that fails is excluded
and reported. Uniqueness-phase rounds are excluded and counted (they need the solution).
Amendment 1 (after the first feature run crashed, before any feature or result was seen): a budget
board's last round can stop during its trials and then has no chosen anchor; such interrupted
rounds are excluded and counted, and a board that raises is recorded as an error, not a crash.

Anchor vector, computed from the round state only and invariant under relabelling the digits:
  x_a; min(x_a, 1 - x_a); the step 9 row-violation flag; the smallest partner capacity minus x_a
  over a's product rows; cell domain size; the three digit-unit sizes (sorted); the largest x among
  a's group-mates; the number of fractional candidates in a's four groups; the number of already
  selected anchors that share a group with a.
Each feature is z-scored within its round (zero spread gives 0).

Prediction (``analyze``): leave one board out. For every candidate of a test round, the score is
the mean label of its K = 50 nearest training candidates by cosine similarity. Label "useful":
gain >= 0.5 x the round's best gain. Rounds whose best gain is zero (flat) are excluded and counted.
Baselines: the step 9 priority (the pool order of lookahead_top16, which failed on the hard boards
in step 14) and the expected recall of a uniformly random top k.
Metric: recall@k = share of evaluable rounds whose top k contains at least one useful anchor,
pooled over rounds; k = 10, 20. Also per group (B, C), per board, and recall of the round's best.
H1: kNN recall@20 >= priority recall@20 + 0.10.
H2: kNN recall@20 >= 0.90.
H3: kNN puts the round's best anchor into its top 20 more often than the priority does.
Only if H1 and H2 hold is a live run with the pre-filter worth trying.
"""

from sudoku_lp.paths import artifact
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
import json  # noqa: E402
from math import comb  # noqa: E402
from random import Random  # noqa: E402

import numpy as np  # noqa: E402

import sudoku_lp.lp_anchor_lookahead_experiment as _lookahead_module  # noqa: E402
from sudoku_lp.lp_anchor_lookahead_experiment import keys_for, move_distance  # noqa: E402
from lp_batch_benchmark import boards  # noqa: E402
from lp_blind_lookahead_experiment import solve  # noqa: E402
from sudoku_lp.lp_experiment_9x9 import candidate_label  # noqa: E402
from sudoku_lp.lp_experiment_adaptive_9x9 import ROOT, Rows, per_row_violation  # noqa: E402

_lookahead_module.TIME_LIMIT = 1e9  # never let a slow validation LP abort the reconstruction
NO_LIMIT = 1e9
FEATURES = ("x", "fractionality", "row_violation", "min_capacity_slack", "cell_size", "unit_size_1", "unit_size_2",
            "unit_size_3", "max_mate_x", "fractional_mates", "selected_mates")
RECORD = artifact("lp_score_record.jsonl")
FEATURE_FILE = artifact("lp_vector_prefilter_features.npz")
K_NEIGHBOURS = 50
USEFUL = 0.5
FLAT = 1e-7


def own_groups(rows):
    groups = [[] for _ in rows.candidates]
    for g, members in enumerate(rows.groups):
        for m in members:
            groups[m].append(g)
    return groups


def anchor_features(rows, groups, a, point, selected):
    cells = [g for g in groups[a] if len({rows.candidates[m][0] for m in rows.groups[g]}) == 1]
    units = sorted(len(rows.groups[g]) for g in groups[a] if g not in cells)
    units = (units + [1, 1, 1])[:3]
    mates = {m for g in groups[a] for m in rows.groups[g] if m != a}
    slack = min(sum(point[m] for m in rows.groups[g] if rows.memberships[m].isdisjoint(rows.memberships[a]))
                - point[a] for _, g in rows.anchor_keys(a))
    return [point[a], min(point[a], 1 - point[a]), float(per_row_violation(rows, a, point)), slack,
            len(rows.groups[cells[0]]) if cells else 1, *units,
            max((point[m] for m in mates), default=0.0),
            sum(1e-6 < point[m] < 1 - 1e-6 for m in mates), sum(m in selected for m in mates)]


def board_job(task):
    dataset, line, domains, board = task
    rows = Rows.from_domains(domains)
    index = {candidate_label(*c): i for i, c in enumerate(rows.candidates)}
    groups = own_groups(rows)
    rng = Random(0)
    scout = [rng.randint(-100, 100) for _ in rows.candidates]  # identical to run(), seed 0
    size = len(rows.candidates)
    sequence = [index[label] for label in board["sequence"]]
    out, checks, skipped = [], [], 0
    scored = [step for step in board["rounds"] if step["trials"] and step["added_index"] is not None]
    interrupted = sum(1 for step in board["rounds"] if step["trials"] and step["added_index"] is None)
    check_rounds = {scored[i]["anchors"] for i in np.linspace(0, len(scored) - 1, 3).round().astype(int)} if scored else set()
    for step in scored:
        if step["phase"] != "scout":
            skipped += 1
            continue
        selected = sequence[:step["anchors"]]
        model = rows.assemble(keys_for(rows, selected))
        point = solve(model, np.array(scout + [0] * len(model[2])), NO_LIMIT).x[:size]
        gains = {entry[0]: entry[1] for entry in step["trials"]}
        chosen = step["added_index"]
        if step["anchors"] in check_rounds:
            trial = rows.assemble(keys_for(rows, selected) + list(rows.anchor_keys(chosen)))
            checks.append([step["anchors"], gains[chosen], move_distance(trial, size, point)])
        chosen_set = set(selected)
        candidates = sorted(gains)
        prior = {a: (per_row_violation(rows, a, point), float(min(np.clip(point[a], 0, 1), 1 - np.clip(point[a], 0, 1))), -a)
                 for a in candidates}
        priority_order = sorted(candidates, key=prior.get, reverse=True)
        out.append({"anchors": step["anchors"], "candidates": candidates,
                    "gains": [gains[a] for a in candidates],
                    "features": [anchor_features(rows, groups, a, point, chosen_set) for a in candidates],
                    "priority_rank": [priority_order.index(a) for a in candidates]})
    valid = all(abs(recorded - recomputed) <= 1e-5 for _, recorded, recomputed in checks)
    return {"dataset": dataset, "line": line, "rounds": out, "checks": checks, "valid": valid,
            "uniqueness_rounds_skipped": skipped, "interrupted_rounds_skipped": interrupted}


def safe_board_job(task):
    try:
        return board_job(task)
    except Exception as error:  # recorded, never silently dropped
        return {"dataset": task[0], "line": task[1], "rounds": [], "checks": [], "valid": False,
                "uniqueness_rounds_skipped": 0, "interrupted_rounds_skipped": 0,
                "error": f"{type(error).__name__}: {error}"}


def features():
    records = {(r["dataset"], r["line"]): r for r in map(json.loads, RECORD.read_text(encoding="utf-8").splitlines())}
    tasks = [(ds, line, dom, records[(ds, line)]) for g, ds, line, dom, _, _ in boards() if (ds, line) in records]
    if len(tasks) != 9:
        raise RuntimeError(f"Expected nine recorded boards, found {len(tasks)}")
    with ProcessPoolExecutor(max_workers=9) as pool:
        results = list(pool.map(safe_board_job, tasks))
    meta, arrays = [], {}
    for b, result in enumerate(results):
        group = "B" if result["dataset"] != "forum1106" else "C"
        meta.append({"board": b, "group": group, "dataset": result["dataset"], "line": result["line"],
                     "valid": result["valid"], "checks": result["checks"],
                     "uniqueness_rounds_skipped": result["uniqueness_rounds_skipped"],
                     "interrupted_rounds_skipped": result["interrupted_rounds_skipped"], "error": result.get("error"),
                     "rounds": [{"anchors": r["anchors"], "candidates": r["candidates"]} for r in result["rounds"]]})
        for i, r in enumerate(result["rounds"]):
            arrays[f"b{b}_r{i}_x"] = np.array(r["features"], dtype=float)
            arrays[f"b{b}_r{i}_gain"] = np.array(r["gains"], dtype=float)
            arrays[f"b{b}_r{i}_prio"] = np.array(r["priority_rank"], dtype=int)
    np.savez_compressed(FEATURE_FILE, meta=json.dumps(meta), **arrays)
    for m in meta:
        print(m["dataset"], m["line"], "rounds", len(m["rounds"]), "valid", m["valid"], m["checks"])


def zscore(x):
    spread = x.std(axis=0)
    return np.where(spread > 0, (x - x.mean(axis=0)) / np.where(spread > 0, spread, 1), 0.0)


def random_recall(n, useful, k):
    return 1.0 - comb(n - useful, k) / comb(n, k) if k < n else 1.0


def analyze(output):
    data = np.load(FEATURE_FILE)
    meta = json.loads(str(data["meta"]))
    rounds = []
    for m in meta:
        if not m["valid"]:
            continue
        for i in range(len(m["rounds"])):
            gain = data[f"b{m['board']}_r{i}_gain"]
            rounds.append({"board": m["board"], "group": m["group"], "x": zscore(data[f"b{m['board']}_r{i}_x"]),
                           "gain": gain, "prio": data[f"b{m['board']}_r{i}_prio"]})
    flat = sum(r["gain"].max() <= FLAT for r in rounds)
    for r in rounds:
        best = r["gain"].max()
        r["useful"] = (r["gain"] >= USEFUL * best) & (best > FLAT)
        r["best"] = (r["gain"] >= best - 1e-9) & (best > FLAT)
        norm = np.linalg.norm(r["x"], axis=1, keepdims=True)
        r["unit"] = r["x"] / np.where(norm > 0, norm, 1)
    evaluable = [r for r in rounds if r["gain"].max() > FLAT]
    per_round = []
    for board in sorted({r["board"] for r in evaluable}):
        train = [r for r in rounds if r["board"] != board and r["gain"].max() > FLAT]
        train_x = np.vstack([r["unit"] for r in train])
        train_y = np.concatenate([r["useful"] for r in train]).astype(float)
        for r in (r for r in evaluable if r["board"] == board):
            similarity = r["unit"] @ train_x.T
            nearest = np.argpartition(-similarity, K_NEIGHBOURS, axis=1)[:, :K_NEIGHBOURS]
            score = train_y[nearest].mean(axis=1)
            knn_order = np.lexsort((r["prio"], -score))  # ties broken by the priority
            prio_order = np.argsort(r["prio"])
            n, u = len(r["gain"]), int(r["useful"].sum())
            entry = {"board": board, "group": r["group"], "candidates": n, "useful": u}
            for k in (10, 20):
                entry[f"knn_{k}"] = bool(r["useful"][knn_order[:k]].any())
                entry[f"prio_{k}"] = bool(r["useful"][prio_order[:k]].any())
                entry[f"random_{k}"] = random_recall(n, u, k)
                entry[f"knn_best_{k}"] = bool(r["best"][knn_order[:k]].any())
                entry[f"prio_best_{k}"] = bool(r["best"][prio_order[:k]].any())
            per_round.append(entry)

    def summary(items):
        if not items:
            return None
        out = {"rounds": len(items), "mean_useful_share": float(np.mean([e["useful"] / e["candidates"] for e in items]))}
        for key in ("knn_10", "prio_10", "random_10", "knn_20", "prio_20", "random_20",
                    "knn_best_10", "prio_best_10", "knn_best_20", "prio_best_20"):
            out[key] = float(np.mean([e[key] for e in items]))
        return out

    pooled = summary(per_round)
    report = {"k_neighbours": K_NEIGHBOURS, "useful_ratio": USEFUL, "features": FEATURES,
              "boards": [{k: m[k] for k in ("board", "group", "dataset", "line", "valid", "checks",
                                            "uniqueness_rounds_skipped", "interrupted_rounds_skipped", "error")}
                         for m in meta],
              "flat_rounds_excluded": int(flat), "pooled": pooled,
              "by_group": {g: summary([e for e in per_round if e["group"] == g]) for g in ("B", "C")},
              "by_board": {str(b): summary([e for e in per_round if e["board"] == b])
                           for b in sorted({e["board"] for e in per_round})},
              "H1_knn20_beats_priority_by_0.10": pooled["knn_20"] >= pooled["prio_20"] + 0.10,
              "H2_knn20_at_least_0.90": pooled["knn_20"] >= 0.90,
              "H3_best_in_top20_more_often": pooled["knn_best_20"] > pooled["prio_best_20"]}
    output.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: report[k] for k in ("flat_rounds_excluded", "pooled", "by_group",
                                             "H1_knn20_beats_priority_by_0.10", "H2_knn20_at_least_0.90",
                                             "H3_best_in_top20_more_often")}, indent=1))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("features", "analyze"))
    parser.add_argument("--output", type=artifact, default="lp_vector_prefilter.json")
    args = parser.parse_args()
    features() if args.stage == "features" else analyze(args.output)


if __name__ == "__main__":
    main()
