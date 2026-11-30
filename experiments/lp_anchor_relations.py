"""Step 40c: do the anchor orderings spend budget on candidates tied by a pair relation?

Pre-registered before any result of this script was seen (step 40c of RESEARCH_LOG.md).

Idea (user, carried over from a Kryptos K4 side study): look for relations between candidates
that are already determined although neither candidate is, and ask whether some anchors are
derivable from others. In our lift an anchor a only adds the rows x_a * (group equation), so a
relation x_a + x_b = 1 does not make a's rows a linear combination of b's rows; redundancy is an
empirical question. But such a relation has a direct effect on the orderings: if x_a + x_b or
x_a - x_b is constant on the base polytope, then C_aa = C_bb exactly, so var_low and lowvar_mid
rank a and b next to each other, while max_low takes at most one of a complementary pair (the
partner of an almost-zero candidate has a maximum near 1). Hypothesis to check: max_low beats
var_low at 64 anchors partly because var_low spends anchors on such pairs.

Relations (exact). A = 0/1 matrix of the base group equations over the open candidates
(Rows.groups, right-hand side 1). Exact reduced row echelon form over the rationals gives a
null-space basis N; for candidates a and b,
  x_a - x_b is constant on {A x = 1}  <=>  e_a - e_b in rowspace(A)  <=>  N[a] = N[b],
  x_a + x_b is constant               <=>  N[a] = -N[b],
  x_a is constant                     <=>  N[a] = 0.
So candidates fall into classes of rows equal up to sign. These relations hold on every point of
the base polytope (they follow from its equations). Implicit zeros x_i = 0 could add further
relations; their absence is checked numerically (every candidate exceeds 1e-6 at one of the 128
points) and reported. A sum relation is "local" if {a, b} is itself a group (two candidates left
in a cell, row, column or box), otherwise "derived". Constants are read from the mean point.

Metric: W64(ordering, board) = number of the ordering's first 64 anchors that are constant or in
the same class as an earlier anchor of that ordering (budget spent on a related candidate).

Data (no new sampling, no new certificates): the open boards of step 40 (30, nine orderings) and
step 40b (48, seven orderings), with their stored proof sizes. For each board the step 40
preprocessing, base points and orderings are recomputed from the stored givens with the code of
those steps (lp_ordering_compare.orderings, lp_ordering_confirm.orderings); the recomputed
diagnostics must equal the stored ones, else the board is reported as not reproduced and left out.
max_low means "max_low" in step 40 and "max_low_t0" in step 40b.

Hypotheses (78 boards, one-sided, p < 0.05):
  H1 (premise): W64(var_low) > W64(max_low), exact sign test over boards where they differ.
  H2 (mechanism): among boards, W64(var_low) is smaller where var_low proves at 64 anchors than
      where it does not (Mann-Whitney U, alternative "less").
  Descriptive: relation counts (local, derived, difference, constant), W64 of every ordering,
  the same H2 comparison for lowvar_mid and max_low, Spearman of W64(var_low) with the number of
  candidates (a size confound for H2).
Smoke test before this commit, outside the sample: step 34 line 1814 (232 candidates, 228 groups,
exact rank 153 = numeric rank; 16 local sum pairs, 0 derived, 6 difference pairs, no constants, no
implicit zeros; all 22 relations in the rowspace numerically and constant over the 128 points, 600
random unrelated pair vectors not in the rowspace; 0.02 s exact algebra, 1.1 s points). Also
checked that the stored diagnostics are reproduced on the first board of each source (step 40
line 1879, step 40b line 613). No W64 or proof outcome of the sample was looked at.
Decision rule: H1 and H2 -> pre-register an ordering that skips anchors related to an earlier one
(step 40d, new sample, P64). H1 without H2 -> pairs exist but do not explain the outcome; go on
with the anchor ablation (40c (c)). H1 fails -> the pair explanation of max_low is rejected.
"""

from sudoku_lp.paths import step_dir
import os

for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_variable, "1")

