"""Export the archived trials for the static browser demo."""

from collections import Counter
import contextlib
from io import StringIO
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from verifier.verify_adaptive_certificate import read_matrix, verify


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def main():
    base = "results/step03/lp_results_9x9.json"
    rules = "results/step04/lp_results_rules_9x9.json"
    base_trials = {p["generation_attempt"]: p for p in read(base)["puzzles"]}
    rule_trials = {p["generation_attempt"]: p["stages"] for p in read(rules)["puzzles"]}
    cases = []
    for attempt in (12, 1):
        trial = base_trials[attempt]
        stage = rule_trials[attempt]["locked_candidates_and_unit_matching"]
        cases.append({
            "id": f"rules-{attempt}", "givens": trial["givens"],
            "expectedStrong": stage["unresolved_after_rules"],
            "ruleRemoved": stage["additional_eliminations_by_rules_since_singles"],
            "baseZeros": stage["additional_lp_eliminations"],
            "sources": [rules, base],
        })

    package = "certificates/adaptive_certificate.json"
    reduced = "results/step08/lp_external_forum_line1_reduced.json"
    full = "results/step09/lp_adaptive_full.json"
    blind = "results/step09/lp_adaptive_blind.json"
    proof_support = "results/step09/lp_adaptive_verified_blind.json"
    with contextlib.redirect_stdout(StringIO()):
        verify(ROOT / package)
    proof = read(package)
    benchmark = read(reduced)["results"][0]
    adaptive = read(blind)
    support = read(proof_support)["result"]
    assert proof["givens"] == benchmark["givens"]
    assert proof["solution"] == adaptive["result"]["solution"]
    assert len(proof["pair_columns"]) == support["pair_variables"]
    assert len(proof["dual"]) == support["nonzero_dual_rows"]
    dual_rows = dict(proof["dual"])
    dual_by_anchor = Counter(proof["rows"][i][0] for i in dual_rows)
    _, _, matrix_entries = read_matrix((ROOT / package).with_name(proof["matrix"]))
    pair_support = {col for row, col in matrix_entries if row in dual_rows and col >= len(proof["projection_columns"])}
    assert len(pair_support) == support["pair_variables_on_dual_support"]
    anchors = sorted({a for a, _ in proof["rows"] if a is not None})
    columns = proof["projection_columns"]
    row_pairs = [[] for _ in proof["rows"]]
    for (row, col), coefficient in matrix_entries.items():
        if col >= len(columns):
            assert coefficient == 1
            row_pairs[row].append(col - len(columns))
    equations = {a: [] for a in anchors}
    for row, (anchor, group) in enumerate(proof["rows"]):
        if anchor is None:
            continue
        terms = []
        for pair in sorted(row_pairs[row]):
            left, right = proof["pair_columns"][pair]
            assert left == anchor or right == anchor
            terms.append(right if left == anchor else left)
        equations[anchor].append([row + 1, group, dual_rows.get(row, "0"), terms])
    cases.insert(0, {
        "id": "sa2", "givens": proof["givens"], "solution": proof["solution"],
        "expectedStrong": benchmark["open_after_propagation"],
        "strongDomains": [[digit + 1 for digit in values] for values in proof["strong_domains"]],
        "conditioning": [[[cell, digit + 1] for cell, digit in (row["candidate"] for row in batch)]
                        for batch in proof["conditional_passes"]],
        "conditionedCount": len(proof["projection_columns"]),
        "proof": {
            "anchors": [{"cell": columns[a][0], "digit": columns[a][1] + 1,
                         "rows": dual_by_anchor[a], "equations": equations[a]} for a in anchors],
            "candidates": [[cell, digit + 1] for cell, digit in columns],
            "rounds": [r for r in adaptive["result"]["rounds"] if r["phase"] == "scout"],
            "dualRows": len(proof["dual"]),
            "supportPairs": support["pair_variables_on_dual_support"],
            "adaptivePairs": len(proof["pair_columns"]), "adaptiveRows": len(proof["rows"]),
            "fullPairs": read(full)["full_pair_variables"], "fullRows": read(full)["full_rows"],
        },
        "sources": [package, full, blind, reduced, proof_support],
    })
    data = json.dumps(cases, ensure_ascii=False, separators=(",", ":"))
    (ROOT / "demo/data.js").write_bytes(("globalThis.SUDOKU_CASES = " + data + ";\n").encode())


if __name__ == "__main__":
    main()
