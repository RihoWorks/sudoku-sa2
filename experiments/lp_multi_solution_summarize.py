from sudoku_lp.paths import artifact
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sudoku_lp.lp_resume import load as resume_load, latest as resume_latest  # noqa: E402

key = lambda r: r["board"]
results = resume_latest(resume_load(artifact("lp_multi_solution.jsonl"), key, lambda r: True)[0], key)
hull = [r for r in results if r.get("count") is not None and r["count"] == r.get("reference_count")]
exact = [r for r in results if r.get("exact")]
wrong = [r["board"] for r in results if r.get("exact") and r["count"] != r.get("reference_count")]
report = {"boards": len(results), "planned_boards": 17,
          "unfinished": ["forum1106_339_minus_62 (stopped by agreement after ~6 h 10 min)"],
          "hull_with_reference_count": len(hull), "exact": len(exact), "proved_count_differs": wrong,
          "verdict": {"H1": len(hull) >= 12, "H2": len(exact) >= 10, "H3": not wrong},
          "results": results}
artifact("lp_multi_solution.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
print({k: report[k] for k in ("boards", "hull_with_reference_count", "exact", "proved_count_differs", "verdict")})
for r in results:
    last = r["sizes"][-1]
    certs = r.get("certificates", [])
    ok = sum(c.get("ok", False) for c in certs)
    print(r["board"], "|", r.get("outcome", r.get("error", "")[:60]), "|", r.get("count"), "/", r["reference_count"],
          "|", last.get("anchors"), "| dim", last.get("dimension"), "res", last.get("residual_equations"),
          "fac", last.get("facets"), "| certs", ok, "/", len(certs),
          "| ipm_err", sum(len(s.get("ipm_errors", [])) if isinstance(s.get("ipm_errors"), list) else s.get("ipm_errors", 0) for s in r["sizes"]),
          "fb", sum(s.get("simplex_fallbacks", 0) for s in r["sizes"]), "|", round(r["seconds"]))
