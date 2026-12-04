# Sudoku in Higher Dimensions: A Journey Beyond Backtracking

**sudoku-sa2** · Adaptive Sparse Sherali–Adams Relaxation and Exact Solution Certification

It started, as in [xkcd 356](https://xkcd.com/356/), with a question about support vector
machines. Kernel methods lift data into a higher-dimensional space where hidden structure becomes
linear. **Could a lifted representation do the same for a Sudoku, so that the solution appears
without search?**

Four days, 42 numbered experiments and about 200 commits later, the answer for the boards we
tried is **yes**, with a checkable proof:

- Write a Sudoku as a 0/1 linear program and lift it to the **degree-2 Sherali–Adams relaxation
  (SA-2)**, which adds a variable for every pair of compatible candidates.
- On **every uniquely solvable 9 × 9 board in our results** (about 320, including some of the
  hardest known) this relaxation contains **only the true solution**.
- Each such claim comes with an **exact rational certificate** that a ~400-line verifier using
  only the Python standard library checks.
- There is no branching or backtracking. A hard board takes **about 130 linear programs and
  1–3 minutes**, proof included.
- Boards with **several solutions** work too: all solutions are found and their number is proved.

The lab notebook, with every hypothesis registered in advance, is
[`RESEARCH_LOG.en.md`](RESEARCH_LOG.en.md). The original [`RESEARCH_LOG.md`](RESEARCH_LOG.md) is in
Estonian, the language of the collaboration, and is the canonical version.

> **Scope.** This is not a proof that SA-2 decides *every* 9 × 9 Sudoku. We found no
> counterexample, and every claim about a specific board is backed by a certificate. "Without
> search" means without combinatorial branching; the work is done by linear programming.
>
> **What the verifier checks.** A package whose `conditional_passes` list is empty is a chain of
> exact LP duals only: strong propagation (a dual of the plain LP), then one sparse SA-2 lift. That
> holds for [`certificates/lifted`](certificates/lifted), the four `*_lifted_*` multi-solution
> packages and the multi-solution packages of 13 of the 17 boards. All other packages, including
> those the pipeline writes, also contain *LP conditioning* steps, which use integrality
> ($x_t \le u < 1 \Rightarrow x_t = 0$). That these steps also hold in full SA-2 without rounding
> is a short argument on paper ([conditioning lemma](docs/ADAPTIVE_CERTIFICATE.md#conditioning-lemma)).

**Try it in the browser.** The [Sudoku lab](https://rihoworks.github.io/sudoku-sa2/demo/) ([source](demo/index.html)) shows the archived LP and SA-2 runs
on the same board, runs propagation and a bounded backtracking search in the browser, and has a
[geometry view](demo/index.html#geometry) that adds one anchor at a time and shows how the
relaxation shrinks. Open `demo/index.html` directly or run `python -m http.server 8000` and visit
`http://localhost:8000/demo/`.

---

## Contents

1. [The short version](#1-the-short-version)
2. [The mathematics](#2-the-mathematics)
3. [The story, in six acts](#3-the-story-in-six-acts)
4. [The final pipeline](#4-the-final-pipeline)
5. [Results](#5-results)
6. [What did not work, and why](#6-what-did-not-work-and-why)
7. [Why it works: what the certificates say](#7-why-it-works-what-the-certificates-say)
8. [Open questions](#8-open-questions)
9. [Running it yourself](#9-running-it-yourself)
10. [Repository map](#10-repository-map)
11. [How we worked](#11-how-we-worked)
12. [References](#12-references)

---

## 1. The short version

| Question | Answer (for the boards we tested) |
| --- | --- |
| Does the plain LP relaxation pin down the solution? | On 4 × 4, always. On hard 9 × 9, **no**: fractional points survive. |
| Does the degree-2 lift (SA-2)? | **Yes, on every unique 9 × 9 board in our results** (~320, of which 149 were not already decided by preprocessing). |
| Is that proved or only observed? | **Proved**: exact rational duals, checked by a standalone verifier. CI checks the tracked packages; the others can be regenerated. |
| Are all pair variables needed? | No. Typically 64–128 "anchors" out of ~230 candidates suffice. |
| How are they chosen? | 128 small random LPs on the plain relaxation; take the candidates whose value **varies least**, stable fractional ones first (`lowvar_mid`). |
| How fast? | 25–200 s per hard board on one desktop core, proof included. |
| Several solutions? | On all 17 tested boards SA-2 **found every solution and proved their number** (2–8), checked by the same verifier. |

---

## 2. The mathematics

### 2.1 Sudoku as a 0/1 linear system

Use one variable per **candidate**, a (cell, digit) pair: $x_{c,d} \in \{0, 1\}$. Sudoku has
324 "exactly one" constraints:

- every cell holds exactly one digit;
- every digit appears exactly once in each row, column and box.

Each is a linear equation $\sum_{i \in g} x_i = 1$ over a **group** $g$ of candidates. A Sudoku
solution is exactly a 0/1 vector satisfying all 324 equations.

The **LP relaxation** replaces $x \in \{0,1\}$ with $x \ge 0$. If it has only one feasible point,
that point is the solution. To test this for a known (or self-found) solution $x^*$, solve

$$
\min \; \sum_i (x^*_i - 1)\, x_i \quad\text{s.t.}\quad Ax = b,\; x \ge 0 .
$$

The negated optimum is the largest weight the relaxation can put on **wrong candidates**, the
*wrong mass*. If it is 0, the relaxation is decided.

### 2.2 The degree-2 Sherali–Adams lift

Multiply every group equation by one candidate variable $x_a$, the **anchor**, and introduce pair
variables $x_{ai} \approx x_a x_i$:

$$
\sum_{i \in g,\; i \text{ compatible with } a} x_{ai} \;=\; x_a \qquad \text{for every anchor } a \text{ and group } g \not\ni a .
$$

Candidates $i$ and $a$ are compatible when they share no group; incompatible pairs are 0 in every
solution. Every solution, with $x_{ai} = x_a x_i$, satisfies these **product rows**, so the lift
is still a relaxation, only tighter. With every candidate as an anchor this is the degree-2 level
of the Sherali–Adams hierarchy: for a hard 9 × 9 board about 230 candidates, 25 000 pair columns
and 50 000 rows.

A product row says *"if $a$ were true, group $g$ would still need a value compatible with $a$"*.
Combined, such rows express the forcing chains human solvers use, all at once and fractionally.

### 2.3 Exact certificates

A solver reporting "wrong mass = 0.0000000002" is not a proof. LP duality gives one: if a vector
$y$ satisfies

$$
A^\top y \le c, \qquad b^\top y = 0,
$$

then $c \cdot x \ge 0$ for every feasible $x$. Since $c \cdot x = -(\text{wrong mass})$, every
wrong candidate is 0.

We compute such a $y$ in **exact rational arithmetic**:

1. **Strict complementarity (Goldman–Tucker).** Find a dual that is tight on the support $T$ of the
   lifted solution and strictly slack elsewhere: $\max \delta$ subject to $A_T^\top y = c_T$,
   $A_N^\top y + \delta \le c_N$, $\lvert y\rvert \le \text{box}$, with the box growing
   $10^4 \to 10^6 \to 10^8$.
2. Round $y$ to a dyadic grid; the slack $\delta > 0$ absorbs the rounding error.
3. Repair the tight side exactly with a rational solve on a nonsingular
   $\lvert T\rvert \times \lvert T\rvert$ block.
4. Check everything with integers.

A **certificate package** holds the givens, the preprocessing certificates, the matrix (Matrix
Market) and the rational dual. [`verify_adaptive_certificate.py`](verifier/verify_adaptive_certificate.py)
rebuilds the Sudoku equations from scratch, uses only `fractions` and `json`, and runs as
`python -I -S verifier/verify_adaptive_certificate.py <package.json>`.
[`check_verifier_tamper.py`](verifier/check_verifier_tamper.py) corrupts packages in many ways
and requires the verifier to reject every copy.

### 2.4 Preprocessing

Before the lift, two eliminations shrink the board:

- **Strong propagation**: singles plus a bipartite-matching rule, certified by a dual of the plain
  LP.
- **LP conditioning**: if the plain LP bounds $x_a \le u < 1$, candidate $a$ is in no solution. In
  the lift this needs no rounding: if $x_a > 0$, the row $y_{a,\cdot}/x_a$ satisfies the plain LP
  with coordinate $a$ equal to 1, which the same dual rules out. So $x_a = 0$, and so is every pair
  containing $a$, provided the anchor rows of $a$ are in the lift.

The packages in [`certificates/lifted`](certificates/lifted) include those anchor rows, so for
them the verifier checks only LP duals. The other packages keep the conditioning steps and their
duals.

---

## 3. The story, in six acts

### Act I: "Surely the LP is enough" (steps 1–5)

- **4 × 4, exhaustively.** Every uniquely solvable 4 × 4 Sudoku is decided by single-candidate
  propagation, so the LP is trivially exact.
- **9 × 9.** The plain LP finds eliminations that simple rules miss; stronger rules cover 87% of
  them. On hard boards, however, the plain LP **stalls at exact fractional points**: a unique
  solution does not imply a unique LP point. Each unit's cell × digit table in the LP is doubly
  stochastic, hence a convex combination of permutations (Birkhoff–von Neumann). The plain LP is
  locally consistent, which is not enough.

### Act II: Going quadratic (steps 6–15)

- **Step 6.** Pair variables decided **all 12** boards on which the plain LP had stalled.
- **Step 7.** This is Sherali–Adams level 2. Two questions separate here: do the small
  *conditional* LPs (one candidate fixed at 1) stall, and does the *full* lift admit a fractional
  point? The full lift is stronger.
- **Steps 8–10.** On Norvig's `top95` and `hardest` and Tdoku's `forum_hardest` the full lift was
  often too big, so only some candidates became **anchors**. The first exact certificate and
  verifier date from here.
- **Steps 11–13.** An **oracle** measuring each anchor's true effect needed 11 anchors where
  heuristics needed 47. Small proofs exist; finding them is the hard part.
- **Step 14.** A **blind look-ahead** tries every candidate anchor and keeps the one that moves the
  LP most. It came within 1.24× of the oracle and proved three hard boards (Norvig `hardest` #2 and
  #6, Tdoku 1106 #2).
- **Step 15.** Standalone verifier, rebuilt equations, tamper tests.

### Act III: The cost wall (steps 16–26)

- **Step 16.** 50 random boards from Tdoku's `forum_hardest_1106`. **No counterexample**: no board
  stalled with positive wrong mass. But on 30 boards look-ahead ran out of its 20-minute budget;
  each round solves ~230 trial LPs on a growing model.
- **Steps 17–25.** Attempts to make look-ahead cheaper or smarter: warm starts, prefilters,
  several anchors per round, score caching, structural and dual signals, integrality-seeking scout
  directions. Most failed (see [§6](#6-what-did-not-work-and-why)). The common reason: **an
  anchor's usefulness depends on the direction the proof needs, and that direction depends on the
  unknown solution.**
- **Step 26.** A portfolio of variants proved 5 of 24 remaining budget boards; no variant
  dominated.

### Act IV: Just use everything (steps 27–31)

- **Step 27.** The **full** SA-2 lift on the 22 remaining budget boards: wrong mass numerically 0
  on **all 22**, but 0 of 22 solver duals could be turned into exact certificates.
- **Step 29.** The strict-complementarity method of §2.3 produced exact, verified proofs for **22
  of 22**. All 30 budget boards are now decided by SA-2.
- **Steps 30–31.** Reweighting a group-sparse dual shrank the proof of board #196 from 220 to
  **83 anchors** (an upper bound; the minimum may be smaller). **Doubling** grows the model
  32 → 64 → 96 → 128 → all along a cheap ordering, without trial LPs.

### Act V: The variance clue (steps 30b–38)

- **Covariance.** 128 random-objective LPs on the cheap *plain* relaxation give each candidate a
  variance $C_{ii}$. The sample is low-dimensional: participation ratio ≈ 16, against ≈ 27 for a
  matched null model.
- **Step 31a.** Highest variance first ("most uncertain = most informative") **failed on 5/5
  boards**; a random ordering mostly worked.
- **Step 32.** The reason was neither redundancy nor coverage: that ordering **leaves out every
  low-variance candidate**. Lowest variance first was sufficient on 5/5.
- **Step 33.** Low variance mostly means "almost always 0". Low-variance orderings suffice at
  64–128 anchors, full-lift duals put their weight on low-variance anchors (22/22 boards), and
  the ordering carried over to 9/9 new boards.
- **Step 34, the pipeline.** Variance ordering, doubling and an exact certificate: **all 55 boards
  left open after preprocessing, from three collections, proved exactly, 1–3 minutes each.** A
  full-lift proof took 35–64 minutes, and look-ahead failed within 20.
- **Step 37.** The "Nasty" puzzle from Aragón Artacho, Borwein and Tam's Douglas–Rachford paper,
  hard for their projection method: proved in **46 s with 64 anchors**.
- **Steps 35–38** explain why the ordering works; see [§7](#7-why-it-works-what-the-certificates-say).

### Act VI: All solutions, not one (step 39 onwards)

Remove the top-left 7 from the "Nasty" board and it has exactly **5** solutions. Our first
reaction was "then it is no longer a proper Sudoku". The collaborator's reply: *what kind of Sudoku
solver cannot find one solution out of five?* So the goal became to find **all** solutions and
**prove how many there are**, still without branching.

**The idea.** Let $P$ be the SA-2 relaxation projected onto the candidates and $S$ the solutions
found. If $P = \mathrm{conv}(S)$, every integral point of $P$ is a vertex of $\mathrm{conv}(S)$,
i.e. one of the found solutions, so the board has **exactly $\lvert S\rvert$ solutions**. A
statement about a polytope can be certified with LP duality.

**Finding.** Random-objective LPs end at vertices; integral vertices are solutions. With $k$
solutions known, search for a direction in which $P$ sticks out of $\mathrm{conv}(S_k)$. Either a
new vertex appears, or the checks below certify that there is none.

**Proving, in this order:**

1. **Support.** $P$ puts no weight outside the union of the solutions' candidates.
2. **Affine hull.** Every equation of $\mathrm{aff}(S)$ that does not follow from the Sudoku
   equations is proved with a minimum and a maximum LP. Without this, $P$ could leave
   $\mathrm{aff}(S)$ in a direction no facet sees.
3. **Facets.** One LP per facet of $\mathrm{conv}(S)$ inside $\mathrm{aff}(S)$.

Each check, "the maximum of $\ell^\top x$ over $P$ is $\beta$", gets an exact certificate as in
§2.3, built on the optimal **face** of the check.

**Result.** 17 boards: Nasty without the 7, and 16 forum boards with one clue removed. On **all
17** every solution was found and the count proved (2 to 8 solutions), with **no wrong count**.
The verifier works out the shape of $\mathrm{conv}(S)$ itself
([certificate format](docs/ADAPTIVE_CERTIFICATE.md)).

- **Mostly simplices, not always.** On 15 boards the solutions are affinely independent and
  $\mathrm{conv}(S)$ is a simplex. On #197−0 the 8 solutions span 6 dimensions (8 facets), on
  #219−59 the 7 solutions span 4 (6 facets).
- **#284−45.** Its first certificates failed: pair variables that mix two different solutions are
  not zero on the optimal face, they sit at exactly 1/4. Taking the support from an interior point
  of the face fixed all 11 missing certificates.
- **Cost** grows with model size (minutes at 64–96 anchors, hours at 192) and with the number of
  facets, one LP each.

---

## 4. The final pipeline

```
givens
  │  uniqueness pre-check (reference only, not part of the proof)
  ▼
strong propagation  ──►  certified by a plain-LP dual
  ▼
LP conditioning     ──►  each elimination certified by a small dual
  ▼
128 Gaussian-objective LPs on the plain relaxation  →  variance C_ii per candidate
  ▼
order anchors: lowvar_mid (default: 0.1 ≤ μ ≤ 0.9 first, then smallest C_ii)  or  var_low
  ▼
for k in 64, 96, 128, …, all:
    build SA-2 model with the first k anchors
    scout LP (fixed random integer objective)   → integral point?  that is the solution
    uniqueness LP (wrong mass w.r.t. that point) → 0?
        strict-slack dual → exact rational repair → integer check
        export certificate package → standalone verifier
        done
```

Code: [`lp_lowvar_pipeline.py`](experiments/lp_lowvar_pipeline.py). Typical cost: ~132 LPs, most
of them small, plus one strict-slack LP for the certificate.

---

## 5. Results

### Uniquely solvable boards

| Collection | Boards | Decided by propagation / conditioning | Needed SA-2 | SA-2 proved exactly |
| --- | ---: | ---: | ---: | ---: |
| Tdoku `forum_hardest_1106`, random 50 (step 16) | 50 | 0 / 5 | 45 | **45** |
| Norvig `top95` + `hardest` (steps 8, 34) | 106 | 32 / 72 | 2 | **2** |
| Tdoku `forum_hardest_1905_11+`, random 30 (step 34) | 30 | 0 / 7 | 23 | **23** |
| Tdoku `magictour_top1465`, random 30 (step 34) | 30 | 13 / 17 | 0 | – |
| "Nasty" Sudoku (step 37) | 1 | – | 1 | **1** |
| Tdoku `forum_hardest_1905_11+`, 100 new boards (steps 40–40b) | 100 | 0 / 22 | 78 | **78** |
| Tdoku `forum_hardest_1905` (rating below 11+), locked hold-out (final test) | 100 | 0 / 17 | 83 | **83** |

**Counterexamples found: 0.**

**Final hold-out test.** The claims in [`docs/FINAL_CLAIMS.md`](docs/FINAL_CLAIMS.md) were fixed and
committed before a locked sample of 100 boards was opened. The unchanged `lowvar_mid` pipeline gave
all 83 open boards an exact certificate accepted by the standalone verifier: 70 at 64 anchors and 13
at 96; median 26 s per board (90th percentile 62 s). All four claims held.

### Boards with several solutions

| Board | Solutions | Anchors | dim aff(S) | Facets | Exact certificates | Time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nasty − top-left 7 | **5 proved** | 96 | 4 | 5 | 6 / 6 | 16 min |
| #311−56 | **2 proved** | 96 | 1 | 2 | 3 / 3 | 10 min |
| #284−4 | **4 proved** | 96 | 3 | 4 | 5 / 5 | 12 min |
| #218−41 | **4 proved** | 96 | 3 | 4 | 5 / 5 | 15 min |
| #187−64 | **3 proved** | 96 | 2 | 3 | 4 / 4 | 10 min |
| #101−20 | **2 proved** | 128 | 1 | 2 | 3 / 3 | 33 min |
| #97−37 | **4 proved** | 128 | 3 | 4 | 5 / 5 | 34 min |
| #318−34 | **3 proved** | 128 | 2 | 3 | 4 / 4 | 31 min |
| #318−54 | **5 proved** | 128 | 4 | 5 | 8 / 8 (one extra affine equation) | 46 min |
| #343−42 | **3 proved** | 192 | 2 | 3 | 4 / 4 | 3.0 h |
| #343−68 | **5 proved** | 192 | 4 | 5 | 6 / 6 | 3.0 h |
| #371−28 | **5 proved** | 192 | 4 | 5 | 6 / 6 | 3.4 h |
| #197−0 | **8 proved** | 192 | 6 | 8 | 9 / 9 | 5.1 h |
| #284−45 | **8 proved** (interior support) | 128 | 7 | 8 | 15 / 15 | 1.6 h + 3 h |
| #339−62 | **6 proved** | 192 | 5 | 6 | 11 / 11 (two extra affine equations) | 2.9 h |
| #257−68 | **4 proved** | 192 | 3 | 4 | 5 / 5 | 2.2 h |
| #219−59 | **7 proved** (`lowvar_mid`) | 64 | 4 | 6 | 7 / 7 (not a simplex) | 6 min |

"#284−45" is forum board 284 with the clue in cell 45 removed. With the `lowvar_mid` ordering
most of these need fewer anchors (192 → 96 on four boards).

### Pipeline, 30 budget boards

| Ordering | Exact proofs | Proved at 64 / 96 / 128 anchors | Time per board |
| --- | ---: | --- | --- |
| `var_low` | 30 / 30 | 0 / 28 / 2 | median 74 s (55–175 s) |
| `lowvar_mid` | 30 / 30 | 8 / 20 / 2 | median 74 s (26–197 s) |

In a pre-registered test on 48 new boards, `lowvar_mid` proved 24 boards at 64 anchors and
`var_low` 12 (p = 0.004); it is the default.

### What is proved and what is measured

Every claim "this board has exactly k solutions" rests on a certificate that the
standard-library verifier checks in exact arithmetic, whatever machine produced it. Everything
else is a measurement: times, anchor counts, success rates, and statements that a model is *not*
yet exact at some size (a fractional vertex from a floating-point solver). The anchor count at
which a board is first proved is an upper bound, not a minimum. Times depend on hardware and
load.

---

## 6. What did not work, and why

Each row was a pre-registered hypothesis.

| Step | Idea | What happened | Why (as far as we know) |
| --- | --- | --- | --- |
| 2 | Find a fractional point on 4 × 4 | None exist for unique 4 × 4 puzzles | Singles propagation already decides them |
| 3–4 | Plain LP is enough on 9 × 9 | Stalls with exact fractional points | Unit tables are doubly stochastic: locally consistent, globally loose |
| 12 | Grow anchors along a compatibility network | 2.1× more anchors than the simple rule | Ignores whether a candidate is already decided; ~41% of picks were useless |
| 13 | Predict anchor usefulness from static features | Best feature barely beat fractionality (ρ 0.554 vs 0.540) | Usefulness depends on the proof's direction, which static features cannot see |
| 17 | Warm-started look-ahead ≥ 2× faster | 1.7× | Late rounds add hundreds of rows per anchor |
| 18 | Skip trial LPs predicted to have zero impact | Correct, but no speed-up | The skipped LPs were already the cheap ones |
| 19, 25 | Several anchors per round | Fewer rounds, but the gains do not add up and the model grows up to +130% | In half of the rounds the extra anchors added nothing |
| 20 | Cache scores / rank by early dual-simplex bounds | The next best anchor is in the previous top 20 only half the time; early bounds ≈ 0 | Scores are unstable and the LPs are heavily degenerate |
| 21 | Anchor activation is local | No locality beyond chance | It mostly reflects the random scout direction, not the proof |
| 22 | Blind "relaxation width" metrics | Correlation with true usefulness ≈ 0.10 (best 0.28) | Random directions in 230 dimensions rarely hit the one the proof needs |
| 23 | Read future proof anchors off scout-LP duals | AUC 0.41, slightly *anti*-predictive | Scout duals certify a random objective, unrelated to the proof |
| 24a | Drop box-product rows (or keep only cell products) | Without boxes: same strength but **slower** (325 s vs 0.6 s). Cell-only: no stronger than the plain LP | Redundant rows help the solver; cell products work only with row and column products |
| 27 | Use the full lift's numerical dual as the certificate | 0/22 rationalized; dense duals (228/232 anchors) | Degenerate optimum; fixed by strict complementarity (step 29) |
| 28 | Nearest-neighbour prefilter for anchors | Recall@20 0.61 vs random 0.47, below the pre-registered bar | Similar boards do not share useful anchors strongly enough |
| 29 | Off-the-shelf exact LP (PySCIPOpt) | The wheel had no exact mode | Built our own certificate method instead |
| 31a | High variance first | 0/5 sufficient at 128 anchors | It excludes all low-variance candidates, and those carry the proof |
| 32 | Schur-complement "diversity" ordering | Not built | Low correlation did not predict sufficiency |
| 33 | Low variance helps already at 32–64 anchors | All orderings are equal there; the advantage appears as a jump at 96 | Sufficiency is a threshold phenomenon |
| 35 | Cheap propagation "reach" predicts dual weight | 0/22 boards better than variance | Reach correlates with variance, not with the dual |
| 36 | Rows with *uncertain* partners matter most | Opposite: without rows with stable partners 0/30 sufficient, without uncertain ones 14/30 | The proof needs ties among the stable candidates (confirmed in step 38) |
| 40 | Fractionality of one LP point (classic partial RLT) | Worse than random at 96 anchors (16/30 vs 20–23) | The candidates the proof needs are stable across optima, not fractional at one of them |

---

## 7. Why it works: what the certificates say

- **Two roles (step 35, all 22 full-lift proofs).** A product row $\sum_i x_{ai} = x_a$ enters a
  proof either
  - **as a cap**, $\sum_i x_{ai} \le x_a$: an almost excluded $a$ forces its pairs to be small, or
  - **as an expansion**: $x_a$ is written as the sum of its pairs and refuted through them.

  The dual mass splits about 50/50 between the roles. Low-variance anchors are mostly **caps**,
  high-variance candidates are **expanded** (Spearman −0.61 … −0.83, 22/22 boards; the same on the
  group-sparse and pipeline proofs).
- **Causal test (steps 36, 38).** Remove a third of the anchor rows and solve again:

  | Rows removed | Sufficient |
  | --- | ---: |
  | none | 30 / 30 |
  | random third | 2–3 / 30 |
  | rows whose partners are **stable** | **0 / 30** |
  | rows with an **uncertain** partner | **14 / 30** |

  A matched design separated "partner is stable" from "partner is itself an anchor": stability is
  what matters (15/30 vs 0/30 at equal closure; 2 vs 0 at equal stability).

**The picture.** The proof first pins down the block of nearly excluded candidates *among
themselves*. That rigid block caps the pair variables of the uncertain candidates, which are then
refuted by expansion. Remove the ties inside the stable block and the argument collapses. Variance
sampling finds that block without knowing the solution.

---

## 8. Open questions

- **Missing exact duals.** On #284−45 and nasty−7 the 96-anchor `lowvar_mid` hull is numerically
  there, but one facet check gets no exact dual.
- **Group anchors and projected SA-2 cuts** (Sherali and Adams 1998; Sherali, Lee and Kim 2005).
- **Non-simplex hulls.** How often are the solutions affinely dependent on larger samples?
- **Does SA-2 decide every unique 9 × 9 Sudoku?** No counterexample, and no proof.
- **Minimal anchor sets.** 83 suffice on #196, and greedy removal keeps about 45 of 64 on other
  boards. Can the stable block be identified directly?
- **A full machine check on the original domains.** The step from the strong-propagation domains
  to full SA-2 is on paper ([conditioning lemma](docs/ADAPTIVE_CERTIFICATE.md#conditioning-lemma)).
- **16 × 16 and larger boards.**
- **A command-line tool**: solve a board, write a certificate, verify it.

---

## 9. Running it yourself

Python 3.12 with NumPy, SciPy and HiGHS (`highspy`); the versions used are pinned in
[`requirements.txt`](requirements.txt).

```powershell
python -m pip install -r requirements.txt
python -m pip install -e .
```

Run experiments as `python experiments/<name>.py` from the repository root. Without the editable
install, add the repository root to `PYTHONPATH`. The research log's commands use the Windows
form `".deps;."`; on Linux and macOS the separator is `:`.

Prove the "Nasty" Sudoku and verify the certificate:

```powershell
python experiments/lp_user_puzzle.py nasty
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/user_nasty_pipeline_lowvar_mid_64_certificate.json
```

Run the pipeline on the 30 budget boards (5 workers, about 15 minutes):

```powershell
python experiments/lp_lowvar_pipeline.py budget
```

The verifier needs only the standard library; `-I -S` keeps site packages and the project
directory out of it. Generated packages go to `certificates/forum_sample/` (about 2 GB,
git-ignored) and can be regenerated with the commands in the research log;
[`package_manifest.tsv`](docs/package_manifest.tsv) lists the SHA-256 of the 898 packages we
checked. A regenerated package can differ in its dual multipliers; the verifier decides whether
it is valid.

---

## 10. Repository map

```text
sudoku_lp/      shared code: candidate model, preprocessing, lift, exact duals, export, paths
verifier/       standard-library verifier and tamper test (run with python -I -S)
experiments/    one script per research-log step
data/           input boards
results/stepNN/ outputs of step NN (results/audit/ for the audits)
certificates/   tracked proof packages; forum_sample/ holds generated ones (git-ignored)
docs/           certificate format, pre-registration hashes, literature register
```

Module names match the research log, including early experiments (steps 2–13) that became shared
code.

| Area | Files |
| --- | --- |
| Lab notebook | [`RESEARCH_LOG.en.md`](RESEARCH_LOG.en.md), [`RESEARCH_LOG.md`](RESEARCH_LOG.md) (Estonian, canonical), [`check_log_translation.py`](docs/check_log_translation.py), [`AGENTS.md`](AGENTS.md) (logging rules), [`preregistration_hashes.txt`](docs/preregistration_hashes.txt), [`commit_hash_map.tsv`](docs/commit_hash_map.tsv) (hashes cited before 2026-12-01 → current) |
| Model | [`lp_experiment_adaptive_9x9.py`](sudoku_lp/lp_experiment_adaptive_9x9.py) (`Rows`, product rows), [`lp_anchor_lookahead_experiment.py`](sudoku_lp/lp_anchor_lookahead_experiment.py) (`keys_for`) |
| Preprocessing | [`lp_experiment_rules_9x9.py`](sudoku_lp/lp_experiment_rules_9x9.py), [`lp_experiment_quadratic_9x9.py`](sudoku_lp/lp_experiment_quadratic_9x9.py) (LP conditioning) |
| Exact certificates | [`lp_strict_dual.py`](sudoku_lp/lp_strict_dual.py), [`export_adaptive_certificate.py`](sudoku_lp/export_adaptive_certificate.py), [`verify_adaptive_certificate.py`](verifier/verify_adaptive_certificate.py), [`check_verifier_tamper.py`](verifier/check_verifier_tamper.py), [`ADAPTIVE_CERTIFICATE.md`](docs/ADAPTIVE_CERTIFICATE.md) |
| Pipeline | [`lp_lowvar_pipeline.py`](experiments/lp_lowvar_pipeline.py), [`lp_user_puzzle.py`](experiments/lp_user_puzzle.py) |
| Look-ahead | `lp_blind_lookahead_experiment.py`, `lp_lookahead_warm.py`, `lp_batch_benchmark.py`, `lp_ids_*`, `lp_portfolio_*` |
| Full lift | `lp_full_sa2_check.py`, `lp_full_sa2_exact.py`, `lp_group_sparse_dual.py` |
| Variance and mechanism | `lp_covariance_*.py`, `lp_doubling.py`, `lp_ordering_*.py`, `lp_lowvar_study.py`, `lp_mechanism.py`, `lp_row_ablation.py`, `lp_row_closure.py`, `lp_anchor_relations.py`, `lp_anchor_ablation.py`, `lp_predictor_confirm.py` |
| Several solutions | [`lp_multi_solution.py`](experiments/lp_multi_solution.py), [`lp_multi_solution_timed.py`](experiments/lp_multi_solution_timed.py), [`lp_lifted_support.py`](experiments/lp_lifted_support.py), [`export_count_certificates.py`](experiments/export_count_certificates.py), [`lifted_conditioning.py`](experiments/lifted_conditioning.py) |
| Inputs | [`data/`](data) (Norvig, Tdoku and scaled 16 × 16 boards, 9 × 9 control sample) |
| Results | [`results/stepNN/`](results): `*.json` summaries, `*.jsonl` per-job records, `*_progress.log`; [`results/audit/`](results/audit) |
| Proof packages | [`certificates/`](certificates) (tracked); `certificates/forum_sample/` (generated, git-ignored) |

---

## 11. How we worked

- **Pre-registration.** Hypotheses and pass/fail criteria were committed before every experiment
  (for overnight runs, their SHA-256 with a timestamp). Failed hypotheses are logged as failed.
- **Exact over numerical.** A board counts as proved only with a certificate the standalone
  verifier accepts.
- **Human + AI collaboration.** The research direction, many key ideas and several corrections came
  from the human collaborator: integrality-seeking scout directions, covariance, "mean or
  variance?", the affine hull before the facets, and treating multi-solution boards as first-class.
  Implementation, runs and the log were done with Claude (Anthropic); Codex reviewed the code.

---

## 12. References

- H. D. Sherali, W. P. Adams. A hierarchy of relaxations between the continuous and convex hull
  representations for zero-one programming problems. *SIAM J. Discrete Math.* 3(3), 1990.
- A. J. Goldman, A. W. Tucker. Theory of linear programming. In *Linear Inequalities and Related
  Systems*, 1956 (strict complementarity).
- F. J. Aragón Artacho, J. M. Borwein, M. K. Tam. Recent results on Douglas–Rachford methods for
  combinatorial optimization problems. [arXiv:1305.2657](https://arxiv.org/abs/1305.2657), 2013
  (the "Nasty" Sudoku).
- A. Bartlett et al. [An integer programming model for the Sudoku problem](https://langvillea.people.charleston.edu/sudoku5.pdf).
- D. E. Knuth. [Dancing Links](https://arxiv.org/abs/cs/0011047) (exact cover baseline).
- I. Lynce, J. Ouaknine. [Sudoku as a SAT problem](https://sat.inesc-id.pt/~ines/publications/aimath06.pdf).
- P. Norvig. [Solving Every Sudoku Puzzle](https://www.norvig.com/sudoku.html) (`top95`, `hardest`).
- T. Dillon. [Tdoku benchmarks](https://github.com/t-dillon/tdoku/blob/master/benchmarks/README.md)
  (`forum_hardest_1106`, `forum_hardest_1905_11+`, `magictour_top1465`).
- HiGHS: [highs.dev](https://highs.dev).
- R. Munroe. [xkcd 356: Nerd Sniping](https://xkcd.com/356/).

## License

The code and documentation are released under the [MIT License](LICENSE). The puzzle collections in
[`data/`](data) come from the sources listed above and keep their own terms; see
[`data/scaled_sudoku_LICENSE.txt`](data/scaled_sudoku_LICENSE.txt) for the scaled boards.
