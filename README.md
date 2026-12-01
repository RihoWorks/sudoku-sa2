# Sudoku in Higher Dimensions: A Journey Beyond Backtracking

**sudoku-sa2** · Adaptive Sparse Sherali–Adams Relaxation and Exact Solution Certification

It started, as in [xkcd 356](https://xkcd.com/356/), with an innocent question about support vector machines. Kernel methods lift data
into a higher-dimensional space where hidden structure becomes linear. **Could a lifted
representation do the same for a Sudoku, so that the solution simply *appears* without any
search?**

Four days, 42 numbered experiments and about 190 commits later, the answer for the boards we
tried is **yes**, with a mathematically checkable proof attached:

- Write a Sudoku as a 0/1 linear program and lift it to the **degree-2 Sherali–Adams relaxation
  (SA-2)**, which adds a variable for every pair of compatible candidates.
- On **every uniquely solvable 9 × 9 board we tested**, roughly 220 boards including some of the
  hardest known, this relaxation turned out to contain **only the true solution**. Some boards
  were decided earlier by propagation and LP conditioning; the hard ones are where SA-2 was
  needed.
- That claim comes with an **exact rational certificate**: an integer/fraction dual vector that a
  ~400-line verifier using only the Python standard library can check.
- No branching and no backtracking happen inside the method. A solver can find the solution and
  prove its uniqueness with **about 130 linear programs and 1–3 minutes per hard board**.

This README tells the story: the ideas, the mathematics, what worked, and the many things that did
**not** work and why. The day-by-day lab notebook, with every hypothesis registered in advance,
every result and every mistake, is [`RESEARCH_LOG.en.md`](RESEARCH_LOG.en.md) in English. The
original, [`RESEARCH_LOG.md`](RESEARCH_LOG.md), is written in Estonian, the language of the
collaboration; it is canonical, and both files get every new entry.

> **Scope, said honestly.** This is not a proof that SA-2 decides *every* 9 × 9 Sudoku. We have
> found no counterexample among the boards we tried, and every claim about a specific board is
> backed by a certificate. "Without search" means without combinatorial branching. The work is
> done by linear programming, which is polynomial time but not cheap.
>
> **What exactly the verifier checks.** Every exported package is a chain of exact LP duals only:
> strong propagation (a dual of the plain LP), then one sparse SA-2 lift on the resulting domains.
> Earlier packages also used *LP conditioning*, which removes a candidate because the plain LP
> bounds it below 1; strictly, that is an integer rounding step. Step 42c moved those eliminations
> into the lift (the eliminated candidate gets its own anchor rows), so no rounding is left in any
> checked chain. That full SA-2 on the original domains decides the same boards follows from a
> short argument on paper ([conditioning lemma](docs/ADAPTIVE_CERTIFICATE.md#conditioning-lemma)).

**Try it in the browser.** Open the [Sudoku lab](demo/index.html) locally to compare the archived LP and SA-2
experiments on the same board. The demo also runs Sudoku propagation and a bounded
backtracking comparison in your browser. Open `demo/index.html` directly or serve
the repository with `python -m http.server 8000` and visit
`http://localhost:8000/demo/`. To refresh the data from the repository's artifacts,
run `python -B demo/build_data.py` from the repository root.

The [geometry panel](demo/index.html#geometry) uses common 2D coordinates for
all rounds of each board. It shows the convex hull of feasible points and a
numerical outer approximation from 64 support directions. Exact certificates
give the final point and triangle. The slider adds one anchor at a time for
both boards, from 0 to 24 or 0 to 96. Playback shows the measured projections.
Where the same support value occurs at both ends of a range on the three-solution
board, the tighter endpoint supplies a feasible point for every prefix in
between. To regenerate the projections and the
downloadable candidate-space points, install `requirements.txt`
and run `python -B demo/build_geometry.py`.
To verify the fractional witness at 19 anchors and the exact point at 20,
run `python -B demo/certify_geometry_jump.py --verify-only`.

---

## Contents

1. [The short version](#1-the-short-version)
2. [The mathematics](#2-the-mathematics)
3. [The story, in six acts](#3-the-story-in-six-acts)
4. [The final pipeline](#4-the-final-pipeline)
5. [Results](#5-results)
6. [What did not work, and why](#6-what-did-not-work-and-why)
7. [Why it works: what the certificates say](#7-why-it-works-what-the-certificates-say)
8. [Open questions and current work](#8-open-questions-and-current-work)
9. [Running it yourself](#9-running-it-yourself)
10. [Repository map](#10-repository-map)
11. [How we worked](#11-how-we-worked)
12. [References](#12-references)

---

## 1. The short version

| Question | Answer (for the boards we tested) |
| --- | --- |
| Does the plain LP relaxation of Sudoku pin down the solution? | On 4 × 4, always. On hard 9 × 9, **no**: fractional points survive. |
| Does the degree-2 lift (SA-2) pin it down? | **Yes, on every unique 9 × 9 board tried** (~220, incl. 55 that needed the full machinery). |
| Can we prove it, not just observe it numerically? | **Yes**: exact rational duals, checked by a standalone verifier. All 898 proof packages re-checked with the current verifier. |
| Do we need *all* the pair variables? | No. Typically 64–128 well-chosen "anchors" out of ~230 suffice. |
| How do we choose them? | Run 128 tiny random LPs on the plain relaxation and take the candidates whose value **varies least**, stable fractional ones first (`lowvar_mid`, steps 40–40b). |
| How fast? | 25–200 s per hard board on one desktop core, including the proof. |
| And boards with several solutions? | On all 17 tested boards SA-2 **found all solutions and proved their number** (2–8), with no branching, and every count is checked by the standalone verifier (steps 39–42). |

---

## 2. The mathematics

### 2.1 Sudoku as a 0/1 linear system

Use one variable per **candidate**, a (cell, digit) pair: $x_{c,d} \in \{0, 1\}$. Sudoku has
four families of "exactly one" constraints, 324 equations in all:

- every cell holds exactly one digit;
- every digit appears exactly once in each row, column and box.

Each is a linear equation $\sum_{i \in g} x_i = 1$ over a **group** $g$ of candidates. A
Sudoku solution is exactly a 0/1 vector satisfying all 324 equations.

The **LP relaxation** replaces $x \in \{0,1\}$ with $x \ge 0$. If the relaxation has only
one feasible point, that point is the solution and no search is needed.

To test that, we use the known (or self-found) solution $x^*$ and solve

$$
\min \; \sum_i (x^*_i - 1)\, x_i \quad\text{s.t.}\quad Ax = b,\; x \ge 0 .
$$

The negated optimum is the largest total weight the relaxation can put on **wrong candidates**,
the *wrong mass*. If it is 0, the relaxation is decided.

### 2.2 The degree-2 Sherali–Adams lift

Multiply every group equation by a single candidate variable $x_a$, called the **anchor**, and
introduce pair variables $x_{ai} \approx x_a x_i$:

$$
\sum_{i \in g,\; i \text{ compatible with } a} x_{ai} \;=\; x_a \qquad \text{for every anchor } a \text{ and group } g \not\ni a .
$$

Here $i$ is compatible with $a$ when the two share no group; incompatible pairs are 0 in
every solution. Every true solution, with $x_{ai} = x_a x_i$, satisfies these **product rows**,
so the lift is still a relaxation, but a much tighter one. With every candidate as an anchor this
is exactly the degree-2 level of the Sherali–Adams hierarchy. For a hard 9 × 9 board that means
about 230 candidates, 25 000 pair columns and 50 000 rows.

Intuition: the product row says *"if $a$ were true, the group $g$ would still need a value
compatible with $a$"*. Chained together, such rows express the forcing chains human solvers use,
but all at once and fractionally.

### 2.3 Exact certificates

A numerical LP saying "wrong mass = 0.0000000002" is not a proof. LP duality gives one: if there
is a vector $y$ with

$$
A^\top y \le c, \qquad b^\top y = 0,
$$

then $c \cdot x \ge 0$ for every feasible $x$. Because $c \cdot x = -(\text{wrong mass})$,
every wrong candidate must be 0.

We compute such a $y$ in **exact rational arithmetic**:

1. **Strict complementarity (Goldman–Tucker).** We look for a dual that is tight exactly on the
   support $T$ of the lifted solution and *strictly* slack everywhere else. We solve
   $\max \delta$ subject to $A_T^\top y = c_T$, $A_N^\top y + \delta \le c_N$ and
   $\lvert y\rvert \le \text{box}$. The box escalates $10^4 \to 10^6 \to 10^8$.
2. Round $y$ to a dyadic grid. The slack $\delta > 0$ absorbs the rounding error on the loose
   side.
3. **Repair the tight side exactly** with a rational solve on a nonsingular $\lvert T\rvert \times \lvert T\rvert$
   block, chosen by LU pivoting.
4. Check everything with integers.

The resulting **certificate package** contains the givens, the preprocessing evidence, the matrix
in Matrix Market format and the rational dual. It is checked by
[`verify_adaptive_certificate.py`](verifier/verify_adaptive_certificate.py). The verifier rebuilds the
Sudoku equations from scratch, uses only `fractions` and `json`, and runs as
`python -I -S verifier/verify_adaptive_certificate.py <package.json>`. Tamper tests (corrupt a dual entry,
a row, the solution, …) are rejected; see [`check_verifier_tamper.py`](verifier/check_verifier_tamper.py).

### 2.4 Preprocessing, which is also certified

Before the lift we run two sound eliminations:

- **Strong propagation**: singles plus a bipartite-matching rule. Its result is certified by a
  dual of the plain LP.
- **LP conditioning**: if the plain LP bounds $x_a \le u < 1$, candidate $a$ lies in no
  solution. On its own this is a rounding step ($x_a$ is 0 or 1). In the lift it is not needed:
  if $x_a > 0$, the row $y_{a,\cdot}/x_a$ satisfies the plain LP with coordinate $a$ equal to 1,
  which the same dual rules out, so $x_a = 0$ and every pair containing $a$ is 0 as well. This
  needs the anchor rows of $a$ in the lift.

Each elimination carries its own small dual in the certificate package. Since step 42c the
published packages put the anchor rows of every conditioned candidate into the lift instead, so
the verifier checks a chain of LP duals with no rounding at all.

---

## 3. The story, in six acts

### Act I: "Surely the LP is enough" (steps 1–5)

- **Step 2, 4 × 4, exhaustive.** Every uniquely solvable 4 × 4 Sudoku is fully decided by
  single-candidate propagation, so the LP is trivially exact. Unsatisfying.
- **Steps 3–4, 9 × 9.** The plain LP finds eliminations that simple rules miss. Stronger rules
  cover 87% of them. But on hard boards the plain LP **stalls with exact fractional points**,
  and a unique discrete solution does not imply a unique LP point. A neat fact explains why:
  every unit's cell × digit table in the LP is doubly stochastic, so by Birkhoff–von Neumann it
  is a convex combination of permutations. The plain LP is "locally consistent", which is not
  enough.

### Act II: Going quadratic (steps 6–15)

- **Step 6.** Adding pair variables (the quadratic lift) decided **all 12** boards on which the
  plain LP had stalled.
- **Step 7.** We recognised this as Sherali–Adams level 2 and separated two questions. Do the
  small *conditional* LPs (one candidate fixed at 1) stall? Does the *full* lift admit a
  fractional point? These are different, and the full lift is stronger.
- **Steps 8–10.** On independent collections (Norvig `top95` and `hardest`, Tdoku `forum_hardest`)
  the full lift was often too big to solve quickly, so we started **choosing anchors**: only some
  candidates get product rows. We also built the first exact certificate and the first verifier.
- **Steps 11–13.** What makes an anchor useful? An **oracle** that measures each anchor's true
  effect needed only 11 anchors where heuristics needed 47. Small proofs exist; finding them is
  the hard part. That theme stays with us until the end.
- **Step 14.** A fully **blind look-ahead**: try every candidate anchor and keep the one that
  moves the LP most. It came within 1.24× of the oracle and produced the first exact SA-2
  uniqueness proofs for three hard boards (Norvig `hardest` #2 and #6, Tdoku 1106 #2).
- **Step 15.** Independent verification: standalone verifier, rebuilt equations, tamper tests.

### Act III: The cost wall (steps 16–26)

- **Step 16, the counterexample hunt.** 50 random boards from Tdoku's `forum_hardest_1106`. **No
  counterexample**: no board ever stalled with positive wrong mass. But on 30 boards the look-ahead
  ran out of its 20-minute budget. Each round solves ~230 trial LPs on a growing model.
- **Steps 17–25.** A long campaign to make look-ahead cheaper or smarter: warm starts, zero-impact
  prefilters, several anchors per round, score caching, activation structure, blind utility
  metrics, dual structure, reduced row types and integrality-seeking scout directions. Most of
  this failed (see [§6](#6-what-did-not-work-and-why)), but it taught us a central lesson:
  **an anchor's usefulness depends on the direction the proof needs, and that direction depends
  on the unknown solution.**
- **Step 26, portfolio.** Run several variants in parallel and stop at the first proof. 5 of 24
  budget boards were proved, and no single variant dominated.

### Act IV: Brute honesty: just use everything (steps 27–31)

- **Step 27.** Solve the **full** SA-2 lift on the 22 remaining budget boards. Numerically, the
  wrong mass was 0 on **all 22**. But the HiGHS duals would not rationalize: 0 of 22 exact
  certificates.
- **Step 29.** The **strict-complementarity certificate** method of §2.3 was built for this. It
  produced exact, verified proofs for **22 of 22** full-lift boards. Together with earlier sparse
  proofs, **all 30 budget boards are now exactly SA-2 decided.**
- **Steps 30–31.** How small can a proof be? Iterative reweighting of a group-sparse dual shrank
  board #196 from 220 to **83 anchors**, with an exact proof. That shows 83 suffice; the true
  minimum may be smaller. We also introduced **doubling**: grow the model 32 → 64 → 96 → 128 →
  all along a cheap ordering, with no trial LPs at all.

### Act V: The variance clue (steps 30b–38)

- **Covariance.** Sample 128 random-objective LPs on the cheap *plain* relaxation and compute each
  candidate's variance $C_{ii}$. The sample turned out to be low-dimensional: participation
  ratio ≈ 16, against ≈ 27 for a matched null model.
- **Step 31a.** We tried the anchors with the *highest* variance first, reasoning that the most
  uncertain candidates were the most informative. This **failed on 5/5 boards**, while a random
  ordering mostly worked.
- **Step 32, diagnosing the failure.** It was neither redundancy nor coverage. The high-variance
  ordering **completely excludes the low-variance candidates**, and the reversed ordering (lowest
  variance first) was sufficient on 5/5 boards. A planned Schur-complement "diversity" ordering
  was dropped.
- **Step 33.** Low variance here mostly means "almost always 0". The low-variance orderings reach
  sufficiency at 64–128 anchors, the full-lift duals put their weight on low-variance anchors
  (22/22 boards), and the ordering generalised to 9/9 new boards.
- **Step 34, the pipeline.** 128 tiny LPs give the variance ordering, doubling grows the model, and
  an exact certificate closes it. **All 55 boards that preprocessing left open, from three
  collections, were proved exactly, each in 1–3 minutes.** That compares with 35–64 minutes per
  full-lift proof and with look-ahead failing in 20 minutes.
- **Steps 35–38, why.** See [§7](#7-why-it-works-what-the-certificates-say).
- **Step 37, the "Nasty" Sudoku.** A board the user identified as the "Nasty" puzzle from Aragón
  Artacho, Borwein and Tam's Douglas–Rachford paper, where their projection method struggled. Our
  pipeline proved it in **46 s with 64 anchors**. (It is a different kind of method, so this is not
  a race, but "near-solutions" do not trouble the SA-2 relaxation.)

### Act VI: From a single point to the geometry of all solutions (step 39)

Everything so far assumed a unique solution. The collaborator asked what happens when there are
several. The question came from a slip: while discussing the "Nasty" board we had mentioned
removing its top-left 7, and that board turned out to have exactly **5** solutions. Our first
reaction was "then it is no longer a proper Sudoku". The collaborator's reply: *what kind of
Sudoku solver cannot find one solution out of five?* So the new goal was to find **all**
solutions and **prove how many there are**, still without a single discrete branch.

**The idea.** Let $P$ be the SA-2 relaxation projected onto the candidate variables and $S$ the
set of solutions found. If $P = \operatorname{conv}(S)$, the relaxation is exactly the polytope of
the solutions. Every integral point of $P$ is then a vertex of $\operatorname{conv}(S)$, i.e. one of
the found solutions, so the board has **exactly $\lvert S\rvert$ solutions**. That is a statement about a
polytope, and polytopes can be certified with LP duality.

**Finding.** Random-objective LPs end at vertices (IPM with crossover). Integral vertices are
solutions. Once $k$ solutions are known, we look for a direction in which $P$ sticks out of
$\operatorname{conv}(S_k)$. Either a new vertex appears, or the check below certifies that there is
none.

**Proving, in the order the collaborator insisted on:**

1. **Support.** One LP shows that $P$ puts no weight outside the union of the solutions'
   candidates.
2. **Affine hull first.** If $\operatorname{conv}(S)$ is lower-dimensional, checking its facets is
   not enough, because $P$ could leave $\operatorname{aff}(S)$ in a direction no facet sees. So
   every equation of $\operatorname{aff}(S)$ that does not already follow from the Sudoku equations
   is proved with a minimum and a maximum LP.
3. **Facets.** One LP per facet of $\operatorname{conv}(S)$ inside $\operatorname{aff}(S)$.

Every check has the form "the maximum of $\ell^\top x$ over $P$ is $\beta$". It gets the same kind
of exact certificate as the uniqueness proofs. Shifting the cost by $\beta$ times one group row
(group rows sum to 1) turns the target value into 0. The strict-slack construction of step 29
then runs on the optimal **face**: its support is the union of the rank-one lifts of the
solutions that lie on that face.

**What happened** (17 boards: Nasty without the 7, plus 16 forum boards with one clue removed;
counts from a backtracking counter were used for comparison only):

| | Boards |
| --- | ---: |
| All solutions found and the count proved exactly (2, 3, 4, 5 or 8 solutions) | **13** |
| Count found and checked numerically, but not every certificate exact (#284−45, 8 solutions) | 1 |
| Time limit or solver failure (#257−68, #219−59) | 2 |
| Stopped unfinished after 4.2 h, when we stopped the 6 h run (#339−62) | 1 |
| **Wrong counts** | **0** |

**Step 41 update.** With a 5 h board budget, #339−62 (COUNT(6)) and #257−68 (COUNT(4)) were
proved exactly; #219−59 failed again at the same LP (simplex fallback at its 3600 s limit). The
#284−45 explanation below was confirmed and its COUNT(8) is now proved. That makes **16 of 17**
boards proved, and still 0 wrong counts.

**Step 41d update.** #219−59 is proved too. Its step 41a failure did not reproduce: all 16
96-anchor sample LPs of the old ordering solved in about 20 s each. With the `lowvar_mid` ordering
the hull was reached at **64 anchors**, and COUNT(7) was exported and verified in **343 s** in all.
That makes **17 of 17** boards proved. 15 of them have a simplex $\operatorname{conv}(S)$; #197−0 and
#219−59 do not (see below).

- **Nasty without its top-left 7:** COUNT(5), proved with 96 anchors in 16 minutes. The five
  solutions differ in 32 cells.
- **Mostly simplices, not always.** On 15 of the 17 proved boards the solutions were affinely
  independent: $\dim\operatorname{aff}(S) = \lvert S\rvert - 1$, and $\operatorname{conv}(S)$ is a **simplex**
  with $\lvert S\rvert$ facets. The exception is #197−0: its 8 solutions span only 6 dimensions, and
  $\operatorname{conv}(S)$ is a 6-dimensional polytope with 8 vertices and 8 facets. #219−59 is the
  second: 7 solutions in 4 dimensions, 6 facets. (Step 39 claimed
  every proved board was a simplex; its own table showed otherwise. Corrected in step 42a.) The
  relaxation's polytope was exactly $\operatorname{conv}(S)$ in every case.
- **#284−45 is the interesting failure.** It has 8 solutions, $\dim = 7$ and 3 extra affine
  equations. Only 4 of its 8 facets got an exact certificate; the support and affine checks
  found no strict-slack dual ($\delta = 0$ even with a $10^8$ box). Our untested explanation: the
  projection may be exact while the *lifted* pair variables still have freedom. Pairs $x_{ab}$
  with $a$ and $b$ from different solutions would make the true face support larger than the
  union of rank-one lifts. **Step 41b confirmed this.** An interior point of each failing face
  (HiGHS IPM without crossover) was positive on 4–6 extra columns, all mixed pairs. Exact
  rational witnesses showed 45 of 46 of them at value 1/4 on the face; one witness LP hit its
  iteration limit. With the interior support every one of the 11 missing certificates was found
  and checked exactly, so COUNT(8) is proved. The rank-one union underestimates the face
  support, and the certifier should take the support from an interior point.
- **Cost.** Time is driven mainly by model size: 10–16 minutes at 96 anchors, 30–46 at 128 and
  3–5 hours at 192. The number of solutions comes second, since each facet is its own LP.
  Late boards *looked* slower because the slow 192-anchor boards happened to come last in the
  list. The slowest one (#197−0, 5.1 h) started first, in a fresh worker; workers did not slow
  down with reuse.

**Step 42a: standalone COUNT certificates.** All 16 proofs were exported as format 2 packages
(exact duals for the support, affine and facet inequalities; 90 s – 3.5 h each, about 162 MB in
total, kept out of Git). The standard-library verifier derives $P \subseteq \operatorname{conv}(S)$
itself and needs 1–8 s per board. The step 42a verifier accepted **15 of 16** with the reference
count, including #284−45 with its interior-point duals, and rejected #197−0, because it only
handled simplex hulls. **Step 42b** let the verifier find every facet of $\operatorname{conv}(S)$
itself in exact arithmetic (all $d$-subsets of the solutions in $\operatorname{aff}(S)$); it now
accepts **all 16**, #197−0 as a 6-dimensional polytope with 8 facets (and, after step 41d, also
#219−59). All 151 applicable tampers
were rejected, and the format 1 packages still pass. See [`ADAPTIVE_CERTIFICATE.md`](docs/ADAPTIVE_CERTIFICATE.md) and
[`results/step42`](results/step42).

**Step 42c: no rounding in the checked chain.** An external audit pointed out that LP conditioning
is an integer rounding step, so the packages proved "plain LP + rounding + lift", not "the lift
decides". 13 of the 17 COUNT packages use no conditioning at all. For the other 9 packages (5
unique-solution packages, 4 COUNT boards) the lift was rebuilt on the strong-propagation domains
with every conditioned candidate as an extra anchor (1–28 extra anchors). The unchanged verifier
accepts **all 9** with the reference count and rejects every tamper. Without those anchor rows
the 4 COUNT boards still pass, but all 5 unique-solution packages fail: there the plain lift lets
43–52 units of weight sit on wrong candidates, so the rounding was doing real work. The new
packages are in [`certificates/lifted`](certificates/lifted).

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
order anchors: var_low (smallest C_ii first)  or  lowvar_mid (0.1 ≤ μ ≤ 0.9 first, then C_ii)
  ▼
for k in 64, 96, 128, …, all:
    build SA-2 model with the first k anchors
    scout LP (fixed random integer objective)   → integral point?  that is the solution
    uniqueness LP (wrong mass w.r.t. that point) → 0?
        strict-slack dual → exact rational repair → integer check
        export certificate package → standalone verifier
        done
```

Code: [`lp_lowvar_pipeline.py`](experiments/lp_lowvar_pipeline.py). Typical cost: ~132 LPs, most of them the
tiny point LPs, plus one strict-slack LP for the certificate.

---

## 5. Results

### Uniquely solvable boards

| Collection | Boards | Decided by propagation / conditioning | Needed SA-2 | SA-2 proved exactly |
| --- | ---: | ---: | ---: | ---: |
| Tdoku `forum_hardest_1106`, random 50 (step 16) | 50 | 0 / 5 | 45 | **45** (15 by look-ahead, 30 later; see below) |
| Norvig `top95` + `hardest` (steps 8, 34) | 106 | 32 / 72 | 2 | **2** |
| Tdoku `forum_hardest_1905_11+`, random 30 (step 34) | 30 | 0 / 7 | 23 | **23** |
| Tdoku `magictour_top1465`, random 30 (step 34) | 30 | 13 / 17 | 0 | – |
| "Nasty" Sudoku (step 37) | 1 | – | 1 | **1** |

The 30 "budget boards" of step 16 were later proved exactly in three ways:

- full lift + strict slack (step 29, 22 boards);
- sparse look-ahead or portfolio proofs (8 boards);
- again by the final pipeline (step 34, 30/30 with each ordering).

**Counterexamples found: 0.**

### Boards with several solutions (step 39)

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
| #284−45 | **8 proved** (step 41b, interior support) | 128 | 7 | 8 | 15 / 15 | 1.6 h + 3 h |
| #339−62 | **6 proved** (step 41a) | 192 | 5 | 6 | 11 / 11 (two extra affine equations) | 2.9 h |
| #257−68 | **4 proved** (step 41a) | 192 | 3 | 4 | 5 / 5 | 2.2 h |
| #219−59 | **7 proved** (step 41d, `lowvar_mid`) | 64 | 4 | 7 | 7 / 7 (6 facets, not a simplex) | 6 min |

"#284−45" means forum board 284 with the clue in cell 45 removed. Wrong counts: **0**.

### Pipeline (step 34), 30 budget boards

| Ordering | Exact proofs | Proved at 64 / 96 / 128 anchors | Time per board |
| --- | ---: | --- | --- |
| `var_low` | 30 / 30 | 0 / 28 / 2 | median 74 s (55–175 s) |
| `lowvar_mid` | 30 / 30 | 8 / 20 / 2 | median 74 s (26–197 s) |

All 85 packages from step 34 pass the isolated standard-library verifier; tamper checks reject
the corrupted copies.

### What is exact and what is measured

An external audit (December 2026) asked us to separate these clearly.

- **Exact:** every certificate package. A package is accepted only if the standard-library
  verifier checks all of its duals in exact arithmetic. That holds whatever machine produced it.
- **Numerical only:** statements that a model is *not* exact at some size, such as "fractional
  vertex at 64 anchors" or "#219−59 never reached the hull with `var_low`". They rest on a vertex
  returned by IPM with crossover. We did not store exact witnesses for them; a tool for this exists
  (`exact_witness`) but the multi-solution pipeline does not call it. So the anchor counts at which
  a board is first proved are upper bounds that are certified. The failures at smaller sizes are
  measurements. In step 39, #219−59 did not even end with a fractional vertex: its simplex
  fallback hit the 3600 s limit.
- **Machine-dependent:** LP time limits are wall-clock (15 s per LP in the look-ahead and adaptive
  experiments, 3600 s for fallbacks, 5–6 h per board), and runs used 5 parallel workers. Rates,
  anchor counts and "flat round" counts can therefore shift with hardware and load. 17 recorded LP
  results in steps 8, 11 and 24 ended at a time limit. On an LP failure the look-ahead code stops
  the whole run, while the adaptive code stops that board and records the status.
- **Certified rates and the rationalization heuristic:** early steps built exact duals only by
  rounding the solver's marginals to denominators up to $10^6$. If that failed, the board counted
  as numerically solved but uncertified. The final pipeline (step 34 onwards) and the exporters
  fall back to the strict-slack dual with an exact correction, which does not depend on that
  heuristic.

---

## 6. What did not work, and why

Negative results are half of the story. Every row below is an experiment with a hypothesis
registered before it was run.

| Step | Idea | What happened | Why (as far as we know) |
| --- | --- | --- | --- |
| 2 | Find a fractional point on 4 × 4 | None exist for unique 4 × 4 puzzles | Singles propagation already decides them; 4 × 4 is too small to be interesting |
| 3–4 | Plain LP is enough on 9 × 9 | Stalls with exact fractional points | Unit tables are doubly stochastic, so the LP is locally consistent but globally loose |
| 12 | Grow anchors along a compatibility network | 2.1× more anchors than the simple rule | Ignores whether a candidate is already decided; ~41% of picks were useless |
| 13 | Predict anchor usefulness from static features | Best feature barely beat "fractionality" (ρ 0.554 vs 0.540) | Usefulness depends on the proof's direction, which static features cannot see |
| 17 | Warm-started look-ahead ≥ 2× faster | 1.7× | Late rounds add hundreds of rows per anchor, and the simplex still has to travel far |
| 18 | Skip trial LPs predicted to have zero impact | Correct, but no speed-up | The skipped LPs were already the cheap ones; cost is dominated by 40–150 positive-impact trials |
| 19, 25 | Several anchors per round | Fewer rounds, but gains do not add up, and the model grows by up to +130% columns | In half of multi-anchor rounds the extra anchors added nothing; synergy was rare (1–9%) |
| 20 | Cache scores / rank by early dual-simplex bounds | The next best anchor is in the previous top 20 only half the time; early bounds were ~0 | Scores are unstable (a quarter of winners were zero-impact last round), and the LPs are heavily degenerate |
| 21 | Anchor activation is local | No locality beyond chance | Activation measured by scout-point movement mostly reflects the random scout direction, not the proof |
| 22 | Blind "relaxation width" metrics | Correlation with true usefulness ≈ 0.10 (best 0.28) | Usefulness is direction-specific; a few random directions in 230 dimensions rarely hit it |
| 23 | Read future proof anchors off scout-LP duals | AUC 0.41, slightly *anti*-predictive | Scout duals certify optimality of a random objective, which is unrelated to the proof |
| 24a | Drop block-product rows (or keep only cell products) | Without blocks: same strength but **slower** (325 s vs 0.6 s). Cell-only: no stronger than the plain LP | Redundant rows help the solver; cell products only work together with row and column products |
| 27 | Use the full lift's numerical dual as the certificate | 0/22 rationalized; dense duals (228/232 anchors) | Degenerate optimum: the solver's dual is one arbitrary point of a big dual face. Fixed by strict complementarity (step 29) |
| 27 | Rank or ℓ1 probes to shrink full-lift duals | Did not find small exact duals | Same degeneracy; superseded by group-sparse reweighting |
| 28 | Vector-embedding (kNN) prefilter for anchors | Recall@20 0.61 vs random 0.47, below the pre-registered bar | Similar boards do not share useful anchors strongly enough |
| 29 | Off-the-shelf exact LP (PySCIPOpt) | The wheel had no exact mode | Built our own certificate method instead |
| 31a | High variance first ("most uncertain = most informative") | 0/5 sufficient at 128 anchors | It excludes all low-variance candidates, and those carry the proof (steps 32–33) |
| 32 | Schur-complement "diversity" ordering | Not built | Diversity (low correlation) did not predict sufficiency at all |
| 33 | Low variance helps already at 32–64 anchors | No: all orderings are equal there; the advantage appears as a jump at 96 | Sufficiency is a threshold phenomenon |
| 35 | Cheap propagation "reach" predicts dual weight | 0/22 boards better than variance | Reach correlates with variance but not with the dual |
| 36 | Inside low-variance anchors, rows with *uncertain* partners matter most | Opposite: removing rows with stable partners gives 0/30 sufficient, removing uncertain ones gives 14/30 | The proof needs ties *among* the stable candidates (step 38 confirmed partner stability, not pair closure, is the cause) |
| 39 | Count the solutions of #284−45 exactly | 4 of 15 checks exact; support and affine checks found no strict-slack dual | The lifted mixed pair variables are positive (1/4) on the optimal face, so the assumed support was too small; with the interior-point support all 15 checks are exact (step 41b) |
| 39 | IPM on random Gaussian objectives | HiGHS "Solve error" on 3 of 5 boards in the first run | Fixed by integer objectives and a dual-simplex fallback (amendment 1) |

### Process mistakes we made and fixed

- **Time limits classified as "no strict dual".** A time-out was briefly read as an impossible
  case. A box-limited $\delta = 0$ is now "inconclusive", never a counterexample (Codex review
  fix).
- **Resume logic** treated interrupted jobs as finished. Fixed with
  [`lp_resume.py`](sudoku_lp/lp_resume.py).
- **Zero threshold 1e-9 was too strict.** IPM with crossover leaves 1e-9..1e-8 noise on true
  zeros; it is now 1e-6.
- **Stacking two heavy jobs** slowed both. We now run them one at a time.
- **No time limit on the certification phase** (step 39): one board ran 5 hours where the
  search phase was capped at 90 minutes. Fixed in step 41a (one 5 h budget for everything),
  together with a rare duplicate-vertex bug.
- **An overclaim corrected by the collaborator:** "about 80 anchors are needed" → "83 anchors
  suffice; the minimum may be smaller".

---

## 7. Why it works: what the certificates say

Steps 35–38 opened up the proofs.

- **Role split (step 35, all 22 full-lift proofs).** A product row
  $\sum_i x_{ai} = x_a$ can enter a proof in two ways:
  - **as a cap**, $\sum_i x_{ai} \le x_a$: an almost-excluded $a$ forces its pairs to be small;
  - **as an expansion**: $x_a$ is written as a sum of its pairs and refuted through them.

  The total dual mass is split almost exactly 50/50 between the two roles on every board. **Who**
  plays which role is not random: low-variance anchors are predominantly **caps**, and
  high-variance candidates are **expanded** (Spearman −0.61 … −0.83, 22/22 boards; consistent on
  the group-sparse and pipeline proofs).
- **Causal test (steps 36, 38).** Remove a third of the anchor rows and re-solve:

  | Rows removed | Sufficient |
  | --- | ---: |
  | none | 30 / 30 |
  | random third | 2–3 / 30 |
  | rows whose partners are **stable** | **0 / 30** |
  | rows with an **uncertain** partner | **14 / 30** |

  A matched design separated "partner is stable" from "partner is itself an anchor": stability is
  what matters (15/30 vs 0/30 at equal closure; 2 vs 0 at equal stability).

**Current picture.** The proof first nails down the block of nearly excluded candidates *among
themselves* through their product rows. That rigid block then caps the pair variables of the
uncertain candidates, which are refuted by expansion. Remove the internal ties of the stable
block and the whole argument collapses. Cheap variance sampling finds that block without knowing
the solution.

---

## 8. Open questions and current work

- **Step 40: is it really the variance?** On 30 fresh hard boards with equal budgets, every
  value-based ordering proved all 30 at 96 anchors, so the pre-registered metric hit a ceiling.
  At 64 anchors they separate: the mean and the zero frequency prove 3/30 (chance level), the
  variance 13/30, and the **maximum over the 128 points** and `lowvar_mid` 20/30, twice as
  fast. The single-point fractionality used by classic partial RLT was worse than chance at
  96 anchors (16/30 vs 20–23).
- **Step 40b, the confirmatory test** (48 new boards, 64 anchors as the primary metric):
  `lowvar_mid` (stable *fractional* candidates first, then low variance) beat `var_low`
  24 vs 12 (paired 15/3, p = 0.004) and becomes the default ordering. The maximum ranking was
  better too (17–19) but missed the pre-registered significance bar, so step 40 had flattered it.
- **Step 40c, does the variance waste anchors on tied pairs?** The base equations already fix
  some relations between candidates: $x_a + x_b = 1$ (mostly two candidates left in a unit) or
  $x_a = x_b$. Such partners have exactly equal variance, so `var_low` takes them side by side.
  It did spend more of its 64 anchors on them than the maximum ranking (32 vs 8 boards, p < 0.001),
  but boards it proved had *more* such anchors, not fewer (2.4 vs 1.0). The pairs are real but
  do not explain the difference; dropping them is not the fix.
- **Step 40c (c), how many of the 64 anchors does a proof need?** Greedy removal (last anchor
  first, one pass) on the 44 boards `lowvar_mid` proves at 64 kept a median of 44.5 anchors
  (13–25 on 11 boards, 45–58 on 22), every final set exactly proved. Tied-pair anchors were
  removed far more often (65 % vs 37 %, 34/7 boards, p = 2.5e-5), so they are mostly redundant,
  but removing them alone frees only ~3 anchors.
- **Step 40d, do simple board features predict how many anchors are needed?** On 60 new boards,
  no: the number of two-candidate unit relations predicted nothing (ρ = −0.02). Only the
  near-tautological "boards that more orderings prove need fewer anchors" held (ρ = −0.41).
  `lowvar_mid` again beat `var_low` (24 vs 15 of 47, p = 0.006). 2 of 24 ablated sets got no
  exact certificate (strict-slack dual status unknown) and are not counted as proved.
- **Step 41: multi-solution boards.** See the step 41 update above: three more counts proved,
  and the support explanation for #284−45 confirmed.
- **Steps 42a–42b: COUNT certificates for the standalone verifier.** All 16 exported and verified
  with the standard library; the verifier enumerates the facets of $\operatorname{conv}(S)$ itself,
  so the non-simplex #197−0 is covered too.
- **Step 41d: #219−59.** The old solver failure did not reproduce; with `lowvar_mid` the board is
  COUNT(7) at 64 anchors in under 6 minutes, so all 17 multi-solution boards are proved and
  verified. The exporter already falls back to interior-point support when the lifted support is
  not enough.
- **Step 41e: `lowvar_mid` vs `var_low` on all 17 multi-solution boards.** `lowvar_mid` reached
  the hull with fewer anchors on 10 boards, `var_low` on 2, 5 ties (sign test p = 0.019); 192 → 96
  anchors on four boards. On #284−45 and nasty−7 no exact dual was found for one facet check at
  96 anchors, so those two count against it (their `var_low` packages remain the proofs).
- **Step 42c: rounding-free packages.** See above: all 9 packages that used LP conditioning were
  rebuilt with the conditioned candidates as anchors and verified.
- **Next:** the exact-dual failures of step 41e, then the planned steps on group anchors and
  projected SA-2 cuts.
- Can every finite solution set be certified this way? #197−0 shows the relaxation can be exact on
  a non-simplex hull; how often the solutions are affinely independent is still open.
- Does SA-2 decide **every** unique 9 × 9 Sudoku? We have no counterexample, and also no proof.
- What is the true minimal anchor set (83 suffice on #196)? Can the stable block be identified
  directly and the model shrunk below 64 anchors?
- 16 × 16 and larger boards.
- A command-line prototype ("Sudoku Relaxation Lab"): solve a board, emit a certificate, verify it.
  Later a static replay viewer.

---

## 9. Running it yourself

Requirements: Python 3.12, NumPy, SciPy and HiGHS via `highspy`. The exact versions of the
research log are pinned in [`requirements.txt`](requirements.txt).

```powershell
python -m pip install -r requirements.txt
python -m pip install -e .
```

The editable install makes the `sudoku_lp` package importable everywhere, so no `PYTHONPATH` is
needed. Experiments import each other by name; Python finds them because a script's own folder is
always on the path, so run them as `python experiments/<name>.py` from the repository root or as
`python <name>.py` inside `experiments/`.

Without installing (as in the research log, with `highspy` in `.deps`), set `PYTHONPATH` instead.
The separator is `;` on Windows and `:` on Linux and macOS:

```powershell
$env:PYTHONPATH = ".deps;."
```

```bash
export PYTHONPATH=".deps:."
```

The research log writes these commands in the Windows form, for example
`PYTHONPATH="../.deps;.."` inside `experiments/`; on Linux and macOS replace `;` with `:`.

Prove the "Nasty" Sudoku and verify the certificate:

```powershell
python experiments/lp_user_puzzle.py nasty
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/user_nasty_pipeline_lowvar_mid_64_certificate.json
```

Run the pipeline on the 30 budget boards (5 workers, about 15 minutes):

```powershell
python experiments/lp_lowvar_pipeline.py budget
```

The verifier needs nothing but the standard library. `-I -S` isolates it from site packages and
from the project directory on purpose.

Certificate packages are written to `certificates/forum_sample/`, which is git-ignored because
it is large (about 2 GB). Every package can be regenerated from the commands in the research log.

---

## 10. Repository map

```text
sudoku_lp/      shared code: candidate model, preprocessing, degree-two lift, exact duals,
                certificate export, artifact paths (paths.py)
verifier/       standard-library certificate verifier and tamper test (run with python -I -S)
experiments/    one script per research-log step, plus analyses and audits
data/           input boards
results/stepNN/ outputs of research-log step NN (results/audit/ for the audits)
certificates/   tracked proof packages; forum_sample/ holds the generated ones (git-ignored)
docs/           certificate format, pre-registration hashes, literature register
```

Module names are the ones the research log uses, so a step's script is easy to find. Shared
modules that began as early experiments (steps 2–13) kept their names when they moved into
`sudoku_lp/`.

| Area | Files |
| --- | --- |
| Lab notebook | [`RESEARCH_LOG.en.md`](RESEARCH_LOG.en.md) (English), [`RESEARCH_LOG.md`](RESEARCH_LOG.md) (Estonian, canonical), [`check_log_translation.py`](docs/check_log_translation.py) (keeps them in step), [`AGENTS.md`](AGENTS.md) (logging rules), [`preregistration_hashes.txt`](docs/preregistration_hashes.txt), [`commit_hash_map.tsv`](docs/commit_hash_map.tsv) (commit hashes cited before 2026-12-01 → current ones) |
| Model building | [`lp_experiment_adaptive_9x9.py`](sudoku_lp/lp_experiment_adaptive_9x9.py) (`Rows`, product rows), [`lp_anchor_lookahead_experiment.py`](sudoku_lp/lp_anchor_lookahead_experiment.py) (`keys_for`) |
| Preprocessing | [`lp_experiment_rules_9x9.py`](sudoku_lp/lp_experiment_rules_9x9.py), [`lp_experiment_quadratic_9x9.py`](sudoku_lp/lp_experiment_quadratic_9x9.py) (LP conditioning) |
| Exact certificates | [`lp_strict_dual.py`](sudoku_lp/lp_strict_dual.py), [`export_adaptive_certificate.py`](sudoku_lp/export_adaptive_certificate.py), [`verify_adaptive_certificate.py`](verifier/verify_adaptive_certificate.py), [`check_verifier_tamper.py`](verifier/check_verifier_tamper.py), [`ADAPTIVE_CERTIFICATE.md`](docs/ADAPTIVE_CERTIFICATE.md) |
| Final pipeline | [`lp_lowvar_pipeline.py`](experiments/lp_lowvar_pipeline.py), [`lp_user_puzzle.py`](experiments/lp_user_puzzle.py) |
| Look-ahead era | `lp_blind_lookahead_experiment.py`, `lp_lookahead_warm.py`, `lp_batch_benchmark.py`, `lp_ids_*`, `lp_portfolio_*` |
| Full lift | `lp_full_sa2_check.py`, `lp_full_sa2_exact.py`, `lp_group_sparse_dual.py` |
| Variance and mechanism | `lp_covariance_*.py`, `lp_doubling.py`, `lp_ordering_diagnostic.py`, `lp_lowvar_study.py`, `lp_mechanism.py`, `lp_row_ablation.py`, `lp_row_closure.py`, `lp_ordering_compare.py` (step 40), `lp_ordering_confirm.py` (40b), `lp_anchor_relations.py` (40c), `lp_anchor_ablation.py` (40c (c)), `lp_predictor_confirm.py` (40d) |
| Multiple solutions (steps 39, 41) | [`lp_multi_solution.py`](experiments/lp_multi_solution.py), [`lp_multi_solution_timed.py`](experiments/lp_multi_solution_timed.py) (41a), [`lp_lifted_support.py`](experiments/lp_lifted_support.py) (41b), [`export_count_certificates.py`](experiments/export_count_certificates.py) (42a, format 2) |
| Inputs | [`data/`](data) (Norvig, Tdoku forum and scaled 16 × 16 boards, 9 × 9 control sample) |
| Results | [`results/stepNN/`](results): per research-log step: `*.json` summaries, `*.jsonl` incremental per-job records, `*_progress.log`; [`results/audit/`](results/audit) |
| Proof packages | [`certificates/`](certificates) (tracked examples); `certificates/forum_sample/` (generated, git-ignored) |
| Paths | [`paths.py`](sudoku_lp/paths.py): scripts name artifacts by file name and `artifact()` finds them; new steps write to `step_dir(N)` |

---

## 11. How we worked

- **Pre-registration.** Before every experiment the hypotheses and pass/fail criteria were
  committed to git, or their SHA-256 was recorded with a timestamp for overnight runs. Results
  that contradicted them were logged as such, and many were.
- **Exact over numerical.** A board counts as "proved" only with a certificate that the
  standalone verifier accepts. Numerical results are reported as numerical.
- **Negative results are results.** See [§6](#6-what-did-not-work-and-why).
- **Human + AI collaboration.** The research direction, many key ideas and several important
  corrections came from the human collaborator. Examples: integrality-seeking scout directions,
  covariance, "mean or variance?", the affine-hull-before-facets correction, and treating
  multi-solution boards as first-class. Implementation, runs and the log were done with Claude
  (Anthropic). An independent code review by Codex found four real bugs, all fixed and logged.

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