from argparse import ArgumentParser  # noqa: E402
from collections import defaultdict  # noqa: E402
from fractions import Fraction  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from time import perf_counter  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import mannwhitneyu, spearmanr  # noqa: E402

import lp_ordering_compare as step40  # noqa: E402
import lp_ordering_confirm as step40b  # noqa: E402

# Importing step 40b narrows step 40's SIZES; step 40's diagnostics were made with all three.
step40.SIZES = (64, 96, 128)

K = 64
SOURCES = {"step40": (step_dir(40) / "lp_ordering_compare.json", step40.orderings, "max_low"),
           "step40b": (step_dir(40) / "lp_ordering_confirm.json", step40b.orderings, "max_low_t0")}
OUTPUT = step_dir(40) / "lp_anchor_relations.json"


def domains_for(givens_text):
    """Step 40 preprocessing; returns None if the board closes before the LP."""
    givens = step40.decode(givens_text)
    clues = {cell: digit for cell, digit in enumerate(givens) if digit >= 0}
    strong = step40.stronger_domains(step40.propagate(clues, units=step40.UNITS, peers=step40.PEERS,
                                                      digits=step40.DIGITS), use_matching=True)
    domains, _ = step40.project_by_conditioning(strong)
    return domains


def null_rows(groups, size):
    """Exact null-space rows of the 0/1 group matrix: one hashable tuple per candidate."""
    pivots = {}  # pivot column -> reduced row (dict column -> Fraction), pivot entry 1
    for group in groups:
        row = {c: Fraction(1) for c in group}
        for col, prow in pivots.items():
            factor = row.get(col)
            if factor:
                for c, v in prow.items():
                    value = row.get(c, 0) - factor * v
                    if value:
                        row[c] = value
                    else:
                        row.pop(c, None)
        if not row:
            continue
        col = min(row)
        lead = row[col]
        row = {c: v / lead for c, v in row.items()}
        for other, prow in pivots.items():
            factor = prow.get(col)
            if factor:
                for c, v in row.items():
                    value = prow.get(c, 0) - factor * v
                    if value:
                        prow[c] = value
                    else:
                        prow.pop(c, None)
        pivots[col] = row
    out = []
    for a in range(size):
        if a in pivots:
            out.append(tuple(sorted((c, -v) for c, v in pivots[a].items() if c != a)))
        else:
            out.append(((a, Fraction(1)),))
    return out, len(pivots)


def classes(rows_null):
    """Group candidates whose null-space rows agree up to sign; returns (class id, sign) per candidate."""
    ids, member = {}, []
    for row in rows_null:
        if not row:
            member.append((None, 0))
            continue
        sign = 1 if row[0][1] > 0 else -1
        key = tuple((c, v * sign) for c, v in row)
        member.append((ids.setdefault(key, len(ids)), sign))
    return member


def wasted(order, member, k=K):
    seen, count = set(), 0
    for a in order[:k]:
        cls, _ = member[a]
        if cls is None or cls in seen:
            count += 1
        else:
            seen.add(cls)
    return count


def relations(rows, member, mean):
    groups2 = {frozenset(g) for g in rows.groups if len(g) == 2}
    by_class = defaultdict(list)
    for a, (cls, sign) in enumerate(member):
        if cls is not None:
            by_class[cls].append((a, sign))
    counts = {"sum_local": 0, "sum_derived": 0, "difference": 0, "constant": sum(c is None for c, _ in member)}
    constants = defaultdict(int)
    for items in by_class.values():
        for i, (a, sa) in enumerate(items):
            for b, sb in items[i + 1:]:
                if sa != sb:
                    kind = "sum_local" if frozenset((a, b)) in groups2 else "sum_derived"
                    constants[f"sum={mean[a] + mean[b]:.6f}"] += 1
                else:
                    kind = "difference"
                    constants[f"diff={abs(mean[a] - mean[b]):.6f}"] += 1
                counts[kind] += 1
    sizes = sorted((len(v) for v in by_class.values() if len(v) > 1), reverse=True)
    return counts, dict(constants), sizes


