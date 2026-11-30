"""Why do low-variance anchors help? Analysis of existing exact certificates only (step 35).

Pre-registered before any result of this script was seen (step 35 of RESEARCH_LOG.md). No LP is
solved: every number comes from the exact certificate packages of steps 29, 31b and 34 and the
cached base-model points of step 33 (128 Gaussian objectives, seeds 0-127).

Certificate structure (verify_adaptive_certificate.py). An anchor row (a, g) is
    -x_a + sum_{i in g, i compatible with a} x_ai = 0      (rhs 0)
and the certificate y satisfies A^T y <= c, b^T y = 0, with c_j = -1 for a wrong candidate j.
Written as a proof, c.x - y^T(Ax - b) is a nonnegative combination of the columns. A row (a, g)
therefore enters with one of two roles:
  y > 0: adds y to the coverage of x_a and takes y from the pairs x_ai ("express x_a through its
         pairs", refuting a by refuting the pairs: mechanism M2, conditioning on a);
  y < 0: takes |y| from the coverage of x_a and pays the pairs x_ai ("sum_i x_ai <= x_a", an upper
         bound on the pair variables by x_a: mechanism M1, the hypothesis of steps 32-33).
Per anchor a: P_a = sum of positive y, N_a = sum of |negative y|, mass m_a = P_a + N_a, negative
share n_a = N_a / m_a (anchors with m_a = 0 are left out of share statistics).

Propagation probe (no LP): set x_a = 1 in the certificate's domains (after propagation and LP
conditioning) and run naked and hidden singles to a fixpoint. reach_a = number of candidates
eliminated (on a contradiction reach_a is set to the maximum, every non-given candidate);
contra_a = whether a contradiction arises. Because LP conditioning already removed
every candidate whose base LP with x_a = 1 is infeasible, contradictions are expected to be rare.

Data. Primary: the 22 full-lift strict-slack certificates of step 29 (all candidates are anchors).
Replication (descriptive only): the 83-anchor group-sparse certificate of #196 (step 31b) and the 60
pipeline certificates of the 30 budget boards (step 34; anchors restricted to the chosen 64-128).
C_ii and mu are the variance and mean over the 128 cached base-model points of the board.

Pre-registered hypotheses (primary data, wrong-candidate anchors only unless stated):
H1 (not a wrong-vs-true confound): Spearman(m_a, C_ii) < 0 among wrong anchors on >= 15 of 22.
H2 (not a domain-size confound): the partial Spearman of m_a and C_ii given the cell's domain
    size (rank residuals after linear regression on the rank of the domain size) < 0 on >= 15/22.
H3 (role, two-sided): Spearman(n_a, C_ii) among wrong anchors with m_a > 0.
    M1 is supported if it is negative on >= 15 of 22 boards (low variance -> pair-capping role);
    M2 is supported if it is positive on >= 15 of 22 (low variance -> self-refuting role);
    otherwise the role split does not separate the mechanisms.
H4 (propagation as a cheaper predictor): Spearman(m_a, reach_a) > 0 among wrong anchors and
    |Spearman(m_a, reach_a)| > |Spearman(m_a, C_ii)| on >= 15 of 22 boards.
Descriptive: m_a of true vs wrong anchors (medians), Spearman(C_ii, reach_a), contradiction counts,
the share of total dual mass that is negative, and for the replication sets the sign of
Spearman(n_a, C_ii) and Spearman(m_a, C_ii) among the included anchors.

Caveat fixed in advance: the dual certificate is not unique. Strict-slack certificates are one
choice (maximal slack in a box); conclusions are only drawn when the replication sets agree.
"""

from sudoku_lp.paths import FORUM_PACKAGES, artifact
from fractions import Fraction
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import rankdata, spearmanr

sys.path.insert(0, str(Path(__file__).parent))
from lp_ordering_diagnostic import board_rows  # noqa: E402
from verifier.verify_adaptive_certificate import check_preprocessing, groups_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = FORUM_PACKAGES
FULL_BOARDS = (11, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 221, 251, 257, 284, 318,
               339, 360, 371)
OUTPUT = artifact("lp_mechanism.json")


