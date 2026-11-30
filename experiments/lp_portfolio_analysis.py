"""Analyse the step 26 portfolio run against the pre-registered hypotheses H1-H3.

Reads lp_portfolio_benchmark.json (the 24 boards) and, for context only, the C-set runs of the same
three variants from steps 19, 24b and 25. A run counts at budget b when it ended within b seconds.
"""

from sudoku_lp.paths import artifact
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ("ids", "ids_batch2", "batch2")


def summarise(runs, budget):
    out = {}
    for kind, test in (("proved", lambda r: r.get("exact_dual")),
                       ("decided", lambda r: r.get("exact_dual") or r.get("zero_wrong_mass"))):
        per = {v: sorted(r["line"] for r in runs if r["variant"] == v and test(r) and r["seconds"] <= budget)
               for v in VARIANTS}
        out[kind] = {"per_variant": per, "union": sorted(set().union(*per.values()))}
    return out


def c_set():
    runs = []
    for name, keep in (("lp_ids_benchmark.json", {"ids"}), ("lp_batch_benchmark.json", {"batch2"}),
                       ("lp_ids_batch_benchmark.json", {"ids_batch2"})):
        for r in json.loads(artifact(name).read_text(encoding="utf-8"))["results"]:
            if r["group"] == "C" and r.get("variant") in keep and "error" not in r:
                runs.append(r)
    return runs


def main():
    data = json.loads(artifact("lp_portfolio_benchmark.json").read_text(encoding="utf-8"))["results"]
    errors = [r for r in data if "error" in r]
    runs = [r for r in data if "error" not in r]
    full, equal = summarise(runs, 1200), summarise(runs, 400)
    ids_full = len(full["proved"]["per_variant"]["ids"])
    report = {
        "boards": sorted({r["line"] for r in data}), "errors": errors,
        "at_1200_per_variant": full, "at_400_per_variant": equal,
        "H1_ids_proves_at_least_4": ids_full >= 4,
        "H2_union_beats_ids_by_2": len(full["proved"]["union"]) >= ids_full + 2,
        "H3_equal_cost_portfolio_at_least_ids": len(equal["proved"]["union"]) >= ids_full,
        "iterations": {v: sum(r["simplex_iterations"] for r in runs if r["variant"] == v) for v in VARIANTS},
        "seconds_of_proofs": {v: sorted(round(r["seconds"]) for r in runs if r["variant"] == v and r["exact_dual"])
                              for v in VARIANTS},
        "anchors_of_proofs": {v: sorted(r["anchors"] for r in runs if r["variant"] == v and r["exact_dual"])
                              for v in VARIANTS},
        "c_set_context": {"at_1200": summarise(c_set(), 1200), "at_400": summarise(c_set(), 400)},
    }
    artifact("lp_portfolio_analysis.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    for key in ("H1_ids_proves_at_least_4", "H2_union_beats_ids_by_2", "H3_equal_cost_portfolio_at_least_ids"):
        print(key, report[key])
    print(json.dumps({"1200": full, "400": equal}, indent=1))


if __name__ == "__main__":
    main()
