"""Analyse the step 27b early-choice runs: hypotheses, phases, final-set overlap and restart estimates.

Final-set overlap (Jaccard of the final anchor sets, forced prefix included) was added to the
analysis after the pre-registration and before any result was seen; it is descriptive. The
restart estimate is a preliminary simulation from the seeds arm, not a run of a restart algorithm.
"""

from sudoku_lp.paths import artifact
import json
from itertools import combinations
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 1.0


def final_set(run):
    return set(run["prefix"]) | set(run["sequence"])


def restart_estimate(times, budget, cutoffs):
    """Expected time to a proof when restarting with a fresh seed after T seconds.

    times: proof time of each seed run, None when it failed within the budget. Each restart is an
    independent draw from this empirical distribution: E = E[min(t, T)] / P(t <= T).
    """
    out = {}
    for cutoff in cutoffs:
        success = [t for t in times if t is not None and t <= cutoff]
        if not success:
            out[cutoff] = None
            continue
        truncated = mean(min(t, cutoff) if t is not None else cutoff for t in times)
        out[cutoff] = {"p_success": len(success) / len(times), "expected_seconds": truncated * len(times) / len(success)}
    return out


def main():
    data = json.loads(artifact("lp_early_choice.json").read_text(encoding="utf-8"))
    runs = [r for r in data["results"] if "error" not in r]
    errors = [r for r in data["results"] if "error" in r]
    arms = {}
    for arm in ("seeds", "first1", "first3"):
        group = sorted((r for r in runs if r["arm"] == arm), key=lambda r: r["draw"])
        proved = [r for r in group if r["exact_dual"]]
        arms[arm] = {
            "runs": len(group), "proved": len(proved),
            "failed_draws": [r["draw"] for r in group if not r["exact_dual"]],
            "failure_kinds": {r["draw"]: ("budget" if r["budget_exhausted"] else
                                          "zero_wrong_mass_no_exact_dual" if r["zero_wrong_mass"] else "other")
                              for r in group if not r["exact_dual"]},
            "solution_found": sum(r["solution_found"] for r in group),
            "anchors_at_discovery": [r["anchors_at_discovery"] for r in group],
            "proof_anchors": [r["anchors"] for r in proved], "proof_seconds": [round(r["seconds"]) for r in proved],
        }
    reference = next(r for r in runs if r["arm"] == "seeds" and r["draw"] == 0)
    ref_set = final_set(reference)
    overlap = {}
    for arm in arms:
        group = [r for r in runs if r["arm"] == arm and not (arm == "seeds" and r["draw"] == 0)]
        overlap[arm] = {"to_seed0_mean": mean(jaccard(final_set(r), ref_set) for r in group),
                        "to_seed0": {r["draw"]: round(jaccard(final_set(r), ref_set), 3) for r in group}}
    proved_sets = [final_set(r) for r in runs if r["exact_dual"]]
    failed_sets = [final_set(r) for r in runs if not r["exact_dual"]]
    overlap["within_proved_mean"] = mean(jaccard(a, b) for a, b in combinations(proved_sets, 2))
    overlap["within_failed_mean"] = (mean(jaccard(a, b) for a, b in combinations(failed_sets, 2))
                                     if len(failed_sets) > 1 else None)
    overlap["proved_vs_failed_mean"] = (mean(jaccard(a, b) for a in proved_sets for b in failed_sets)
                                        if failed_sets else None)
    seeds = sorted((r for r in runs if r["arm"] == "seeds"), key=lambda r: r["draw"])
    times = [r["seconds"] if r["exact_dual"] else None for r in seeds]
    report = {
        "board": data["board"], "errors": errors, "arms": arms,
        "H1_at_least_3_of_9_new_seeds_fail": sum(not r["exact_dual"] for r in seeds if r["draw"] > 0) >= 3,
        "H2_at_least_3_of_10_first1_fail": arms["first1"]["runs"] - arms["first1"]["proved"] >= 3,
        "H3_first3_more_failures_than_first1": (arms["first3"]["runs"] - arms["first3"]["proved"]
                                                > arms["first1"]["runs"] - arms["first1"]["proved"]),
        "overlap": overlap,
        "restart_estimate_seeds_arm": restart_estimate(times, data["budget"], (100, 150, 200, 300, 400, 600, 900, 1200)),
    }
    artifact("lp_early_choice_analysis.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8",
                                                        newline="\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