def board(record, ordering_fn):
    started = perf_counter()
    out = {"line": record["line"]}
    domains = domains_for(record["givens"])
    rows = step40.Rows.from_domains(domains)
    size = len(rows.candidates)
    if size != record["candidates"]:
        raise RuntimeError("Candidate count differs from the stored run")
    points = step40.base_points(rows)
    orders, diagnostics = ordering_fn(points)
    out["reproduced"] = json.loads(json.dumps(diagnostics)) == record["diagnostics"]
    t = perf_counter()
    rows_null, rank = null_rows(rows.groups, size)
    member = classes(rows_null)
    out["exact_seconds"] = perf_counter() - t
    out["candidates"], out["groups"], out["rank"] = size, len(rows.groups), rank
    out["implicit_zero_candidates"] = int(np.sum(points.max(axis=0) <= step40.ZERO))
    out["relations"], out["constants"], out["class_sizes"] = relations(rows, member, points.mean(axis=0))
    out["w64"] = {name: wasted(order, member) for name, order in orders.items()}
    out["proved64"] = {name: (v.get("proved_at") is not None and v["proved_at"] <= K)
                       for name, v in record["orderings"].items()}
    out["seconds"] = perf_counter() - started
    return out


def summarise(boards):
    used = [b for b in boards if b["reproduced"]]
    w = lambda b, n: b["w64"][n]  # noqa: E731
    mx = lambda b: "max_low" if b["source"] == "step40" else "max_low_t0"  # noqa: E731
    wins = sum(w(b, "var_low") > w(b, mx(b)) for b in used)
    losses = sum(w(b, "var_low") < w(b, mx(b)) for b in used)

    def split(name):
        def get(b):
            return w(b, mx(b)) if name == "max_low" else w(b, name)

        def proved(b):
            return b["proved64"][mx(b)] if name == "max_low" else b["proved64"][name]
        yes = [get(b) for b in used if proved(b)]
        no = [get(b) for b in used if not proved(b)]
        p = float(mannwhitneyu(yes, no, alternative="less").pvalue) if yes and no and len(set(yes + no)) > 1 else 1.0
        return {"proved_n": len(yes), "not_proved_n": len(no), "proved_mean": float(np.mean(yes)) if yes else None,
                "not_proved_mean": float(np.mean(no)) if no else None, "p_less": p}

    names = sorted({n for b in used for n in b["w64"]})
    mean_w = {n: float(np.mean([b["w64"][n] for b in used if n in b["w64"]])) for n in names}
    totals = {k: int(sum(b["relations"][k] for b in used)) for k in ("sum_local", "sum_derived", "difference", "constant")}
    h1 = {"wins": wins, "losses": losses, "p_one_sided": step40b.sign_test(wins, losses)}
    h2 = split("var_low")
    return {"boards": len(boards), "reproduced": len(used),
            "not_reproduced": [(b["source"], b["line"]) for b in boards if not b["reproduced"]],
            "implicit_zero_boards": sum(b["implicit_zero_candidates"] > 0 for b in used),
            "relation_totals": totals,
            "boards_with": {k: sum(b["relations"][k] > 0 for b in used) for k in totals},
            "mean_w64": mean_w, "H1_var_low_vs_max_low": h1,
            "H2_var_low": h2, "split_lowvar_mid": split("lowvar_mid"), "split_max_low": split("max_low"),
            "spearman_w64_var_low_candidates": float(spearmanr([w(b, "var_low") for b in used],
                                                               [b["candidates"] for b in used])[0]),
            "verdict": {"H1": h1["p_one_sided"] < 0.05, "H2": h2["p_less"] < 0.05}}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.parse_args()
    boards = []
    for source, (path, ordering_fn, _) in SOURCES.items():
        stored = json.loads(path.read_text(encoding="utf-8"))["results"]
        for record in stored:
            if record.get("outcome") != "compared":
                continue
            item = {"source": source, **board(record, ordering_fn)}
            boards.append(item)
            print(source, item["line"], "reproduced" if item["reproduced"] else "NOT REPRODUCED",
                  f"{item['seconds']:.1f}s", flush=True)
    report = {**summarise(boards), "results": boards}
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