def units():
    rows = [[9 * r + c for c in range(9)] for r in range(9)]
    cols = [[9 * r + c for r in range(9)] for c in range(9)]
    boxes = [[9 * (3 * (b // 3) + r) + 3 * (b % 3) + c for r in range(3) for c in range(3)] for b in range(9)]
    return rows + cols + boxes


UNITS = units()
PEERS = [sorted({p for u in UNITS if cell in u for p in u} - {cell}) for cell in range(81)]


def propagate(domains, cell, digit):
    """Naked and hidden singles after x_(cell,digit) = 1. Returns (eliminated, contradiction)."""
    dom = [set(d) for d in domains]
    before = sum(len(d) for d in dom)
    dom[cell] = {digit}
    queue = [cell]
    while True:
        while queue:
            c = queue.pop()
            if len(dom[c]) != 1:
                continue
            (v,) = dom[c]
            for p in PEERS[c]:
                if v in dom[p]:
                    dom[p].discard(v)
                    if not dom[p]:
                        return before - 81, True
                    if len(dom[p]) == 1:
                        queue.append(p)
        changed = False
        for unit in UNITS:
            for v in range(9):
                places = [c for c in unit if v in dom[c]]
                if not places:
                    return before - 81, True
                if len(places) == 1 and len(dom[places[0]]) > 1:
                    dom[places[0]] = {v}
                    queue.append(places[0])
                    changed = True
        if not changed:
            break
    return before - sum(len(d) for d in dom), False


def package_stats(path, board):
    proof = json.loads(path.read_text(encoding="utf-8"))
    domains, _, _ = check_preprocessing(proof, path.with_name(proof["base_matrix"]))
    candidates = [tuple(c) for c in proof["projection_columns"]]
    rows, _ = board_rows(board)
    if [tuple(c) for c in rows.candidates] != candidates:
        raise RuntimeError(f"{path.name}: candidate order differs from board_rows")
    points = np.load(artifact(f"lp_lowvar_points_{board}.npz"))["points"]
    mu, var = points.mean(axis=0), points.var(axis=0)
    solution = [int(d) - 1 for d in proof["solution"]]
    size = len(candidates)
    pos, neg, is_anchor = np.zeros(size), np.zeros(size), np.zeros(size, dtype=bool)
    for anchor, _ in proof["rows"]:
        if anchor is not None:
            is_anchor[anchor] = True
    for row, value in proof["dual"]:
        anchor = proof["rows"][row][0]
        if anchor is None:
            continue
        y = float(Fraction(value))
        if y > 0:
            pos[anchor] += y
        else:
            neg[anchor] -= y
    base_dual = sum(abs(float(Fraction(v))) for r, v in proof["dual"] if proof["rows"][r][0] is None)
    wrong = np.array([solution[c] != d for c, d in candidates])
    dsize = np.array([len(domains[c]) for c, _ in candidates])
    reach, contra = np.zeros(size), np.zeros(size, dtype=bool)
    for i, (c, d) in enumerate(candidates):
        reach[i], contra[i] = propagate(domains, c, d)
    return dict(mu=mu, var=var, pos=pos, neg=neg, anchor=is_anchor, wrong=wrong, dsize=dsize, reach=reach,
                contra=contra, base_dual=base_dual)


def rho(a, b):
    if len(a) < 3 or np.ptp(a) == 0 or np.ptp(b) == 0:
        return None
    return float(spearmanr(a, b)[0])


def partial_rho(a, b, z):
    ra, rb, rz = rankdata(a), rankdata(b), rankdata(z)
    design = np.column_stack((np.ones_like(rz), rz))
    res = lambda v: v - design @ np.linalg.lstsq(design, v, rcond=None)[0]  # noqa: E731
    ea, eb = res(ra), res(rb)
    return float(np.corrcoef(ea, eb)[0, 1])


def summarize(s, full):
    m = s["pos"] + s["neg"]
    sel = s["anchor"] & s["wrong"]
    used = sel & (m > 0)
    share = np.where(m > 0, s["neg"] / np.where(m > 0, m, 1), np.nan)
    out = {
        "anchors": int(s["anchor"].sum()), "wrong_anchors": int(sel.sum()), "wrong_anchors_with_mass": int(used.sum()),
        "rho_m_var_wrong": rho(m[sel], s["var"][sel]),
        "rho_share_var_wrong": rho(share[used], s["var"][used]),
        "negative_share_of_anchor_mass": float(s["neg"][s["anchor"]].sum() / m[s["anchor"]].sum()),
        "base_row_mass_fraction": float(s["base_dual"] / (s["base_dual"] + m.sum())),
        "median_m_true": float(np.median(m[s["anchor"] & ~s["wrong"]])) if (s["anchor"] & ~s["wrong"]).any() else None,
        "median_m_wrong": float(np.median(m[sel])),
    }
    if full:
        out.update({
            "rho_m_var_all": rho(m, s["var"]),
            "partial_rho_m_var_given_domain_wrong": partial_rho(m[sel], s["var"][sel], s["dsize"][sel]),
            "rho_m_reach_wrong": rho(m[sel], s["reach"][sel]),
            "rho_var_reach_wrong": rho(s["var"][sel], s["reach"][sel]),
            "contradictions": int(s["contra"].sum()),
            "median_reach_wrong": float(np.median(s["reach"][sel])),
        })
    return out


def main():
    only = [int(b) for b in sys.argv[1:]]
    report = {"full_lift": {}, "group_sparse_196": None, "pipeline": {}}
    for board in only or FULL_BOARDS:
        s = package_stats(PACKAGES / f"forum1106_{board}_fullstrict_certificate.json", board)
        report["full_lift"][str(board)] = summarize(s, True)
        print("full", board, flush=True)
    if only:
        print(json.dumps(report, indent=1))
        return
    s = package_stats(PACKAGES / "forum1106_196_groupsparse83_certificate.json", 196)
    report["group_sparse_196"] = summarize(s, False)
    for path in sorted(PACKAGES.glob("forum1106_*_pipeline_*_certificate.json")):
        board = int(path.name.split("_")[1])
        if not artifact(f"lp_lowvar_points_{board}.npz").exists():
            continue
        report["pipeline"][path.name] = summarize(package_stats(path, board), False)
        print("pipeline", path.name, flush=True)
    full = list(report["full_lift"].values())
    neg = lambda key: sum(v[key] is not None and v[key] < 0 for v in full)  # noqa: E731
    report["counts"] = {
        "H1_rho_m_var_wrong_negative": neg("rho_m_var_wrong"),
        "H2_partial_negative": neg("partial_rho_m_var_given_domain_wrong"),
        "H3_rho_share_var_negative": neg("rho_share_var_wrong"),
        "H3_rho_share_var_positive": sum(v["rho_share_var_wrong"] is not None and v["rho_share_var_wrong"] > 0
                                         for v in full),
        "H4_reach_better": sum(v["rho_m_reach_wrong"] is not None and v["rho_m_reach_wrong"] > 0 and
                               abs(v["rho_m_reach_wrong"]) > abs(v["rho_m_var_wrong"]) for v in full),
        "boards": len(full),
    }
    c = report["counts"]
    report["verdict"] = {
        "H1": c["H1_rho_m_var_wrong_negative"] >= 15,
        "H2": c["H2_partial_negative"] >= 15,
        "H3": "M1" if c["H3_rho_share_var_negative"] >= 15 else "M2" if c["H3_rho_share_var_positive"] >= 15
        else "undecided",
        "H4": c["H4_reach_better"] >= 15,
    }
    for name, group in (("pipeline", report["pipeline"].values()), ):
        group = list(group)
        report[f"{name}_replication"] = {
            "packages": len(group),
            "rho_share_var_negative": sum(v["rho_share_var_wrong"] is not None and v["rho_share_var_wrong"] < 0
                                          for v in group),
            "rho_m_var_negative": sum(v["rho_m_var_wrong"] is not None and v["rho_m_var_wrong"] < 0 for v in group),
        }
    OUTPUT.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"counts": report["counts"], "verdict": report["verdict"],
                      "pipeline_replication": report["pipeline_replication"],
                      "group_sparse_196": report["group_sparse_196"]}, indent=1))


if __name__ == "__main__":
    main()
