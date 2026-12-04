# Sudoku research log (English translation)

> **This is a translation.** The canonical log is the Estonian [`RESEARCH_LOG.md`](RESEARCH_LOG.md), written during the work. Both files have the same entries, headings, tables, numbers and commit hashes. If they ever disagree, the Estonian file is authoritative. New entries are added to both files in the same commit. Numbers use the English convention (1,419 and 32.5 where the Estonian file writes 1 419 and 32,5).

**Working title** Adaptive Sparse Sherali–Adams Relaxation for Sudoku

We study whether an alternative mathematical form of Sudoku helps to eliminate candidates in a partially filled puzzle, to find the solution or to reduce search. Entries run from oldest to newest. Each experiment keeps its original hypothesis, method, results, interpretation, decisions, open questions and the data needed to repeat it. A later rerun or a corrected conclusion gets its own dated entry with a reference to the earlier experiment.

## 2026-11-28 · 01 · Research question and choice of methods

The starting idea came from the kernel method of SVMs. Can a higher-dimensional representation bring out a property that helps to find an unknown Sudoku solution? As a common starting point we chose the binary tensor \(x_{ijk}\), whose component marks that symbol \(k\) occurs in cell \((i,j)\). The cell, row, column and box rules are linear sum constraints in this representation.

Two hypotheses separated in the discussion. The correctness of a full board can be scored by the error \(\|Ax-b\|^2\), which is linear in the features \(x_i\) and \(x_i x_j\). The existence of such a separator leaves open how to find a binary board with zero error. The LP relaxation gives a second, directly checkable question. If the givens determine a unique discrete solution, do the linear sum constraints force every variable to the value of that solution?

### Relation to earlier work

- The binary integer model has been published before. Exact cover and Algorithm X are a suitable baseline for an exact solver. [Bartlett et al.](https://langvillea.people.charleston.edu/sudoku5.pdf) · [Knuth](https://arxiv.org/abs/cs/0011047)
- SAT encodings with the same solution set can give different conclusions under unit propagation. [Lynce and Ouaknine](https://sat.inesc-id.pt/~ines/publications/aimath06.pdf)
- For Sudoku, both Douglas–Rachford projections on the binary tensor and the spectrum of the linear system and fractional completion have been studied. [Aragón Artacho et al.](https://www.math.bas.bg/serdica/2013/2013-313-330.pdf) · [Dukes and Nimegeers](https://numdam.org/articles/10.5802/alco.375/)
- The known symmetry orbits of 4 × 4 full boards, of sizes 96 and 192, reduce the repeated work of an exhaustive experiment. NP-completeness of generalised Sudoku concerns growing board sizes. [Arnold et al.](https://educ.jmu.edu/~arnoldea/JCMCC.pdf) · [Yato and Seta](https://ipsj.ixsq.nii.ac.jp/records/31947)

**Decision.** Start with a 4 × 4 LP experiment and compare the relaxation with two simple propagation rules. Experiments on geometry, spectral features and projections were left for later.

## 2026-11-28 · 02 · Exhaustive 4 × 4 LP experiment

### Hypothesis

The LP relaxation of at least one 4 × 4 puzzle with a unique discrete solution contains an extra point. Such a point would show that the linear constraints keep some fractional vertex even when the givens force one particular discrete solution. We chose the 4 × 4 board because all discrete full solutions can be enumerated there.

### Method

1. We generated the 288 valid full boards from permutations of the four rows, checking the columns and 2 × 2 boxes. We took one representative from each of the two symmetry orbits. For each representative we went through all 65,536 masks of given cells. A mask determines a unique solution if no other full board agrees with the representative in every cell of the mask. We weighted the results of the representatives by 96 and 192 boards. Each partial board with a unique solution belongs to its unique full solution, so the weighted count has no duplicates.
2. We applied the single-candidate rules until no new conclusions appeared. If a cell has one candidate left, or a symbol has one place left in a row, column or box, the corresponding LP variable must be 1 because of the sum constraint. Non-negativity then forces the other variables of the same sum to zero. As long as these steps fill the board, they also prove that the LP feasible set is a single point.
3. Had propagation stopped before a full solution, we would have maximised the sum of the variables that contradict the known solution. An optimum of 0 forces all weight onto the known solution. A positive optimum gives an extra point. The known full solution serves here as an experimental diagnostic. The candidate eliminations used for solving can also be checked by finding the maximum of each variable separately.

As a control we counted the unique puzzles with a second algorithm that, for every mask, sorts the codes of the given cells of all 288 boards and counts the entries that occur once. This count is not reduced to symmetry orbits. We also ran 26 direct LP checks with the original constraints, one from each orbit for every number of givens from 4 to 16. The tolerance for comparing the optimum with zero was \(10^{-8}\).

We also chose 100 distinct unsolvable boards, 25 for each number of givens from 5 to 8, with up to 10,000 attempts per group. We excluded immediate contradictions among the givens and checked unsolvability against all 288 full boards. For the multi-solution control we took puzzles with 0–3 givens from the full boards, starting with three cells. For each number of cells we tried up to 64 times with random integer objective coefficients from −100 to 100. We checked the equations of the point found exactly, recovering its coordinates as fractions with denominator up to 1000.

### Results

| Measure | Result |
| --- | ---: |
| Valid full boards | 288 |
| Unique-solution masks of the orbit representatives | 41,401 and 50,027 |
| Distinct unique-solution puzzles, full boards included | 13,579,680 |
| Of them with four givens | 25,728 |
| Fully solved by the single-candidate rules | 13,579,680 |
| Unique-solution puzzles whose LP admits extra points | 0 |
| Extra LP eliminations after propagation | 0 |

- **Independent check of the count.** The counts agreed for every number of givens. With 0–3 givens there were no unique-solution puzzles.
- **Direct LP check.** In all 26 runs the maximum total weight of wrong candidates stayed at zero within the numerical tolerance. No unique-solution board needed a separate LP solve after propagation.
- **Unsolvable control puzzles.** Both methods detected the contradiction on all 100 boards.
- **Fractional control point.** The board `.... / .... / .1.. / 2..1` has 12 discrete solutions. We found a fractional point that satisfies the LP equations and the givens. All 16 cell vectors of the point and the counts by number of givens are in the report. [Results and control point](results/step02/lp_results.json)

### Interpretation

**The hypothesis was rejected.** For every unique-solution 4 × 4 puzzle the single-candidate steps determined all LP variables. The conclusion follows from the exhaustive count and the logic of the propagation steps. The direct LP runs were a cross-check of the implementation.

For a multi-solution control puzzle the LP feasible set can be larger than the convex hull of the true solutions. Every full solution there uses at least one candidate whose weight in the LP point found is zero. A non-negative weighted average of full solutions cannot give such a point. The result on unsolvable boards concerns 100 control examples. Performance and larger boards were not measured in this experiment.

### Decisions

On unique-solution 4 × 4 boards there is no difference in candidate elimination between this LP model and the two propagation rules. This size is therefore kept for checking the model and the implementation. We study the added value of the LP where the same two rules leave candidates. Spectral features and projection methods remain separate research directions.

### Open questions

On unique-solution 9 × 9 puzzles where the single-candidate rules stop, can the LP still eliminate candidates? The planned experiment first confirms uniqueness with an exact solver. It then measures the number of candidates left after propagation, the extra LP eliminations, and whether the relaxation contains other points besides the unique discrete solution.

### Reproducibility

- **Experiment Git commit** `e6e83b0ce914ee2ad7069907d6a6bfdd2cf730ab`. The commit contains the experiment code, the stored report, the dependency versions and the independent count check.
- **Environment** Python 3.12 on Windows, NumPy 2.5.5, SciPy 1.18.1 and the SciPy LP solver `method="highs"`. [Dependencies](requirements.txt)
- **Random seeds** `0` for the sample of unsolvable boards and `1` for the search for the fractional control point. The exhaustive count and the 26 direct LP checks are deterministic.
- **Artifacts** [Experiment source](sudoku_lp/lp_experiment.py) · [Count check](experiments/verify_unique_counts.py) · [Stored report](results/step02/lp_results.json)

We repeated the experiment while checking the initial Git state. The regenerated JSON matched the stored report and the count check confirmed every number by number of givens.

Commands in the working folder of the Git commit, with PowerShell 7 and Python 3.12. `Set-Content` rewrites the report and the count check compares an independent count against it.

```powershell
python -m pip install -r requirements.txt
python lp_experiment.py | Set-Content -Encoding utf8NoBOM lp_results.json
python verify_unique_counts.py
```

## 2026-11-28 · 03 · Extra LP eliminations on 9 × 9 Sudoku

### Hypothesis

On at least some unique-solution 9 × 9 boards where a cell's single candidate and a symbol's single possible place lead no further, the linear sum constraints force some remaining candidate to zero. We checked separately whether the LP relaxation can also be a single point on 9 × 9, and whether it can contain fractional points besides the unique discrete solution.

### Method

1. We generated full boards by backtracking on bitmasks with a random symbol order. At each step the search chose the cell with the fewest candidates. From each full board we removed givens in random order. We kept a removal only if the exact search still found one solution. The search stopped when a second solution was found. Repeated puzzles were left out of the sample.
2. We collected 30 puzzles where the same two propagation rules as in the 4 × 4 experiment stopped, and 10 control puzzles where these rules solved the whole board. The quotas filled after generating 55 full boards. The upper limit was 200. The stopped group had 22–27 givens per puzzle and the control group 23–26.
3. For the candidates left after propagation we built a sparse LP with 324 sum equations. The variables are non-negative and every cell sums to 1. We maximised the total weight of the candidates that contradict the known solution, to check whether a second feasible point exists. Then we maximised the weight of each wrong candidate not yet checked, one at a time. The positive coordinates of one feasible point prove that several candidates survive at once.
4. A zero maximum was confirmed by an exact rational dual certificate. The survival of a candidate was confirmed by an exact rational feasible point. Fractions recovered from the HiGHS output had denominators up to 100,000, and the tolerance for comparing a coordinate maximum with zero was \(10^{-8}\). The uniqueness of every stored puzzle was checked separately with an exact cover algorithm. We checked the equations of the stored fractional points and repeated the extra-elimination and LP-uniqueness tests on the original 729-variable model without preliminary propagation.

### Results

| Measure | Propagation stopped | Propagation solved |
| --- | ---: | ---: |
| Puzzles | 30 | 10 |
| Puzzles where the LP eliminated extra candidates | 29 | 0 |
| Wrong candidates after propagation | 2,862 | 0 |
| Extra LP eliminations | 1,419 | 0 |
| Wrong candidates still possible in the LP | 1,443 | 0 |
| Extra eliminations per puzzle, minimum / median / maximum | 0 / 32.5 / 148 | 0 / 0 / 0 |
| Puzzles where the LP fixed at least one extra cell | 20 | 0 |
| Extra cells fixed by the LP in total | 451 | 0 |
| Puzzles with a single-point LP | 9 | 10 |
| Puzzles with a fractional point | 21 | 0 |
| LP solves of the experiment | 668 | 10 |

On puzzle 44 propagation left 54 cells open. The LP eliminated all 148 remaining wrong candidates and fixed the whole board. On puzzle 42 propagation left 20 cells open. The LP eliminated no extra candidate, and the stored fractional point had total weight 21/2 on wrong candidates. Puzzle numbers give the generation order. [Report with all boards, solutions, eliminations and fractional points](results/step03/lp_results_9x9.json)

### Interpretation

**The hypothesis was confirmed.** In this sample the LP derived extra constraints that the single-candidate rules did not reach. On nine stopped boards the original LP equations together with the givens determined the whole solution. At the same time 21 stopped boards had an exact fractional point, and on one board the LP gave no extra eliminations at all. So on 9 × 9 the existence of a unique discrete solution does not guarantee a single-point LP.

The sample has fixed quotas and comes from one generation method. The ratios describe these puzzles. Speed and memory were not measured. The experiment uses the known solution in the diagnostics of the wrong weight and of candidate eliminations. The number of LP runs therefore describes the cost of this experiment. A standalone solver would have to test candidates or check the full solution without knowing the solution in advance.

### Decisions

We keep these 40 boards as a reusable control sample, and the boards of generation order 42 and 44 as contrasting examples. In further comparisons of candidate elimination we use a stronger discrete baseline, because the present comparison measured the effect of the LP only against two single-candidate rules.

### Open questions

- How many extra LP eliminations remain after stronger discrete propagation, for example after applying pair or inter-unit candidate eliminations on the same boards?
- On which boards does the cost of LP preprocessing pay off, comparing the number of nodes and the total time of the same exact search with and without the LP?

### Reproducibility

- **Experiment Git commit** `24bf87b8b2ae8457f34136e53c9478d6c9ea8af5`.
- **Environment** Python 3.12 on Windows, NumPy 2.5.5, SciPy 1.18.1 and HiGHS. [Dependencies](requirements.txt)
- **Random seed** `291128` for the full boards and the removal order.
- **Artifacts** [Experiment code](sudoku_lp/lp_experiment_9x9.py) · [Stored report](results/step03/lp_results_9x9.json) · [Independent uniqueness and original-LP check](experiments/verify_lp_9x9.py)

The rerun gave the same report. The shared propagation function also gave a 4 × 4 JSON report identical to the earlier one, and the independent 4 × 4 count check passed.

```powershell
python -m pip install -r requirements.txt
python lp_experiment_9x9.py | Set-Content -Encoding utf8NoBOM lp_results_9x9.json
python verify_lp_9x9.py
```

## 2026-11-28 · 04 · Extra LP eliminations after stronger propagation

### Hypothesis

After eliminating locked candidates and checking complete matchings within rows, columns and boxes, the LP can still eliminate candidates on at least some of the boards used in step 03. We also measured how often the remaining eliminations give at least one fixed cell or the whole solution.

### Method

1. We used all 40 boards of step 03 with the same givens and checked full solutions. The main comparison concerns the 30 boards where the single-candidate rules stopped. The other ten boards were the control group.
2. At the first level we applied locked candidates in both directions between a row or column and a box. If all possible places of a symbol in one unit lie in the intersection, we eliminated that symbol from the other cells of the second unit. We repeated the locked-candidate and single-candidate rules until no new eliminations appeared.
3. At the second level we added a complete-matching check for every row, column and box. A cell and a symbol remain a pair if they occur together in at least one complete matching. This covers pairs of candidates within a unit and larger subsets too. The matching support was computed by dynamic programming over the bitmask of used symbols. We applied all three rules until no new eliminations appeared.
4. After each level we repeated the sparse LP experiment of step 03 with the same tolerance \(10^{-8}\) and exact rational certificates. For every board we checked that the sets of candidates eliminated by the rules and after them by the LP were disjoint and that their union equalled exactly the eliminations of the original LP. We checked both directions of locked candidates separately on synthetic examples. We compared the matching support with SciPy's alternative maximum-matching algorithm in all 810 units after applying locked candidates on the 30 boards of the main sample.

### Results

| Measure on 30 boards | Single candidates | Plus locked candidates | Plus complete matchings |
| --- | ---: | ---: | ---: |
| Extra eliminations by rules compared with single candidates | 0 | 567 | 1,238 |
| Boards fully solved by rules | 0 | 2 | 8 |
| Extra LP eliminations after the rules | 1,419 | 852 | 181 |
| Boards where the LP made at least one extra elimination | 29 | 23 | 10 |
| Extra LP eliminations per board, minimum / median / maximum | 0 / 32.5 / 148 | 0 / 10.5 / 110 | 0 / 0 / 94 |
| Extra cells fixed by the LP in total | 451 | 334 | 55 |
| Boards where the LP fixed at least one extra cell | 20 | 14 | 3 |
| Boards the LP finished after the rules | 9 | 7 | 1 |

After the strongest propagation, 181 or 12.8% of the earlier 1,419 extra LP eliminations remained. On puzzle 12 the LP eliminated 94 more candidates and fixed the last 49 cells. On puzzles 24 and 46 the LP fixed 5 and 1 extra cells. Puzzle 44, which the LP finished in the previous experiment, was this time solved completely by the discrete rules. On puzzle 42 neither new rule level nor the LP gave extra eliminations. On the ten control puzzles the single-candidate rules already fixed every cell. [Report with candidate lists by board and rule level](results/step04/lp_results_rules_9x9.json)

### Interpretation

**The hypothesis was confirmed.** The 181 eliminations left to the LP show that the joint effect of all linear constraints went further than the discrete rules used in this experiment. At the same time the stronger rules covered 87.2% of the earlier extra LP eliminations. On twenty boards of the main sample the LP eliminated no more candidates, and on 27 boards the LP fixed no extra cell after the strongest propagation.

The overlap is expected from the model. A locked-candidate elimination follows from the sum constraints of the same symbol in two units. The fractional cell–symbol table of every unit is a doubly stochastic matrix and can be written as a convex combination of permutation matrices. So every candidate with positive weight in the LP is supported by at least one complete matching in that unit. An extra LP elimination therefore shows a stronger conclusion than repeating these rules. Other multi-unit discrete techniques were absent from the comparison. The ratios describe a fixed sample, and the experiment did not measure solving speed.

### Decisions

In the next performance experiment we use the strongest discrete propagation checked here as the baseline. Puzzle 12 serves as a control with a large extra effect of the LP, and puzzle 42 as a control where the LP gave no extra eliminations. We also measure the whole sample, so that single examples do not decide the comparison.

### Open questions

- Does strong propagation together with the LP reduce the number of branches and the total time of the same exact search? The move choice and the rest of the search algorithm should be the same in both variants.
- Which patterns connect the boards where the LP still eliminates candidates after complete matchings? Can additional discrete rules recover some of those 181 eliminations?

### Reproducibility

- **Experiment Git commit** `eb0b806250b2eaa9acb7202ed4e36304f812e905`. The source sample is in commit `24bf87b8b2ae8457f34136e53c9478d6c9ea8af5`.
- **Environment** Python 3.12 on Windows, NumPy 2.5.5, SciPy 1.18.1 and HiGHS. [Dependencies](requirements.txt)
- **Random seed** `291128` comes from the sample of step 03. No new boards were generated here, and the rules and checks ran deterministically.
- **Artifacts** [Experiment code](sudoku_lp/lp_experiment_rules_9x9.py) · [Source report read in](results/step03/lp_results_9x9.json) · [Experiment report](results/step04/lp_results_rules_9x9.json) · [Rule check](experiments/verify_lp_rules_9x9.py)

The rerun gave the same report. After the change to the shared propagation function, both the earlier 4 × 4 and the earlier 9 × 9 reports matched the stored reports.

```powershell
python -m pip install -r requirements.txt
python lp_experiment_rules_9x9.py | Set-Content -Encoding utf8NoBOM lp_results_rules_9x9.json
python verify_lp_rules_9x9.py
```

## 2026-11-28 · 05 · Control sample for the next representation experiments

### Hypothesis

As the next experiment we check whether adding products of candidates forces some candidate to zero on at least some board the LP has not solved so far. The goal of this step was to fix the boards and the starting state on which to test the new hypothesis.

### Method

From the main sample of step 04 we chose all 20 boards where the number of extra LP eliminations after the strongest propagation was zero. We separated the eight boards already solved from the other twelve. As a separate positive LP control we added puzzle 12. Each record contains the generation order, the 81 givens or blanks, and the 81 candidate sets after single candidates, locked candidates and complete matchings. Candidate sets are stored row by row as digit strings. For all 21 boards we rechecked the candidate lists and the LP results against the report of step 04. The givens and candidate sets are enough input for a new method. The reference full solutions are in the source report of step 03.

### Results

| Group | Boards | Generation orders |
| --- | ---: | --- |
| Strong propagation solved the board | 8 | 1, 2, 3, 21, 27, 44, 49, 54 |
| Strong propagation stopped and the LP eliminated nothing | 12 | 10, 13, 18, 23, 28, 30, 31, 32, 40, 42, 47, 51 |
| Positive LP control | 1 | 12 |

The twelve unsolved control puzzles had 20–49 open cells. The positive control puzzle 12 had 49 open cells, and the LP eliminated all 94 wrong candidates and fixed all 49 cells. A repeated export gave an identical file. [Fixed control sample and starting candidate states](data/representation_controls_9x9.json)

### Interpretation

Zero extra eliminations on an already solved board means that one candidate per cell was left. Zero extra eliminations on twelve unsolved boards gives the next mathematical experiment a clear reference point. Puzzle 12 checks that the new representation keeps the conclusions already proved by the ordinary LP. These results do not measure a speed advantage and give no basis for a claim of scientific novelty. The model with quadratic terms, the spectral method and Gröbner bases were not yet tried in this step.

### Decisions

The main focus of the research is the mathematical representation. The exact discrete solver remains a check of the solution and of uniqueness. We first try the LP extended with quadratic terms, because its result can be compared with the zero bounds of the same candidates. We start with puzzles 12, 42 and 28. Puzzle 12 is the positive LP control, puzzle 42 has 20 open cells and puzzle 28 has 49. Then we apply the same experiment to all 12 unsolved control puzzles.

### Open questions

- **Quadratic terms.** We keep the original model \(Ax=b\) and add symmetric non-negative variables \(y_{ab}\) that stand for binary products. We use the relations \(\sum_b A_{rb}y_{ab}=b_r x_a\), \(y_{aa}=x_a\) and \(y_{ab}=0\) for incompatible candidates. First we check whether suitable \(y_{ab}\) exist for the fractional points stored in the previous experiment. Separately we measure new zero bounds, fixed open cells and the model size. Excluding a fractional point can give a tighter relaxation even if no upper bound of a candidate drops to zero. Such multiplication and linearisation is a known technique of 0–1 optimisation. [Sherali and Adams, 1990](https://epubs.siam.org/doi/10.1137/0403036)
- **Spectral analysis.** Do the singular values or the null-space structure of the constraint matrix of active candidates help to predict which candidates a stronger model forces to zero?
- **Gröbner bases.** Which candidates can be expressed by eliminating the equations \(Ax-b=0\) and \(x_a^2-x_a=0\) on boards that remain open after the LP? We first compare the conclusions that can be derived and then the cost of the transformation.

### Reproducibility

- **Git commit of the control sample** `52a8facb24381b46ea8cb964cdfdd56fb66e421d`. The source reports come from commits `24bf87b8b2ae8457f34136e53c9478d6c9ea8af5` and `eb0b806250b2eaa9acb7202ed4e36304f812e905`.
- **Environment and random seed** Python 3.12, NumPy 2.5.5, SciPy 1.18.1. The seed `291128` belongs to the original sample. The export uses no new randomness. [Dependencies](requirements.txt)
- **Artifacts** [Export script with checks](experiments/build_representation_controls_9x9.py) · [Control sample](data/representation_controls_9x9.json)

```powershell
python -m pip install -r requirements.txt
python build_representation_controls_9x9.py | Set-Content -Encoding utf8NoBOM representation_controls_9x9.json
```

## 2026-11-28 · 06 · LP extended with quadratic terms

### Hypothesis

The LP with variables for candidate pairs eliminates at least one candidate that is possible in the ordinary LP on some of the twelve unsolved boards fixed in step 05. Separately we check whether the new model excludes the fractional points stored earlier, and on how many boards it determines the whole solution.

### Method

1. We used the fixed starting candidate states of step 05. The pilot had boards 12, 42 and 28. Then we added the other ten unsolved control boards. Puzzle 12 remained a positive control, and its results were not added to the total of new eliminations.
2. We kept the equations \(Ax=b\) of the ordinary LP. For every compatible pair of candidates we added a symmetric non-negative variable \(y_{ab}\), set \(y_{aa}=x_a\), and left out the variables of incompatible pairs, which corresponds to the value zero. For every candidate \(a\) we added the equations \(\sum_j A_{rj}y_{aj}=b_r x_a\). Cells already fixed were replaced by constants in the direct model. We checked that these substitutions kept exactly the sum equations that still contain candidates of open cells. [General background of the method, Sherali and Adams 1990](https://epubs.siam.org/doi/10.1137/0403036)
3. We proved eliminations with smaller LPs. If \(x_a>0\) in the quadratic model, the vector obtained by dividing \(y_{aj}/x_a\) satisfies the equations of the ordinary LP in the starting state, and its component \(a\) is 1. So a proved upper bound \(x_a<1\) of the ordinary LP forces candidate \(a\) to zero in the quadratic model. If \(x_a=0\), non-negativity, symmetry and the sum equations force every pair variable containing the same candidate to zero as well. This carries proved eliminations into the next round. We tested every candidate of every open cell without the reference solution. For every elimination we checked the HiGHS dual certificate with exact fractions. The fraction denominators were at most 100,000, and the numerical threshold for searching a new certificate was \(1-10^{-8}\).
4. For all 13 boards we also built the direct sparse quadratic model. We checked every equation of the binary solution obtained and its product matrix \(xx^\mathsf{T}\) with exact integers, and compared the solution with the one confirmed earlier by exact cover. In the direct LP we maximised the total weight of the candidates that differ from the derived solution. The numerical tolerance was \(10^{-8}\) and the time limit of one direct LP run 20 seconds. We validated the stored original fractional points against the ordinary LP with exact fractions and looked for at least one positive coordinate that the quadratic model forced to zero.

### Results

| Measure on the twelve control boards | Ordinary LP after strong propagation | LP with quadratic terms |
| --- | ---: | ---: |
| Extra candidate eliminations | 0 | 754 |
| Extra cells fixed | 0 | 430 |
| Boards fully determined | 0 / 12 | 12 / 12 |
| Stored fractional points excluded | 0 / 12 | 12 / 12 |

Three boards needed one round of proof and nine needed two. For example, on board 42 the weight of candidate `r1c7=5` in the stored fractional point was \(1/2\). The exact upper bound of the ordinary LP also stayed at \(1/2\). The extra relations implied that positive weight would require a feasible point with weight 1 on the same candidate. So the upper bound of the candidate became zero in the quadratic model.

Puzzle 12 kept the result of the positive control. The quadratic model fixed all 49 cells, which the ordinary LP could fix too. All 13 direct LP runs gave zero, within the numerical tolerance, as the largest total weight on candidates that differ from the solution. On all 13 boards the derived solution matched the exact-cover solution. Together with the positive control, 1,588 LP queries of smaller models were made. The direct models had 42–154 candidate variables of open cells, 781–11,136 pair variables and 3,272–29,764 non-empty equations. [Report with exact bounds and excluded coordinates](results/step06/lp_results_quadratic_9x9.json)

### Interpretation

**The hypothesis was confirmed on all 12 boards.** On every board the projection of the quadratic model onto the original candidate variables contained only the correct solution. The exact conclusion rests on the dual certificates and on the feasibility of the binary solution. The computations of the direct quadratic model give a separate numerical cross-check. The eliminations came from pair relations of candidates without combinatorial backtracking search. Backtracking and exact cover were used in earlier steps to check the reference solutions.

The sample was chosen deliberately because the ordinary LP made no further progress on these boards. The experiment does not show what share of other 9 × 9 puzzles is solved in the same way. The growth of the number of pair variables and the cost of 1,588 smaller LP queries remain a separate comparison. The experiment did not measure a speed advantage or prove the scientific novelty of the method.

### Decisions

We keep the direct quadratic model and the exact eliminations from the smaller LPs as two separate checks. In comparisons of further mathematical methods the quadratic model is now the stronger baseline. A particularly valuable next check is to find a fresh unique-solution board on which the quadratic model keeps a fractional point.

### Open questions

- How often does the quadratic model fail on an independently built 9 × 9 sample, and what would a concrete counterexample be?
- Does the spectrum or the null space of the candidate matrix help to predict which candidates of the ordinary LP vanish in the quadratic model?
- If a counterexample to the quadratic model appears, does some additional polynomial relation or Gröbner-basis elimination give new conclusions there?

### Reproducibility

- **Experiment Git commit** `88f4b59a72a9fc4e0e49c25d031cf7dbc7fa6cd1`. The fixed input comes from commit `52a8facb24381b46ea8cb964cdfdd56fb66e421d`.
- **Environment** Python 3.12 on Windows, NumPy 2.5.5, SciPy 1.18.1 and HiGHS. No new randomness was used. The seed of the original control sample is `291128`. [Dependencies](requirements.txt)
- **Artifacts** [Experiment code and certificate checks](sudoku_lp/lp_experiment_quadratic_9x9.py) · [Control sample](data/representation_controls_9x9.json) · [Experiment report](results/step06/lp_results_quadratic_9x9.json)

The rerun gave the same report. The option `--pilot` limits the run to boards 12, 42 and 28.

```powershell
python -m pip install -r requirements.txt
python lp_experiment_quadratic_9x9.py --pilot
python lp_experiment_quadratic_9x9.py | Set-Content -Encoding utf8NoBOM lp_results_quadratic_9x9.json
```

## 2026-11-28 · 07 · Relation to the Sherali–Adams hierarchy

### Hypothesis and method

We checked whether the direct pair-variable LP of step 06 is equivalent to the Sherali–Adams level whose largest monomial degree is two. We compared the equations created by `build_quadratic_lift` with the Sherali–Adams linear constraints for this particular formulation of Sudoku. After substituting fixed values, every remaining constraint has the form \(\sum_{i\in S}x_i=1\) and \(0\le x_i\le1\). [Sherali and Adams, 1990](https://doi.org/10.1137/0403036) · [Laurent, definition and comparison of levels, §3.2](https://pure.uvt.nl/ws/files/1215671/Comparison.pdf)

### Results

**The direct model is the degree-2 Sherali–Adams relaxation of this formulation.** We name the level by the monomial degree, because the numbering of the hierarchy depends on the source. Multiplying an equation by \(x_a\) gives \(\sum_{i\in S}y_{ai}=x_a\). The product of the same equation with \(1-x_a\) is obtained by subtracting the first product from the original equation. On the diagonal \(y_{aa}=x_a\). If \(a\) and \(b\) belong to the same sum equation, only zero total weight is left after the diagonal. So \(y_{ab}=0\), as in the implementation.

The remaining Sherali–Adams constraints of the pairs also follow from the equations used. Choose the cell equation of each candidate, \(a\in S\) and \(b\in T\). The row and column sums of the non-negative table \(Y_{S,T}\) are \(x_i\) and \(x_j\), and its total is 1. The cell \((a,b)\), the rest of its row, the rest of its column and the remaining rectangle of the table give the non-negative values \(y_{ab}\), \(x_a-y_{ab}\), \(x_b-y_{ab}\) and \(1-x_a-x_b+y_{ab}\). These are all the constraints that arise from degree-2 products. So the equivalence holds in both directions, already before the projection onto \(x\)-space.

### Interpretation and decisions

Repeating the smaller conditional LPs of step 06 is a correct way to prove single zero bounds. It checks every candidate separately. The full model must in addition fit all conditional tables into one symmetric solution of the pair variables. We therefore treat a stall of the conditional method and a fractional counterexample of the full model as separate results.

### Open questions

On which boards do the separate tests of the conditional method fail although the joint pair-variable model determines the whole solution? On which does an exactly checkable fractional point remain in the joint model?

### Reproducibility

The equation check is based on the direct model of commit `88f4b59a72a9fc4e0e49c25d031cf7dbc7fa6cd1`. The derivation of the equivalence is algebraic and uses no randomness or dependencies. [Implementation of the direct model and the conditional tests](sudoku_lp/lp_experiment_quadratic_9x9.py)

## 2026-11-28 · 08 · Independent sample, 16 × 16 and the search for a counterexample

### Hypothesis

The result of the previous experiment holds on at least some independent hard 9 × 9 boards and on one 16 × 16 board. We also looked for a board with one discrete solution whose degree-2 Sherali–Adams model admits an exactly checkable fractional projection. A separate goal was to find cases where the iteration of conditional LPs eliminates no further candidate.

### Method

We used all of Norvig's `top95` and `hardest` boards and the first three puzzles of the Tdoku `forum_hardest_1106` file. In total there were 109 distinct 9 × 9 boards. We checked the uniqueness of every solution with exhaustive search. The 16 × 16 control was the first 16 × 16 base puzzle of the Scaled Sudoku Instances data set, with 94 givens. Its published solution was checked against the givens and every unit. [Description of Norvig's collections](https://www.norvig.com/sudoku.html) · [Tdoku test collections](https://github.com/t-dillon/tdoku/blob/master/benchmarks/README.md) · [Fixed 16 × 16 source file](https://github.com/zayenz/scaled-sudoku-instances/blob/a8596ccaa29587c821c1ccf29225a66a7b4d5a13/base/16x16/chunk-0001/puzzle-000001.sdk.txt)

We applied the strongest propagation of step 04, solved the ordinary LP and ran the conditional LP tests of step 06. Candidates forced to zero were proved with exact fractions. When the conditional method stalled, we fixed every remaining candidate of every open cell to the value 1 separately and validated the ordinary LP solution with exact fractions. This confirms the limit of the test independently of the solver tolerance. With the full model we either measured the maximum total weight of wrong candidates or searched for a feasible point whose wrong total weight is at least 1. As a mathematical counterexample we required positive weight and exact satisfaction of every pair equation. When there was no result we used longer run limits and smaller models with the zeros already proved. On `top95` we limited ourselves to the exact conditional certificates.

In the direct comparison every board ran in a separate Python process. Times are wall-clock times of a single run. Memory is the cumulative peak working set of the Windows process after the step, which includes the work of Python, SciPy, the rules and the solver. We stored the size of the sparse CSR matrix buffers separately. The diagnostic objective of the ordinary LP and of the degree-2 model uses the reference solution. The conditional eliminations are made independently of it.

### Results

| 9 × 9 collection | Boards | Propagation solved | Conditional LPs finished | Conditional LPs stopped |
| --- | ---: | ---: | ---: | ---: |
| Norvig `top95` | 95 | 29 | 66 | 0 |
| Norvig `hardest` | 11 | 3 | 6 | 2 |
| Tdoku `forum_hardest_1106`, first three | 3 | 0 | 1 | 2 |
| Total | 109 | 32 | 73 | 4 |

| Exactly confirmed stall of the conditional method | Candidates eliminated before the stall | Open cells | Remaining candidates whose weight 1 is exactly feasible in the ordinary LP |
| --- | ---: | ---: | ---: |
| Norvig `hardest` no. 2 | 5 | 56 | 199 |
| Norvig `hardest` no. 6 | 8 | 57 | 208 |
| Tdoku 1106 no. 1 | 28 | 58 | 212 |
| Tdoku 1106 no. 2 | 6 | 58 | 236 |

**Tdoku 1106 no. 1 separates the two methods exactly.** After eliminating 28 candidates, the conditional check can still find, for every remaining candidate separately, a point of the ordinary LP with weight 1. The joint degree-2 model, on the other hand, forces all weight onto the correct full solution. We checked the zero optimum with an exact dual certificate and the exact feasibility of the binary solution. The repeated check of the dual certificate reads the 1,885 stored non-zero rational multipliers and checks every column constraint of the dual and the objective value. After removing the proved zeros HiGHS solved this model in one run in about 0.22 seconds. [Tdoku no. 1 with the stored certificate](results/step08/lp_external_forum_line1_reduced.json)

**No mathematical counterexample of the full model was confirmed.** The largest numerical total weight of wrong candidates in the reduced full model of Norvig `hardest` no. 2 was about \(1.8\times10^{-9}\). Recovering an exact zero bound or an exact fractional point did not succeed. The direct models of Norvig no. 6 and Tdoku 1106 no. 2 reached the time limit even after removing the proved zeros. A longer run of the original model of Norvig no. 6 also reached the 75-second limit. [Norvig no. 2](results/step08/lp_external_hardest_line2_reduced.json) · [Norvig no. 6, longer run](results/step08/lp_external_hardest_line6_extended.json) · [Tdoku no. 2](results/step08/lp_external_forum_line2_reduced.json)

On the 16 × 16 board 148 cells remained open after strong propagation. The conditional LPs eliminated 132, 211, 203 and 11 candidates in four rounds, **557** in total. All 148 cells got a fixed value, and the resulting board matched the published solution. Degree-2 feasibility together with these exact eliminations proves that the solution of this model is unique. The large direct LP reached the 20-second limit.

| Measure | Norvig `hardest` no. 11, 9 × 9 | Scaled Sudoku 16 × 16 no. 1 |
| --- | ---: | ---: |
| Variables of the ordinary LP after propagation, fixed ones included | 223 | 813 |
| Pair variables in the direct model | 18,729 | 242,532 |
| Non-empty equations of the final model | 44,804 | 415,132 |
| Peak process memory of the ordinary LP | 77.1 MiB | 79.5 MiB |
| Time of the conditional tests | 0.75 s | 19.46 s |
| Solve time of the direct model | 0.19 s | 20.29 s and time limit |
| Peak process memory of the direct model | 147.3 MiB | 735.9 MiB |

The CSR buffers of the 16 × 16 direct LP took 28.6 MiB. The peak working set of the process was larger, because it also covers building the model, the solver and the earlier steps. [9 × 9 measurements](results/step08/lp_external_hardest.json) · [16 × 16 measurements](results/step08/lp_external_scaled16.json) · [Exactly checked conditional stalls](results/step08/lp_external_conditional_stalls.json)

### Interpretation

The results on independent boards confirm the benefit of the representation and show that the computational behaviour of the full model and of the smaller conditional LPs has to be judged separately. An exact stall of the conditional tests means that every candidate has a separate feasible witness in the ordinary LP. The full model requires a joint symmetric pair table of these witnesses. A time limit or a very small positive numerical total weight does not prove a fractional solution of that table. The sample is not a random sample of a universal population of hard Sudokus, and one 16 × 16 board does not show general scalability.

### Decisions

We keep the four exact stalls of the conditional method. Of them, Tdoku no. 1 is an exactly proved example where the full model is tighter. We leave the state of the other three full models open. Conclusions that depend on time limits or rounding are marked separately. A wider 16 × 16 comparison needs more than one control board.

### Open questions

How can one find, on a unique-solution board, a rational pair-variable witness with positive total weight on wrong candidates? One option is to work in the subspace of the pair variables after removing redundant equations, and to validate the point found in the original sparse model. A second question is whether exact preprocessing of conditional zeros on other hard boards reduces the cost of the direct model as strongly as for Tdoku no. 1.

### Reproducibility

- **Experiment Git commit** `599b13c135ceae4d8ed39c9a67c5c6a960a4d000`.
- **Environment** Python 3.12 on Windows, NumPy 2.5.5, SciPy 1.18.1 and HiGHS. The stored reports contain the platform data and the time limit of every numerical run. The times and peak process memory in the reports depend on the environment.
- **Selection and seeds** The order of the main experiment was the file order of the sources. The first three records of Tdoku 1106 come from the file `data.zip` of commit `af426180dc53aef89b82868e7b3fdfcf42165654`. The experiment code uses no randomness.
- **Artifacts** [Measurement code](sudoku_lp/lp_benchmark_external.py) · [Check of the conditional stalls and of the stored dual certificate](experiments/verify_conditional_stalls.py) · [Norvig top95 results](results/step08/lp_external_top95.json) · [Norvig hardest results](results/step08/lp_external_hardest.json) · [Tdoku results](results/step08/lp_external_forum.json) · [16 × 16 results](results/step08/lp_external_scaled16.json)

```powershell
python -m pip install -r requirements.txt
python lp_benchmark_external.py top95 --conditioning-only
python lp_benchmark_external.py hardest
python lp_benchmark_external.py forum --witness-feasibility --method highs-ipm --direct-limit 32
python lp_benchmark_external.py scaled16
python lp_benchmark_external.py hardest --line 2 --direct-limit 75
python lp_benchmark_external.py hardest --line 6 --direct-limit 75
python lp_benchmark_external.py hardest --line 2 --apply-certified-zeros --direct-limit 40
python lp_benchmark_external.py hardest --line 6 --apply-certified-zeros --direct-limit 40
python lp_benchmark_external.py forum --line 1 --apply-certified-zeros --direct-limit 40
python lp_benchmark_external.py forum --line 2 --apply-certified-zeros --direct-limit 40
python verify_conditional_stalls.py
```

## 2026-11-28 · 09 · Choosing pair relations from the dual certificate and LP points

### Hypothesis

To prove that the solution of Tdoku 1106 puzzle no. 1 is unique, only part of the Sherali–Adams pair equations and pair variables is needed. We checked two separate questions. How small a model remains on the basis of the dual certificate already known? Can a sufficient model also be found on the fly, without the full model or the reference solution of the puzzle being an input of the selection algorithm?

### Method

All variants started from the fixed state of step 08 after the 28 exact conditional eliminations. 58 cells were open, with 212 candidates in them. We compared four variants.

1. **Full model.** We built the old direct model from the same starting state and maximised the weight of the candidates that differ from the reference solution.
2. **Audit of the stored dual certificate.** We enumerated the row addresses of the full model without creating the pair columns. We built only the 1,885 equations with a non-zero dual multiplier, and only the pair columns that occur in those equations. We kept all 212 original candidate variables, because the objective columns are among them. We checked rational dual feasibility and the zero optimum, and the feasibility of the product matrix of the integer solution. A later LP run was a separate numerical cross-check.
3. **Dynamic selection with the reference.** We started with the base equations only. After every run we added the product equations of up to eight candidates not yet chosen. In the ranking we preferred candidate \(a\) if, for some constraint, the sum of the weights of the compatible partners in the current point stayed below \(x_a\). That is a necessary condition of the full model, because \(y_{ab}\le x_b\). Next we preferred values close to 0.5. After a choice made by fractionality we added the equations of the chosen candidates and created pair columns only at their first use. In this variant the maximised wrong total weight used the reference solution.
4. **Dynamic selection without a given answer.** We used the same selection rule on a linear objective chosen with a fixed seed. When the projection gave a binary correct board, we used the solution just found in the next LP to exclude every other solution. The reference solution was read only for the final check. We compared seeds 0–4. Both dynamic variants had an anchor limit of 64, a block size of 8 and a time limit of 15 seconds per LP.

The dual certificate gives a smaller model, because removing equations with zero multiplier keeps the dual objective value. If a pair column occurs in no remaining equation and its objective weight is zero, the dual constraint of the column is satisfied automatically. Every point of the full model satisfies the chosen equations. So a zero optimum of even the weaker model proves that the projection of the full model has only one point.

### Results

| Variant | Equations | Pair variables | Peak process memory | Wall-clock time |
| --- | ---: | ---: | ---: | ---: |
| Full model | 48,568 | 21,318 | 153.9 MiB | 0.27 s |
| Submodel of the earlier dual certificate | 1,885 | 3,138 | 82.1 MiB | 0.05 s |
| Dynamic, with the reference | 7,528 | 5,984 | 94.9 MiB | 2.93 s |
| Dynamic, without a given answer, seed 0 | 5,704 | 4,583 | 90.9 MiB | 1.89 s |

The submodel of the earlier certificate keeps 36 original sum equations and 1,849 product equations for 195 candidates. The strict column bounds of the exact dual force 1,304 pair variables of this model to zero. The report lists the numbers of the original constraints used, both candidates of every pair and the strict zeros. The numbers of the original constraints are zero-based. The first 81 are the cells, and the rest follow by row, column and box group and by symbol. [Audit of the earlier certificate and list of pairs](results/step09/lp_adaptive_audit.json)

The run without a given answer found the full board after 24 chosen candidates. One more LP with the same equations gave an exact uniqueness certificate. Compared with the full model, the run created **78.5% fewer pair variables**. The 1,326 stored non-zero dual multipliers in turn sufficed for a submodel with only **1,742 pair variables**. The checker validated both the dynamic model and the smaller certificate extracted from it with exact fractions, without running an LP solver. [Run without a given answer and its certificate](results/step09/lp_adaptive_blind.json) · [Certificate check](results/step09/lp_adaptive_verified_blind.json)

All five seeds found the correct full board. An exact uniqueness certificate of the submodel was obtained on three seeds of five. In the repeated runs of seeds 2 and 3 the numerical HiGHS total weight of wrong candidates stayed below \(2\times10^{-12}\), but no exact dual certificate was recovered. In the run of seed 0 and in the comparison run with the reference, the simple partner-weight test found no violating candidate. In those runs the choice was therefore decided by a candidate weight close to 0.5. [Seed comparison](results/step09/lp_adaptive_seed_check.json) · [Run with the reference](results/step09/lp_adaptive_guided.json) · [Full model measurement](results/step09/lp_adaptive_full.json)

### Interpretation

**The hypothesis was confirmed on this board.** A subset of the pair equations was sufficient even when its selection started without the reference solution and without data of the full model. The dual certificate gives a concrete sufficient subset. The experiment does not establish that every equation or pair used in this certificate is indispensable, or that the subset is minimal.

For seed 0 the smaller model also meant a smaller peak process memory, but the dynamic variant solved several LPs and took longer than the full model on this board. The time of the retrospective audit starts from an existing stored dual certificate. The peak memory values of the table are peak working sets of separate Windows processes, and the times are readings of single runs. The experiment starts after the 28 eliminations proved earlier, and the measurements do not include finding that starting state. The scope of the result is one 9 × 9 board and five initial objectives.

### Decisions

We keep the order of the equations found automatically and the exact dual certificate together with the checker. From now on we use as separate measures the computation spent on discovery, the number of pairs created during discovery and the size of the final certificate. The simple partner-weight check stays as a comparison, because its preference did not apply in the main runs of the experiment.

### Open questions

- Does a more precise feasibility test of the conditional table find better equations to add than ranking by closeness to 0.5?
- Instead of adding a whole block of candidates at once, can single constraints or small separating blocks be added, continuing from the previous LP?
- Would the same approach also reduce the memory cost of the direct model on the earlier 16 × 16 board, and find a certificate there where the cheaper conditional tests alone fail?

### Reproducibility

- **Experiment Git commit** `198d534f387cbe608bb5632ba0366eb949875d62`. The fixed candidates and the earlier certificate come from step 08, commit `599b13c135ceae4d8ed39c9a67c5c6a960a4d000`. [Source case](results/step08/lp_external_forum_line1_reduced.json)
- **Environment** Python 3.12 on Windows, NumPy 2.5.5, SciPy 1.18.1 and HiGHS. [Dependencies](requirements.txt)
- **Seeds** We ran the variant without a given answer with seeds 0–4. The stored certificate that can be checked without an LP solver is from seed 0. Its rerun gave the same candidate order, solution and dual certificate.
- **Code and certificates** [Experiment code](sudoku_lp/lp_experiment_adaptive_9x9.py) · [Certificate of seed 0](results/step09/lp_adaptive_blind.json) · [Check output](results/step09/lp_adaptive_verified_blind.json)

```powershell
python -m pip install -r requirements.txt
python lp_experiment_adaptive_9x9.py full
python lp_experiment_adaptive_9x9.py audit
python lp_experiment_adaptive_9x9.py adaptive
python lp_experiment_adaptive_9x9.py blind --seed 0
python lp_experiment_adaptive_9x9.py verify --proof lp_adaptive_blind.json
0..4 | ForEach-Object { python lp_experiment_adaptive_9x9.py blind --seed $_ }
```

## 2026-11-28 · 10 · Basis reuse, equation export and certificate recovery

### Hypothesis

For the same sequence of adaptive LP rounds, keeping the simplex basis can reduce the number of iterations and the solve time. We also studied whether a graph-based choice of candidates finds a smaller model, and whether the two failed exact certificates are caused by the recovery of the dual multipliers. A further goal was to provide a certificate of the matrix and of the whole preprocessing that can be checked starting from the original givens.

### Method

- **Incremental LP.** We replayed the five stored LPs of seed 0 of step 09 with exactly the same anchor blocks, row and column order and objectives. HiGHS stayed in the same Python process for the whole sequence, and new columns and rows were added with `addCols` and `addRows`. We compared four combinations of single-threaded dual simplex: basis kept or cleared, and presolve on or off. We measured the median of five repetitions and checked that the optima of all runs agreed. [HiGHS guide on modifying LP data and the basis](https://github.com/ERGO-Code/HiGHS/blob/master/docs/src/guide/further.md)
- **16 × 16 load test.** We took the same board with 94 givens as in step 08 after strong propagation. From the first LP we chose three fixed blocks of eight anchors in advance and tried the same four solver settings. This was a single-run measurement of the initial sequence with a total solver budget of four seconds.
- **Graph-based choice.** We compared on the Tdoku no. 1 board with the same random seed 0. The new score multiplied the fractionality of a candidate by the sum of the fractionality of the candidates incompatible with it. We checked the subset of the exact certificate without solving the LP again.
- **Dual recovery.** On the final models of seeds 2 and 3 we checked denominator limits of 10,000, 100,000 and 1,000,000, counting exactly the violated column inequalities. Then we searched for a new zero-valued dual for the same model that minimises the sum of the absolute values of the multipliers. The search was limited to the non-zero rows of the original numerical dual (threshold \(10^{-8}\)). Where needed we also added as equalities the known tight columns that correspond to the positive coordinates of the integer solution.
- **Certificate package.** We exported the original 324 × 553 matrix and the final 5,704 × 4,795 sparse integer matrix in Matrix Market form, and in JSON the construction indices, the right-hand side, the objective vector and the rational dual multipliers. We added a certificate for the 290 propagation eliminations from the original givens, and separate certificates for the 28 conditional eliminations. A standard-library checker rebuilds the Sudoku constraints separately and checks every certificate with exact fractions. [Data format and construction rules](docs/ADAPTIVE_CERTIFICATE.md)

### Results

| 9 × 9 replay, five repetitions | Simplex iterations | Total replay time |
| --- | ---: | ---: |
| Cold, no presolve | 23,514 | 2.24 s |
| Warm, no presolve | 13,146 | 2.09 s |
| Cold, with presolve | 21,762 | 1.56 s |
| Warm, presolve option on | 11,303 | 1.74 s |

After the first round the warm runner had a valid basis in every round. In the comparison without presolve this saved 44.1% of the iterations and about 7% of the total time. The fastest here was the cold run with presolve. In the second LP of the 16 × 16 initial sequence, with 5,495 pair columns, the warm presolve setting took 2.82 s and the cold variant with presolve 0.84 s. All four variants reached the total budget of four seconds in the third LP (10,964 pairs). [9 × 9 measurements](results/step10/lp_incremental_benchmark.json) · [16 × 16 initial sequence](results/step10/lp_incremental_16x16_prefix.json)

The graph score needed 32 anchors and 5,978 pair columns to find the solution and the exact certificate. The earlier fractionality score needed 24 anchors and 4,583 pair columns. On the other hand the final exact certificate of the graph variant was smaller. It needed 1,079 equations and 1,384 pair columns. Compared with the full model that is about 2.2% of the equations and 6.5% of the pair columns. [Run of the graph variant and its dual certificate](results/step10/lp_adaptive_graph_pilot.json)

The original dual multipliers of seeds 2 and 3 gave violated column inequalities when converted into exact fractions. For seed 3 a separate \(\ell_1\) minimisation found **an exact certificate with 3,058 non-zero multipliers for the same model**. For seed 2, 17 violated inequalities remained after the recovery with the largest denominator limit. The largest violation was about \(4.1\times10^{-11}\) and remained even when the known tight columns were added. The uniqueness of the submodel of seed 2 stayed exactly unconfirmed. [Diagnostics of seed 2](results/step10/lp_dual_diagnostic_2.json) · [Diagnostics of seed 3](results/step10/lp_dual_diagnostic_3.json) · [Recovered certificate of seed 3](results/step10/lp_seed3_recovered_proof.json)

**Independent check reported by the user.** The user's own code reconstructed for step 09 the 212 candidates, 24 anchors, 5,704 equations and every pair relation. It confirmed the 1,326 stored dual multipliers, the zero dual objective, every dual inequality and the certificate subset with 1,742 pair columns. According to the user, a separate MRV backtracking search with 30,074 nodes also confirmed the uniqueness of the original Sudoku and got the same full solution. The user's check used neither our check function nor an LP solver. Separately, the new matrix package passed our standard-library check, including all 318 eliminations made before the pair model.

### Interpretation

Keeping the basis helped in the same workflow without presolve. Iteration costs differed, and the gain vanished when the cold run with presolve was the baseline. The single partial 16 × 16 run gave no break-even point. On one board the graph score gave a larger model during the search and a smaller final certificate. These two quantities must continue to be measured separately.

### Decisions

We keep the working title and the independently checkable matrix package. In comparisons of basis reuse we also measure the cold variant with presolve. We measure the success of dual recovery separately from whether HiGHS called the numerical result optimal.

### Open questions

Can the choice between keeping the basis and presolve be made on the fly for the next LP? With smaller blocks added, does a time break-even point appear at 16 × 16? What model and certificate size does a spectral score give? For seed 2 a more effective exact dual recovery remains open.

### Reproducibility

- **Experiment Git commit** `55937083fd12d62155d6d9de47282d6d39b0431a`. The stored original sequence of five rounds comes from commit `198d534f387cbe608bb5632ba0366eb949875d62`.
- **Environment** Python 3.12 on Windows, NumPy 2.5.5, SciPy 1.18.1 and separate HiGHS `highspy` 1.16.0. The Python standard library suffices to run the check package. [Measurement dependencies](requirements-incremental.txt)
- **Seeds and limits** The 9 × 9 replay uses the stored seed 0 and five repetitions. The 16 × 16 choice uses seed 0, one repetition and a solver budget of four seconds. The dual recovery checks the earlier failed seeds 2 and 3. The graph experiment uses seed 0 and the same block and anchor limits as the earlier choice.
- **Artifacts** [Description of the matrices and the certificate](docs/ADAPTIVE_CERTIFICATE.md) · [Basis reuse code](experiments/lp_benchmark_incremental.py) · [Dual recovery code](sudoku_lp/diagnose_adaptive_duals.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_benchmark_incremental.py --output lp_incremental_benchmark.json
python lp_benchmark_incremental.py --size 16 --repeats 1 --limit 4 --output lp_incremental_16x16_prefix.json
python lp_experiment_adaptive_9x9.py blind --selector graph --seed 0
python diagnose_adaptive_duals.py 2
python diagnose_adaptive_duals.py 3 --proof-output lp_seed3_recovered_proof.json
python lp_experiment_adaptive_9x9.py verify --proof lp_seed3_recovered_proof.json
python export_adaptive_certificate.py
python -I -S verify_adaptive_certificate.py
```

## 2026-11-28 · 11 · Shared pairs in exact certificates

### Hypothesis

Exact dual certificates use the variable of some candidate pairs in the anchor equations of both candidates more often than a random choice of the same number and type of equations would. Separately we check whether the concrete identities of the pairs also repeat across certificates, and whether the current adaptive choice finds small certificates on other boards. In addition we tried to search for a direct fractional counterexample on two boards that remained open earlier.

### Method

- **Certificates.** We analysed the full-model certificate of Tdoku 1106 no. 1 from step 08 and four adaptive certificates from steps 09 and 10. For further comparison we chose Norvig's `hardest` boards 3, 7, 8, 10 and 11. After strong propagation they still had wrong weight in the ordinary LP, but step 08 confirmed the uniqueness of the solution in the degree-2 model. We recomputed the dual certificates of the full models of these five boards and checked them with exact fractions. [Background of Norvig's collection](https://www.norvig.com/sudoku.html) · [Earlier independent experiment](results/step08/lp_external_hardest.json)
- **Graph.** We took only the equations with a non-zero dual multiplier. A pair variable occurs at both anchors if it occurs in at least one remaining equation with the anchor of each candidate. These pairs form a graph between the anchors. We measured the number and share of these pairs, the largest connected component, the geometric closeness on the board and the Jaccard similarity of common conflict neighbours.
- **Null model.** From the source model of every certificate we drew 200 random samples without replacement. We compared both the same number of pair equations and a stricter control that kept, for every anchor, the number of cell, row, column and box equations with each number of pair columns per row. The original sum equations do not take part in the pair features. When estimating the overlap of different certificates we also took a random subsample of the pairs of the matched random samples, so that the total numbers of pairs of the different certificates matched exactly.
- **Transfer.** On five Norvig boards we ran the adaptive method that chooses by the fractionality of the current candidate. All used the same seed 0, blocks of eight anchors and up to 32 anchors. No new score was tuned on these boards. The solution was not given as input. We compared the solution obtained with the full solution checked earlier and validated the stored dual certificates exactly.
- **Counterexample.** We rechecked the uniqueness of the discrete solution of Norvig `hardest` no. 6 and Tdoku 1106 no. 2. After the conditional eliminations used earlier we chose the wrong candidate with the largest weight in the point of the ordinary LP. We searched for a feasible point of the degree-2 model where the weight of this candidate would be at least \(1/16\). The HiGHS time limit was 15 seconds per board. [Data of the counterexample probe](results/step11/lp_structure_counterexample_probe.json)

### Results

| Measure per certificate | Comparison with the matched random sample |
| --- | --- |
| Number and share of pairs occurring in the equations of both anchors | Both above the 95th percentile on all 10 certificates |
| Total number of distinct pairs | Below the 5th percentile on all 10 certificates |
| Mean Jaccard similarity of common conflict neighbours | Above the 95th percentile on 9 of 10 certificates |
| Share of pairs of cells sharing a Sudoku unit | Above the 95th percentile on 5 of 10 certificates |
| Largest connected component of two-sided pairs | Covered every anchor used on all 10 certificates. Above the 95th percentile of the null model on 8 of 10 certificates. |

In the Tdoku certificate of seed 0 both anchors used 101 pairs, against 68.9 on average in the matched random sample. In the full-model certificate of Norvig no. 11 the corresponding numbers were 585 and 102.9. The concrete pair lists of the different Tdoku certificates overlapped little; the Jaccard similarities stayed in the range 0.036–0.159. When the control also equalised the total size of the pair lists of the certificates, the actual overlap was above the 95th percentile in five comparisons of ten. No comparison was below the 5th percentile. [Structure measures and overlaps](results/step11/lp_structure_results.json)

| Norvig `hardest` board | Pairs of the full model | Pairs created adaptively | Pairs of the exact certificate | Share of the full model |
| --- | ---: | ---: | ---: | ---: |
| 3 | 11,985 | 4,357 | 460 | 3.84% |
| 7 | 3,858 | 662 | 24 | 0.62% |
| 8 | 4,585 | 714 | 148 | 3.23% |
| 10 | 10,251 | 1,094 | 112 | 1.09% |
| 11 | 18,729 | 2,922 | 636 | 3.40% |

The adaptive method found the correct solution and an exact uniqueness certificate on all five boards. In the counterexample search both LP runs reached the time limit. No exact fractional witness was found.

### Interpretation

**The most consistent relation was the use of the same pair variable at both anchors.** It held even after matching the anchors, the Sudoku equation family and the number of pairs of every row. The result in absolute numbers rules out the explanation that the larger share came only from a smaller denominator. Sharing a unit and the repetition of concrete pairs were less consistent. The five Tdoku certificates concern the same board and the results are descriptive. The null model does not show whether deliberately adding two-sided pairs causes a smaller certificate.

For a fixed \(x\) the feasibility of the pair model can be checked by connected components of the graph of these shared variables. Every pair column can occur only in the equations of its two anchors. Here one component covered the whole set of anchors of every exact certificate, so a simple split of this graph into small separate problems does not apply to these examples.

The transfer experiment shows that a small certificate and its automatic discovery repeated on other boards. We chose the boards because of prior known degree-2 success, so five of five does not estimate the success of the method on hard Sudokus in general. The probes with time limits still leave open the question of a mathematical counterexample of the full model.

### Decisions

We keep the use of both anchors and the number of common conflict neighbours as candidate structural features. In the next experiment we compare them with the earlier ranking by closeness to 0.5 on the same starting domains. The comparison must keep the model size reached during the selection apart from the size of the subset that suffices for the final certificate. The measurement results and the new exact dual certificates are stored in the same report.

### Open questions

- Does a deliberate choice of shared pairs reduce the number of anchors needed on boards not chosen before?
- Does the compact but connected certificate graph have small cuts that help to find local contradictions?
- On which uniquely solvable 9 × 9 board can an exact fractional point of the degree-2 model be shown?

### Reproducibility

- **Experiment Git commit** `38122fdfdedb944566247b6ad9c790e7445f3b52`.
- **Environment** Python 3.12.14 on Windows, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS. [Dependencies](requirements.txt)
- **Seeds** Seed of the random samples `291129`, 200 samples in every control. Objective seed of the transfer experiment `0`.
- **Artifacts** [Structure experiment code](sudoku_lp/analyze_adaptive_structure.py) · [Structure results and exact dual certificates](results/step11/lp_structure_results.json) · [Counterexample probe code](experiments/probe_quadratic_counterexample.py) · [Counterexample probe results](results/step11/lp_structure_counterexample_probe.json)

The rerun of the structure experiment gave the same JSON. We checked the counterexample probe from the stored statuses. The behaviour of LP runs with a time limit can change in a different computing environment.

```powershell
python -m pip install -r requirements.txt
python analyze_adaptive_structure.py --samples 200 --transfer --output lp_structure_results.json
python probe_quadratic_counterexample.py --time-limit 15 --output lp_structure_counterexample_probe.json
```

## 2026-11-28 · 12 · Extending the anchor network when choosing pair equations

### Hypothesis

In the exact certificates of step 11 the same pair variable was often used in the equations of both anchors, and the anchors had many common conflict neighbours. We checked whether this descriptive relation can become a selection rule. The hypothesis was that choosing anchors by extending the network of the anchors already chosen reduces the number of anchors needed for the solution and an exact uniqueness certificate, compared with choosing by fractionality as in step 09. We also measured separately the number of pair columns created during discovery and the size of the final certificate, as the decision of step 11 required.

### Method

- **Boards.** Tdoku 1106 no. 1 started from the fixed state of step 08 after 28 conditional eliminations. The transfer sample consisted of Norvig `top95` lines 4, 5, 7, 8 and 9. These are the first five boards of the file with open cells left after the strong propagation of step 04. They had 43, 49, 58, 56 and 58 open cells. The starting state of these boards was after strong propagation, without conditional eliminations. The conditional LPs of step 08 solved all five to the end, so these boards are easier than the hard cases of the previous experiment. [Source data](results/step08/lp_external_top95.json)
- **Selection rules compared.** All variants used the workflow without a given answer of step 09: seed 0, blocks of eight anchors, up to 32 anchors and the same capacity-violation preference. The reference solution was used only for the final check.
  1. **`fractionality`** is the rule of step 09. It ranks candidates by \(\min(x_a,1-x_a)\) in the current LP point.
  2. **`network`** chooses the block greedily. Every anchor \(a\) already chosen gives every candidate \(b\) compatible with it the weight \(4x_a(1-x_a)\,J(N_a,N_b)\). Here \(N\) is the set of conflict neighbours of a candidate and \(J\) the Jaccard similarity. The candidate with the largest sum of weights is chosen next, and its own links are added to the sum.
  3. **`network_hybrid`** multiplies the same sum of weights by the candidate's own fractionality \(\min(x_b,1-x_b)\). This variant was added after the first result of the main comparison and is therefore exploratory. The report marks it with the key `exploratory_after_primary_comparison`.
- **Checks.** The script checked every full board found against the independently confirmed reference solution. `verify_and_select` checked every dual certificate with exact fractions. The check covered dual feasibility, the zero objective value and the feasibility of the integer solution. We measured the pair structure of the final certificate with the measures of step 11. We also counted the chosen anchors whose LP weight at the time of choice was 0 or 1 within the tolerance \(10^{-8}\).

### Results

| Board | Anchors F / N / H | Pair columns created F / N / H | Certificate equations F / N / H |
| --- | --- | --- | --- |
| Tdoku 1106 no. 1 | 24 / 32✗ / 32✗ | 4,583 / 6,021 / 5,982 | 1,326 / – / – |
| `top95` no. 4 | 8 / 16 / 16 | 774 / 1,461 / 1,465 | 128 / 118 / 109 |
| `top95` no. 5 | 8 / 32 / 8 | 1,106 / 4,027 / 1,088 | 164 / 379 / 166 |
| `top95` no. 7 | 8 / 16 / 32✗ | 1,670 / 3,269 / 6,323 | 394 / 328 / – |
| `top95` no. 8 | 8 / 32✗ / 24 | 1,434 / 5,249 / 4,014 | 350 / – / 482 |
| `top95` no. 9 | 16 / 24 / 16 | 3,298 / 4,836 / 3,310 | 162 / 551 / 319 |
| **Total** | **72 / 152 / 128** | **12,865 / 24,863 / 22,182** | |

F stands for `fractionality`, N for `network` and H for `network_hybrid`. ✗ marks a run that reached the 32-anchor limit without an exact uniqueness certificate.

- **Success.** `fractionality` found the correct solution and an exact certificate on all six boards. Both network rules got an exact certificate on four boards of six. On Tdoku no. 1 neither network rule found even the full board with 32 anchors. On `top95` no. 8 (`network`) and no. 7 (`network_hybrid`) the correct full board was found, but in the last LP the total weight of wrong candidates remained 28 and 33. No wrong solution was found.
- **Number of anchors.** Neither network rule had fewer anchors than `fractionality` on any board. `network_hybrid` equalled it on boards no. 5 and no. 9.
- **Size of the final certificate.** `network` gave a smaller certificate on boards no. 4 and no. 7 (118 vs 128 and 328 vs 394 equations), and `network_hybrid` on board no. 4 (109 vs 128). On the other comparable boards the certificate was larger, up to 3.4 times (551 vs 162 on no. 9).
- **Wasted anchors.** `network` chose 62 anchors of 152 whose LP weight was already 0 or 1 at the time of choice. `network_hybrid` and `fractionality` never chose such anchors.
- **Two-sided pairs.** `network` increased the number of pairs occurring at both anchors in the final certificates: 3 → 77 on no. 5, 0 → 59 on no. 9 and 5 → 18 on no. 7. At the same time these runs needed more anchors.

Two consecutive runs with the pinned dependencies gave byte-identical JSON. A separate run with the system NumPy 2.4.6 and SciPy 1.18.0 gave the same JSON too. Before that the uncommitted working folder had an earlier report without the `network_hybrid` runs. It was replaced and never reached Git. [Experiment report with rounds, chosen anchors and dual certificates](results/step12/lp_anchor_network_results.json)

### Interpretation

**The hypothesis was rejected in this sample.** Extending the anchor network did not reduce the number of anchors needed on any board. In total it took 2.1 times more anchors and 1.9 times more pair columns. The main weakness of the pure network rule is measurable: compatibility and neighbour similarity do not take into account whether the candidate is already decided in the LP. About 41% of the chosen anchors were such. The exploratory variant weighted by fractionality removed this flaw and still did not beat the baseline rule. Fractionality therefore remains the main signal in this comparison.

The relation of step 11 must now be read more carefully. The network rule increased the number of two-sided pairs in the certificate, but the certificates got larger. The abundance of two-sided pairs seems to be a side effect of a small certificate, or a consequence of the set of anchors, rather than its cause. The result concerns one seed, six boards and one block size. Five `top95` boards were already solvable with the conditional LPs of step 08. So the experiment does not evaluate the selection rules on the hardest cases, and differences on single boards must be treated as descriptive. `network_hybrid` was added after the main comparison, and its result is not an independent confirmatory test.

### Decisions

We keep `fractionality` as the default choice of the adaptive method. Both network rules stay in the code as a repeatable negative comparison. We will not use the structural features of step 11 as a selection preference until some experiment shows a causal effect. In further selection experiments we require every new score to take the current fractionality of the candidate into account, and we run several seeds before drawing conclusions.

### Open questions

- Does the result hold with seeds 1–4 and on all `top95` boards where propagation stopped?
- Why is the `network_hybrid` certificate on board no. 4 the smallest although there were twice as many anchors? Can the certificate size and the discovery cost be optimised separately as two phases?
- The open questions of steps 09 and 10 remain valid: a more precise feasibility test of the conditional table, smaller blocks to add and 16 × 16 scaling.

### Reproducibility

- **Experiment Git commit** `8d7a98b31cf2cbeb1eccdbaa2871f7b71377656c`. The Tdoku starting state comes from step 08, commit `599b13c135ceae4d8ed39c9a67c5c6a960a4d000`. The structure measures come from commit `38122fdfdedb944566247b6ad9c790e7445f3b52` of step 11.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS from the folder `.deps`, matching the file [requirements.txt](requirements.txt). NumPy 2.4.6 and SciPy 1.18.0, used as a check, gave an identical report. The whole run took about 14 seconds.
- **Seeds** Objective seed `0`. Block 8 and anchor limit 32 are fixed in the script.
- **Artifacts** [Experiment code](experiments/lp_anchor_network_experiment.py) · [Selection rules in the adaptive method](sudoku_lp/lp_experiment_adaptive_9x9.py) · [Experiment report](results/step12/lp_anchor_network_results.json)

```powershell
python -m pip install -r requirements.txt
python lp_anchor_network_experiment.py --output lp_anchor_network_results.json
```

## 2026-11-28 · 13 · The real effect of one anchor and the features that predict it

### Hypothesis

In steps 09–12 anchors were chosen by indirect features, by fractionality or by connectedness between anchors. Here we measured the real effect of every unchosen anchor on the relaxation. The question is how much adding the anchor excludes of the fractional points that are currently feasible. Then we studied which blind features predict this effect. The same idea is used in mixed-integer optimisation: *strong branching* measures the real effect of every branching, and cheap rules are learned to predict it. [Achterberg, Koch and Martin 2005](https://doi.org/10.1016/j.orl.2004.04.002) · [Khalil et al. 2016](https://doi.org/10.1609/aaai.v30i1.10080)

Before the first full run we fixed two hypotheses in commit `910d2cbb249a839cc4cc6a7064b0abf2712dc824`.

- **H1.** A greedy oracle needs fewer anchors than the fractionality rule of step 09 on at least four boards of six.
- **H2.** Some blind feature reaches a mean Spearman \(\rho\ge0.5\) on the hold-out sample and beats fractionality there.

### Method

- **Boards and split.** We used the six boards of step 12. The training sample was Tdoku 1106 no. 1, `top95` no. 4 and no. 5. The hold-out sample was `top95` no. 7, 8 and 9. The starting states were the same as in step 12.
- **Measuring the effect.** In state \(S\) we solved the LP that maximises the total weight of wrong candidates \(W(S)\). Then we added every unchosen anchor \(a\) separately and measured two quantities.
  - **Diagnostic effect** is \(W(S)-W(S\cup\{a\})\). It uses the reference solution.
  - **Blind move effect** is the smallest \(\ell_1\) distance by which the current LP point \(x_S\) must move to stay feasible in the extended model. This quantity does not use the reference solution, but \(x_S\) itself comes here from the objective of the reference. So it is fully blind only after the algorithm has found the solution itself.
- **Selection rules.** All three rules added one anchor per round, with an upper limit of 32 anchors. We stopped when \(W\le10^{-8}\) and confirmed the certificate with an exact dual, using the checker `verify_and_select` of step 12.
  - **Greedy oracle** chose the anchor with the largest diagnostic effect. Ties were decided by the move effect, then by the priority of step 09 and finally by the smaller index. The oracle is not a true lower bound, because a greedy choice need not be optimal.
  - **`fractionality`** used the priority of step 09. We checked on board `top95` no. 4 that it gives the same anchor sequence and the same wrong-candidate weights as the original `adaptive(batch=1)`.
  - **Chosen feature** was the feature with the highest mean \(\rho\) on the training sample.
- **Features.** Every feature was computed only from the point \(x_S\), the reduced costs of the LP and the candidate graph:
  - fractionality and \(x_a\);
  - capacity violation;
  - local deficit \(\sum_G\max(0,x_a-\sum_{b}\min(x_a,x_b))\);
  - reduced cost and its absolute value;
  - conflict degree and the number of open compatible candidates;
  - the number of new pair columns;
  - the product of fractionality and the sum of the neighbours' fractionality;
  - the network link of step 12.
- **Evaluation.** In every state visited by the oracle we computed the Spearman \(\rho\) between the feature and the diagnostic effect over all unchosen anchors. States where every anchor had zero effect were left out and counted separately. As a second measure we checked whether one of the anchors with the best effect is among the first eight by the feature.

### Results

| Board | Sample | Oracle | `fractionality` | Chosen feature | Equations of the oracle certificate |
| --- | --- | ---: | ---: | ---: | ---: |
| Tdoku 1106 no. 1 | training | **6** | 31 | 22 | 696 |
| `top95` no. 4 | training | **1** | 5 | 2 | 111 |
| `top95` no. 5 | training | 1 | 1 | 1 | 140 |
| `top95` no. 7 | hold-out | **1** | 4 | 3 | 159 |
| `top95` no. 8 | hold-out | **1** | 2 | 4 | 168 |
| `top95` no. 9 | hold-out | **1** | 4 | 4 | 161 |
| **Total, training / hold-out** | | **8 / 3** | 37 / 10 | 25 / 11 | |

All 18 runs reached the correct solution and an exactly checked uniqueness certificate. No run was stopped by the 32-anchor limit.

- **One anchor suffices.** On all five `top95` boards there is a single anchor that takes the weight of wrong candidates straight to zero. Among 104–223 unchosen anchors there were 13, 4, 2, 12 and 2 such anchors. 22–40 anchors had a positive effect, and the effect of the rest was zero.
- **Tdoku no. 1.** In the first two states the single effect of all 212 and 211 anchors was zero. The move effect was zero in these states too, so the choice of these two anchors was decided by a fractionality tie. After that the number of anchors with a positive effect grew steadily: 4, 18, 43 and 67. In the sixth state 58 anchors of 207 took the weight to zero. The oracle model had 1,191 pair columns, or 5.6% of the 21,318 of the full model. The final certificate had 696 equations, smaller than the earlier 1,326 (step 09) and 1,079 (step 10).
- **Feature correlation.** There were 6 usable states in the training sample and 3 in the hold-out sample. The training sample also had two states where every anchor had zero effect. The product of fractionality and the neighbours' fractionality was chosen. Its mean \(\rho\) was 0.423 in the training sample and 0.554 in the hold-out sample. Fractionality had 0.410 and 0.540. The correlation of the reduced cost and of the conflict degree was negative or zero. Capacity violation occurred in no state. The \(\rho\) of the local deficit was below 0.08.
- **The blind move effect followed the diagnostic effect strongly.** The mean \(\rho\) was 0.843 in the training sample and 0.936 in the hold-out sample.
- **Best anchor among the first eight.** Among the first eight by fractionality there was one of the best anchors in four states of six in the training sample and in all three states in the hold-out sample.
- **Time.** The oracle made two LPs for every unchosen anchor. On Tdoku no. 1 this took 43 s, and the fractionality rule, which needed 31 rounds with larger models, 41 s. On the other boards the oracle took 0.7–11.7 s.

The rerun gave identical JSON apart from the timings. The full run took about 100 seconds. [Experiment report with all states, anchor effects and features](results/step13/lp_anchor_lookahead_results.json)

### Interpretation

**H1 was confirmed.** The oracle needed fewer anchors on five boards of six, and the sixth was a tie. In total the oracle needed 11 anchors and the fractionality rule 47. So there is a lot of room for improvement in the choice of anchors. On Tdoku no. 1 six well-chosen anchors sufficed, while the workflow of step 09 used 24 and the one-anchor fractionality rule 31. The result also explains the pattern of step 12: the block of eight already contained some anchor that solves on its own, which is why the `top95` boards were solved with eight anchors.

**H2 was met formally but not in substance.** The hold-out \(\rho\) of the chosen feature, 0.554, beat the threshold 0.5 and the 0.540 of fractionality by only 0.014. The evaluation had only three hold-out states. In the closed loop the chosen feature needed 11 anchors on the hold-out sample and the fractionality rule 10. None of the static features checked came close to the oracle.

The strongest predictor was the blind move effect. That is not a cheap feature but itself a look-ahead LP. The move effect followed the diagnostic effect almost as well, but it did not work in the two Tdoku states where the single effect of every anchor was zero. Beyond that one needs either a measurement of the effect of anchor pairs or some other signal.

Scope: six boards, of which the five `top95` boards were easier according to earlier steps, and only one seed. The oracle had 11 states in total, 3 of them in the hold-out sample. The correlations describe the states of the oracle trajectory, not arbitrary states.

### Decisions

Anchor selection is still a worthwhile research direction, because the gap between the greedy oracle and the current rule was about fourfold. Static features remain weak, however, so we do not develop them further for now. Next we test a blind look-ahead choice. It measures the move effect of every candidate from the point of the scouting objective, without using the reference solution even before the solution is found. We compare it with the oracle and the fractionality rule.

### Open questions

- Does a choice based on a fully blind move effect keep the oracle's success in the scouting phase as well? How large is the cost of the look-ahead LPs compared with the anchors saved?
- How can the symmetry of the two zero-effect states of Tdoku no. 1 be broken? Possible solutions are measuring the effect of anchor pairs or using a second objective.
- Does a cheaper limited look-ahead help? For example, the look-ahead LP could run only for the first 16 candidates by fractionality, because the best anchor was among the first eight in seven states of nine.
- Does the result repeat on harder boards where the conditional LPs stopped in step 08, and on a 16 × 16 board?

### Reproducibility

- **The pre-registered experiment code** is in commit `910d2cbb249a839cc4cc6a7064b0abf2712dc824`. The results are in commit `e3831ff502a285d723c73831d980c2dabf8b9bf9`. The source boards come from steps 08 and 12.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS from the folder `.deps`. [Dependencies](requirements.txt)
- **Seeds and limits** No new randomness was used. Every rule adds one anchor per round, the anchor limit is 32 and the time limit of one LP 15 seconds. Ties are resolved deterministically.
- **Artifacts** [Experiment code](sudoku_lp/lp_anchor_lookahead_experiment.py) · [Experiment report](results/step13/lp_anchor_lookahead_results.json)

```powershell
python -m pip install -r requirements.txt
python lp_anchor_lookahead_experiment.py --output lp_anchor_lookahead_results.json
python lp_anchor_lookahead_experiment.py --only norvig_top95:4 --output smoke.json
```

## 2026-11-28 · 14 · Fully blind look-ahead anchor choice

### Hypothesis

In step 13 the greedy oracle needed 11 anchors in total on six boards, and the fractionality rule 47. The oracle used the reference solution. The blind move effect followed the oracle's effect strongly, with a mean \(\rho\) of 0.84–0.94. We checked whether the same advantage survives in a fully blind choice. It uses only the move effect in the scouting phase and, after the solution has been found, the drop in the weight of wrong candidates measured against the solution the algorithm found itself.

Before the first full run we fixed three hypotheses in commit `61001482972b913759e941f8f8828830045eda9b`.

- **H1.** Summed over five seeds, `lookahead` needs fewer anchors than `fractionality` on at least four boards of six.
- **H2.** `lookahead` needs on average over the seeds at most 22 anchors in total, that is at most twice the total of the step 13 oracle.
- **H3.** `lookahead_top16` needs in total at most 1.25 times as many anchors as `lookahead`.

As an exploratory part we took Norvig `hardest` no. 2 and 6 and Tdoku 1106 no. 2. Their degree-2 question remained open in steps 08 and 11 because of time limits.

### Method

- **Selection rules.** Every rule added one anchor per round, with an upper limit of 32 anchors. The scouting objective was the same as in the function `adaptive()`, with seeds 0–4.
  - **`fractionality`** used the priority of step 09.
  - **`lookahead`** evaluated every unchosen anchor in every round. In the scouting phase the effect was the smallest \(\ell_1\) move that the current scouting point needs to stay feasible in the extended model. When the LP point became integral, the drop of the wrong-candidate weight was measured against the solution just found, with the move effect as the tie-break. When the effect of every anchor was zero, the priority of step 09 decided.
  - **`lookahead_top16`** did the same only among the first 16 anchors by the priority of step 09.
- **The reference solution** was only for the final check. The script stops with an error if the solution found differs from the reference. `verify_and_select` checked the exact dual.
- **Exploratory part.** The three hard boards started from the state of step 08 after the proved conditional eliminations. We used only seed 0.
- **Exporting certificates after the experiment.** The experiment script stored that a certificate existed, but not the dual multipliers. A separate script rebuilt the final model of every hard board from the logged anchors and solved the uniqueness LP. Then it rationalised the dual. If that did not work, the script used the \(\ell_1\) dual recovery of step 10. We checked every certificate with exact fractions. The export was not a pre-registered part.

### Results

| Board | `fractionality`, seeds 0–4 | `lookahead` | `lookahead_top16` |
| --- | --- | --- | --- |
| Tdoku 1106 no. 1 | 32✗, 32✗, 32✗, 32✗, 32✗ | 9, 8, 8, 8, 10 | 13, 8, 17, 15, 11 |
| `top95` no. 4 | 6, 5, 5, 5, 4 | 1, 1, 1, 1, 1 | 1, 1, 1, 1, 1 |
| `top95` no. 5 | 2, 3, 1, 1, 1 | 1, 1, 1, 1, 1 | 1, 2, 1, 1, 1 |
| `top95` no. 7 | 4, 3, 6, 14, 13 | 1, 1, 1, 1, 1 | 1, 1, 1, 1, 3 |
| `top95` no. 8 | 2, 2, 2, 2, 20 | 1, 1, 1, 1, 1 | 1, 1, 1, 1, 2 |
| `top95` no. 9 | 27, 4, 7, 8, 18 | 1, 1, 1, 1, 1 | 1, 1, 1, 2, 4 |
| **Mean total over the seeds** | **≥ 65.0** | **13.6** | **19.4** |
| LP solves in total | 380 | 13,823 | 1,741 |
| Wall-clock time in total | 98.9 s | 224.7 s | 65.1 s |

✗ marks a run that reached the 32-anchor limit without finding the solution. The `fractionality` total is therefore a lower bound.

- **Main sample.** `lookahead` and `lookahead_top16` found the solution and an exact certificate in all 30 runs. `fractionality` found them in 25 runs of 30. On Tdoku no. 1 it found the solution with no seed.
- **Comparison with the oracle.** On all five `top95` boards `lookahead` found the solution with one anchor for all five seeds, as did the oracle of step 13. On Tdoku no. 1 it needed 8–10 anchors, the oracle 6.
- **Flat rounds.** On Tdoku no. 1, 18 of the 43 rounds of `lookahead` were rounds where every anchor had zero effect.
- **Certificate size.** The Tdoku no. 1 certificates had 581–823 equations and 1,582–1,971 created pair columns. The full model has 21,318 pair columns.
- **The one-anchor fractionality sequence.** In the seed 0 run on `top95` no. 4, `fractionality` chose two candidates of the same cell in a row, `r1c7=5` and `r1c7=6`, and then likewise `r1c9` and `r2c1`. In the block of eight of step 12, Tdoku no. 1 was solved with seed 0 using 24 anchors. Here it was not solved with any seed with 32 anchors.

| Exploratory hard boards, seed 0 | `fractionality` | `lookahead` | `lookahead_top16` | `lookahead` pair columns / full model |
| --- | --- | --- | --- | --- |
| Norvig `hardest` no. 2 | 32✗ | 16, certificate recovered separately | 32✗ | 2,897 / 18,710 (15.5%) |
| Norvig `hardest` no. 6 | 32✗ | **15, exact certificate** | 32✗ | 2,860 / 20,468 (14.0%) |
| Tdoku 1106 no. 2 | 32✗ | **13, exact certificate** | 32✗ | 2,848 / 26,352 (10.8%) |

- **Hard boards.** The full `lookahead` found the correct solution on all three boards with 13–16 anchors. Every run took 116–195 s and made about 3,000 LPs. `fractionality` and `lookahead_top16` found no solution with 32 anchors in any run.
- **Exported certificates.** The rationalised HiGHS duals of Norvig no. 6 and Tdoku no. 2 were exact, with 1,473 and 1,239 non-zero multipliers. For Norvig no. 2 the weight of wrong candidates stayed zero, but with all three denominator limits 94–187 dual column conditions were violated. The \(\ell_1\) recovery of step 10 found, on a support of 1,572 rows, an exact certificate with 1,436 multipliers and no violated conditions. The export took three seconds. [Certificates and diagnostics](results/step14/lp_blind_lookahead_proofs.json)

[Main sample report](results/step14/lp_blind_lookahead_main.json) · [Exploratory part report](results/step14/lp_blind_lookahead_exploratory.json)

### Interpretation

**H1 and H2 were confirmed, H3 was rejected.** The fully blind look-ahead choice was better on all six boards. It needed 13.6 anchors on average, 1.24 times the 11 anchors of the step 13 oracle. The limited variant needed 1.43 times as many anchors as the full `lookahead`, which exceeds the threshold of 1.25. On the other hand it made 7.9 times fewer LPs and was the fastest on the main sample.

**The exploratory part answered the open question of step 08.** All three hard boards now have an exact certificate that the projection of the anchor submodel of the degree-2 Sherali–Adams relaxation is only the correct solution. Every point of the full model satisfies the equations of the submodel, as described in step 09. So the projection of the full model is unique from these starting states too. The starting state came from the conditional eliminations proved in step 08, which also hold in the degree-2 model. After this step there is no known case among the 9 × 9 boards we tested where the degree-2 model keeps a fractional point. The certificate of Norvig no. 2 was obtained after the pre-registered run by a separate dual recovery, so it is a certificate, not the fulfilment of a pre-registered criterion.

On the hard boards the preselection of 16 anchors by fractionality did not help. The useful anchors were not fractional at the scouting point there. A cheaper predictor must therefore find anchors outside the fractional core as well.

Scope: the main sample had six boards with five seeds, the hard part three boards with one seed. Times are single runs on one Windows machine, and the number of LPs depends on the board size. The runs of the main sample and of the hard part were not repeated. The hard certificates were rebuilt deterministically from the logged anchors. The check used the same model-building code; there is no independent standard-library checker for these certificates yet.

### Decisions

We make `lookahead` the main selection rule of the adaptive method. `fractionality` and `lookahead_top16` remain comparisons. The degree-2 question of the three hard boards is considered closed with exact certificates. The next cost bottleneck is the number of look-ahead LPs, about 1,800 per run on Tdoku no. 1 and about 3,000 on the hard boards. We reduce it with warm starts or a more precise preselection, not with a fractionality preselection.

### Open questions

- Can the independent checker of step 10 be extended so that it also checks the certificates of the three hard boards starting from the original givens?
- Can the look-ahead LPs be sped up by reusing the simplex basis? Every trial model differs from the current one only by the rows of one anchor.
- Which preselection finds on the hard boards the useful anchors that are not fractional at the scouting point?
- Does the blind look-ahead choice reach a certificate on a 16 × 16 board in reasonable time?
- Is there any unique 9 × 9 board whose degree-2 relaxation keeps a fractional point?

### Reproducibility

- **The pre-registered experiment code** is in commit `61001482972b913759e941f8f8828830045eda9b`. The results, the export script and the certificates are in commit `f115ce56aa0e726067098f9e5fc1907d2a1f0fca`.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS from the folder `.deps`. [Dependencies](requirements.txt)
- **Seeds and limits** Seeds 0–4 in the main sample, seed 0 in the exploratory part. One-anchor rounds, an upper limit of 32 anchors, a time limit of 15 s per LP and 60 s for the uniqueness LP of the export. The full run of the main sample took about 11 minutes and the exploratory part about 26 minutes.
- **Artifacts** [Experiment code](experiments/lp_blind_lookahead_experiment.py) · [Certificate export](experiments/export_blind_lookahead_proofs.py) · [Dual recovery](sudoku_lp/diagnose_adaptive_duals.py)

```powershell
python -m pip install -r requirements.txt
python lp_blind_lookahead_experiment.py main --output lp_blind_lookahead_main.json
python lp_blind_lookahead_experiment.py exploratory --output lp_blind_lookahead_exploratory.json
python export_blind_lookahead_proofs.py --output lp_blind_lookahead_proofs.json
```

## 2026-11-28 · 15 · Independent check of the certificates of the hard boards

### Hypothesis

The certificates of the three hard boards of step 14 also hold when checked by a standard-library checker that is independent of the project's experiment code. The checker must rebuild the Sudoku equations itself and check the whole chain starting from the givens. In addition the checker must reject certificates that have been changed in one place. Otherwise a positive result would say nothing. This step addresses the first open question of step 14.

### Method

- **Export.** We generalised the export code of step 10 into a function that takes a source report, a list of anchors, a solution and a dual. Without an extra option the code creates the old Tdoku 1106 no. 1 package. With the option `--lookahead` it creates packages in the same format from the certificate file `lp_blind_lookahead_proofs.json` of step 14. The export recomputes the dual certificate of strong propagation and the certificates of the conditional eliminations. Then it checks that the resulting domains match the archived domains of step 08.
- **Check.** The packages were checked by the checker `verify_adaptive_certificate.py` of step 10. The checker needed no changes, because it reads the file name from its argument. The checker runs with `python -I -S` and uses only the Python standard library. It builds the cell, row, column and box equations itself. Then it checks with exact fractions the propagation dual, the strict upper bound of every conditional elimination, every coefficient of the final matrix, the feasibility of the integer solution and its pair products, and the dual inequalities together with the zero objective value.
- **Negative controls.** The script `check_verifier_tamper.py` copies every package into a temporary folder and changes one place in the copy. There are seven changes:
  1. increasing one dual multiplier by 1/1000;
  2. removing one dual row;
  3. swapping the digits of two open cells;
  4. zeroing the objective coefficient of one wrong candidate;
  5. changing the propagation dual;
  6. removing one multiplier of a conditional certificate;
  7. flipping the sign of the matrix coefficient of one pair column.

  The unchanged copy must pass the check and every changed copy must be rejected.

### Results

| Package | Equations × columns | Propagation eliminations | Conditional eliminations | Check | Changed copies rejected |
| --- | ---: | ---: | ---: | --- | ---: |
| Tdoku 1106 no. 1, step 10 | 5,704 × 4,795 | 290 | 28 | passed | 7 / 7 |
| Norvig `hardest` no. 2 | 3,744 × 3,096 | 316 | 5 | passed | 7 / 7 |
| Norvig `hardest` no. 6 | 3,588 × 3,068 | 305 | 8 | passed | 7 / 7 |
| Tdoku 1106 no. 2 | 3,196 × 3,084 | 288 | 6 | passed | 7 / 7 |

- **The old package did not change.** The generalised export recreated the Tdoku 1106 no. 1 package byte for byte.
- **The numbers of conditional eliminations** 5, 8 and 6 match the table of step 08.
- **The reasons for rejection** matched the changes. For a changed dual the reason was a violated column inequality. For a changed solution the solution was not valid: either a digit was not in the allowed domain or the board was not a valid Sudoku. For a changed objective vector and matrix they did not match what is computed from the Sudoku equations. For changed preprocessing the reason was a failure of the propagation or conditional certificate.
- **Time.** The export of all three hard packages took about 6 seconds. All 32 checker runs (4 packages × 8 copies) took a few seconds in total.

[Package description](docs/ADAPTIVE_CERTIFICATE.md) · [Norvig no. 2](certificates/lookahead_norvig_hardest_2_certificate.json) · [Norvig no. 6](certificates/lookahead_norvig_hardest_6_certificate.json) · [Tdoku no. 2](certificates/lookahead_tdoku_1106_2_certificate.json)

### Interpretation

**The hypothesis was confirmed.** The degree-2 uniqueness certificates of the three hard boards also hold against independently built equations, and the whole preprocessing chain is checked starting from the givens. So the conclusion of step 14 no longer depends on the model construction of the experiment code or on the numerical accuracy of the LP solver. The negative controls show that the checker detects at least one change in every part of a certificate.

The checker checks the arithmetic of the certificates. Two mathematical steps are still proved in the log, not in the check code. The first is the argument of step 06: if the upper bound of a candidate in the ordinary LP is below 1, the pair model forces that candidate to zero. The second is the argument of step 09: the zero optimum of a submodel also holds in the full model. Seven changes are a sample, not an exhaustive test of every possible failure.

### Decisions

The degree-2 result of the three hard boards of step 14 is now independently checked. From now on we export every new exact certificate in the same format and check it with the standard-library checker. The negative controls remain a reusable test for every change of the checker.

### Open questions

- Should the checker itself also check the mathematical steps of steps 06 and 09? This could be done, for example, with a formal proof.
- The remaining open questions of step 14 stay valid: speeding up the look-ahead LPs, a better preselection, the 16 × 16 board and a possible fractional counterexample to the degree-2 model.

### Reproducibility

- **Commit** `21398d4c9515fa6ef2368d675c18e6b9038e783f`. The certificates come from commit `f115ce56aa0e726067098f9e5fc1907d2a1f0fca` of step 14.
- **Environment** The export used Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS from the folder `.deps`. The checker and the negative controls use only the Python 3.12 standard library with `python -I -S`.
- **Seeds** No randomness was used.
- **Artifacts** [Export code](sudoku_lp/export_adaptive_certificate.py) · [Checker](verifier/verify_adaptive_certificate.py) · [Negative controls](verifier/check_verifier_tamper.py)

```powershell
python export_adaptive_certificate.py
python export_adaptive_certificate.py --lookahead
python -I -S verify_adaptive_certificate.py lookahead_norvig_hardest_2_certificate.json
python -I -S verify_adaptive_certificate.py lookahead_norvig_hardest_6_certificate.json
python -I -S verify_adaptive_certificate.py lookahead_tdoku_1106_2_certificate.json
python -I -S check_verifier_tamper.py
```

## 2026-11-28 · 16 · Counterexample search on 50 hard forum puzzles

### Hypothesis

After step 14 there was no case among the 9 × 9 boards we tested where the degree-2 Sherali–Adams relaxation keeps a fractional point. But there were few hard cases. We checked whether the degree-2 relaxation also decides randomly chosen puzzles among the hardest known ones without search. If not, we wanted to find a board where the blind `lookahead` stalls. Such a board is a counterexample candidate.

Pre-registered hypothesis **H1**: every board of the sample ends in the class `propagation`, `conditioning` or `lookahead_proof`.

### Method

- **Data.** We used the file `data.zip` of commit `af426180dc53aef89b82868e7b3fdfcf42165654` of the Tdoku repository. Its SHA-256 is `9be0601c721ac4e702e3fe097576f025fcb99b216aabfe9dbea37cac43e6bc4f` and its size 73,172,132 bytes. We downloaded the file with the user's permission into a separate folder outside the project. The zip file was not unpacked: Python's `zipfile` read only the file `data/puzzles6_forum_hardest_1106`, whose SHA-256 is `45d0afc5892d6797621d7c00f518df8f1483eceb921416984b8687e16128eb06`. The file has 375 puzzles. The first three matched the local file of step 08 and were left out of the sample. [Tdoku test collections](https://github.com/t-dillon/tdoku/blob/master/benchmarks/README.md)
- **Sample.** `Random(20261128).sample` chose 50 puzzles among numbers 4–375. The sample is in the file `tdoku_forum_1106_sample50.txt`, and it was drawn before any board was run.
- **Workflow per board.**
  1. Uniqueness check by exhaustive search, only as a final check.
  2. The strong propagation of step 04.
  3. The conditional LPs of step 06.
  4. If cells remained open, the blind `lookahead` of step 14 with scouting seed 0 and up to 48 anchors.
  5. If no exact dual was obtained, the \(\ell_1\) recovery of step 10.
- **Outcome classes.** `propagation`, `conditioning`, `lookahead_proof`, `lookahead_no_dual` and `unresolved`. Only stalled boards are counterexample candidates; they get a separate follow-up check and are not counted as counterexamples.
- **Check before the run.** The pre-registration commit was `f8e00b85d4905e0451b58309aef413f05396f8e5`. A trial run on Tdoku no. 2 of step 14, which is not in the sample, repeated exactly the same result: 13 anchors, 2,848 pairs and 1,239 support rows.
- **Amendment 1** is in commit `ca566ede3c72aab9506a36259bc9c29e7565a4d7`. The first run was sequential and stayed on the first board (no. 11) for 43 minutes without any stored result. We stopped it and recorded the amendment before seeing any result. The changes were:
  - 14 single-threaded parallel workers;
  - a progress log after every round;
  - a time budget of 1,200 seconds per board;
  - a new class `unresolved_budget`, which counts against H1 but not as a counterexample.

  Before the run we checked that the defaults of `run()` give the result of step 14 unchanged, and that a 20-second budget stops Tdoku no. 2 correctly.
- **Certificates.** Every `lookahead_proof` was packaged in the format of step 15 and checked with the standard-library checker. We also ran the negative controls of step 15 on the packages.

### Results

| Class | Boards | Note |
| --- | ---: | --- |
| `propagation` | 0 | 54–60 cells remained open after strong propagation |
| `conditioning` | 5 | The boards were solved by the conditional LPs in 3–8 seconds |
| `lookahead_proof` | **15** | 8–20 anchors, median 13; time 75–931 s, median 220 s; 1,775–4,812 LPs |
| `lookahead_no_dual` | 0 | |
| `unresolved` | 0 | No board reached the 48-anchor limit or ended with a positive weight on wrong candidates |
| `unresolved_budget` | 30 | All were still in the scouting phase with 17–22 anchors; no solution had been found |

- **Certificates.** The HiGHS dual of all 15 certificates rationalised directly, and no \(\ell_1\) recovery was needed. The certificates had 472–1,617 support rows. All 15 packages passed the standard-library check. Of 105 changed copies, 104 were rejected. One board (no. 174) had no conditional eliminations, so the test that changes a conditional certificate did not apply to it. The unchanged copies passed the check. The four earlier packages of steps 10 and 15 also passed again.
- **The conditional LPs** helped little. Of the 45 boards that remained open, 15 got no conditional elimination, and the median number of eliminations was 1.
- **Board size.** The boards that ran out of budget had 223–255 open candidates, and the boards with a certificate 200–253. The two groups did not differ in the number of open cells.
- **Time.** The two longest certificate runs took 927 and 931 seconds. On the boards that ran out of budget one round finally took about a minute, because every round evaluated about 230 anchors with a growing model. The whole parallel run took about 60 minutes.

[Board results with anchors, domains and duals](results/step16/lp_forum_sweep.jsonl) · [Progress log](results/step16/lp_forum_sweep_progress.log) · [Sample](data/tdoku_forum_1106_sample50.txt)

### Interpretation

**H1 was not confirmed in its pre-registered form**, because 30 boards of 50 ran out of time budget. On the other hand **no counterexample was found**. No board reached the anchor limit or stalled with a positive weight on wrong candidates. All 30 budget boards were interrupted in the middle of the scouting phase. This shows a limit of computational cost, not a fractional point. The boards that reached a certificate needed up to 931 seconds, so the 20-minute budget was an agreed time limit, not a natural limit of the method.

There are now 15 new exactly checked degree-2 uniqueness certificates for hard forum boards. An independent checker supports them. Together with steps 08–15, no fractional point of the degree-2 relaxation has yet been found on any unique 9 × 9 board we studied. But this random sample does not tell whether the 30 budget boards are solved. The result does not directly concern the other 325 forum puzzles.

The main bottleneck is the price of the look-ahead choice. Every round solves about 230 LPs, and their size grows with the number of anchors.

### Decisions

We do not reclassify the sample or the results. The 30 budget boards are the list for a follow-up check. Before the follow-up we speed up the look-ahead choice (step 17), using warm starts and/or parallel trial LPs within a round. In the follow-up we run these 30 boards again with a much larger budget and record the criteria before the run.

### Open questions

- Are the 30 budget boards solved with a longer budget? Does any of them stall at the anchor limit, which would make it a real counterexample candidate?
- How much do simplex warm starts and parallelism within a round speed up the 230 trial LPs of one round?
- Why do the conditional LPs help so little on these boards, when they usually solved the Norvig `top95` boards of step 08?

### Reproducibility

- **Commits**
  - `f8e00b85d4905e0451b58309aef413f05396f8e5`: pre-registration and sample;
  - `ca566ede3c72aab9506a36259bc9c29e7565a4d7`: amendment 1;
  - `864be728eb13e973fc779426faba7441a1b4cd4b`: results, progress log and a fix of the checker's negative tests.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS from the folder `.deps`. The machine was an Intel i7-13700K (16 cores), with 14 workers in use. The checker needs only the standard library. Times depend on the machine and the load, so the number of budget boards may differ in another environment.
- **Seeds** Sample seed 20261128 and scouting seed 0.
- **Data** `data.zip` is not in Git. Its URL and hashes are above, and the script checks the hashes before drawing the sample. The certificate packages (about 4.7 MiB) are in the folder `certificates_forum_sample/` outside Git, and they are recreated from the JSONL file with the command `package`.
- **Artifacts** [Experiment code](experiments/lp_forum_sweep.py) · [Checker](verifier/verify_adaptive_certificate.py) · [Negative controls](verifier/check_verifier_tamper.py)

```powershell
python -m pip install -r requirements.txt
python lp_forum_sweep.py sample <path>\data.zip
python lp_forum_sweep.py run
python lp_forum_sweep.py package
python -I -S check_verifier_tamper.py certificates_forum_sample\forum1106_19_certificate.json
```

## 2026-11-28 · 17 · Warm-started look-ahead LPs

### Hypothesis

In step 16, 30 boards of 50 ran out of time budget. The main cost is the trial LPs of the blind look-ahead choice: about 230 LPs per round, all solved from scratch. Every trial model differs from the current model only by the rows of one anchor and the new pair columns. We checked whether reusing the optimal simplex basis between trial LPs speeds up the choice without changing the anchors chosen.

Before the full run we fixed two hypotheses in commit `dda37f072cc8221c82a48393b05accf517b7cc4e`.

- **H1.** The warm choice gives the same anchor sequence and result as the archived runs of step 14. The check covers the 30 runs of the main sample and the three hard boards.
- **H2.** On the three hard boards the total wall-clock time of the cold choice is at least twice that of the warm choice. Both are run again in the same process, alternating board by board.

### Method

- **Implementation.** [`lp_lookahead_warm.py`](experiments/lp_lookahead_warm.py) loads two models into HiGHS at the start of every round, each once.
  - The move model solves \(\min\sum(p+q)\) subject to \(x-p+q=x_S\).
  - After the solution has been found, the model of the wrong-candidate weight is added.

  Every trial adds the rows of one anchor and the new pair columns, solves with dual simplex from the stored optimal basis, deletes the added rows and columns and restores the basis. The settings were `presolve=off`, single-threaded simplex and HiGHS `highspy` 1.16.0. [HiGHS guide on modifying the model and the basis](https://github.com/ERGO-Code/HiGHS/blob/master/docs/src/guide/further.md)
- **Interface.** `run(..., warm=True)` uses the warm version. With the default `warm=False`, `run()` gave the result of step 14 unchanged. The check was made on `top95` no. 4 with seed 0 before the pre-registration.
- **Pre-check.** In the state of Tdoku 1106 no. 2 with four anchors we compared the warm and cold value of every seventh candidate. The largest difference was \(7\times10^{-15}\), and the warm version was about four times faster.
- **First attempt and fix.** The first full run went through the main sample but stopped on the first hard board with the error `Time limit reached`. HiGHS measures `time_limit` against the cumulative run time of one `Highs` object. Once the trial LPs of one round had used 15 seconds in total, every further trial stopped. The fix in commit `ac10c1ade313e75450b169584b6131f84d041ce8` moves the time limit forward before every solve, so that it applies to every solve separately again. Then we ran the whole experiment again. [Log of the first attempt](results/step17/lp_warm_benchmark_attempt1.log)

### Results

| Board | Runs | Same anchor sequence | Warm time | Comparison time | Speed-up |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tdoku 1106 no. 1 | 5 | 5 / 5 | 104.9 s | 197.5 s, from the archive | 1.88× |
| `top95` no. 4, 5, 7, 8, 9 | 25 | 25 / 25 | 13.5 s | 27.2 s, from the archive | 2.0× |
| Norvig `hardest` no. 2 | 1 | yes | 184.4 s | 290.6 s, rerun | 1.58× |
| Norvig `hardest` no. 6 | 1 | yes | 127.0 s | 173.6 s, rerun | 1.37× |
| Tdoku 1106 no. 2 | 1 | yes | 83.0 s | 207.3 s, rerun | 2.50× |
| **Hard boards in total** | 3 | 3 / 3 | **394.4 s** | **671.5 s** | **1.70×** |

- **H1.** All 33 warm runs gave the same anchor sequence, the same existence of a certificate and the same moment of finding the solution as the archive of step 14. The three cold reruns also matched the archive.
- **Number of LPs.** The warm version solved one or two extra LPs at the start of every round to load the base models. For Norvig no. 2, for example, there were 3,098 in total, against 3,082 for the cold version.
- **Comparability of times.** The cold reruns were slower than those of step 14, 291 s vs 195 s for Norvig no. 2. The speed-up of the main sample is computed against the archived times of step 14 and is therefore less certain than the ratio of the hard boards measured in the same process.

[Experiment report](results/step17/lp_warm_benchmark.json) · [Progress log](results/step17/lp_warm_benchmark_progress.log)

### Interpretation

**H1 was confirmed.** The warm start does not change the choice and is therefore a correct replacement for the cold version. **H2 was rejected.** The total speed-up on the hard boards was 1.70×, below the pre-registered threshold of 2×. The speed-up varied from 1.37× to 2.50× by board. It was larger in early states, about 4× in the pre-check. In late rounds one anchor adds hundreds of rows, after which dual simplex needs many iterations. In addition, adding, deleting and restoring the basis take part of the gain. Which of these parts dominates remains unprofiled.

Practical effect: a 1.7-fold speed-up alone is not enough for the budget boards of step 16 to be solved in 20 minutes. Their scouting was interrupted at 17–22 anchors, and the boards that reached a certificate needed up to 20 anchors.

### Decisions

From now on we use `warm=True` by default, because the choice is identical and the run faster. The follow-up of step 16 needs a larger budget or another speed-up. The next candidate is parallelism within a round, which shortens the time of one board. The total throughput for 30 boards stays the same because of the number of cores. A second candidate is a cheap prescreen that skips trial LPs whose move effect is certainly zero.

### Open questions

- What part of the time of a warm trial LP goes to simplex iterations and what part to modifying the model?
- Can some anchors be excluded without an LP? In early states more than half of the anchors had zero effect.
- How large a budget is needed for the 30 boards of step 16 to reach a certificate or the anchor limit?

### Reproducibility

- **Commits**
  - `dda37f072cc8221c82a48393b05accf517b7cc4e`: pre-registration and warm implementation;
  - `ac10c1ade313e75450b169584b6131f84d041ce8`: time limit fix;
  - `3e647cd452f4ea2522e2c3e0e91d64dab50137cf`: results and the logs of both attempts.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. [Dependencies](requirements-incremental.txt) The machine was an Intel i7-13700K and the experiment ran alone in one process. Times depend on the machine and the load.
- **Seeds** Scouting seeds 0–4 in the main sample, seed 0 on the hard boards.
- **Artifacts** [Warm implementation](experiments/lp_lookahead_warm.py) · [Experiment code](experiments/lp_warm_benchmark.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_warm_benchmark.py --output lp_warm_benchmark.json
```

## 2026-11-28 · 18 · Profile of the trial LPs and a zero-effect prescreen

### Hypothesis

In step 17 the warm start sped up the choice on the hard boards only 1.70 times. We studied two things. First, where the time of a warm trial LP goes. Second, whether trial LPs whose effect is certainly zero can be skipped with a cheap and correct prescreen without changing the choice.

After an exploratory profile we fixed two hypotheses before the full run in commit `b8c0ae22340f6b6ee9f264cd64c43aad111d3503`.

- **H1.** The option `warm=True, screen=True` gives the same anchor sequence and result as the archived runs of step 14. The check covers the 30 runs of the main sample and the three hard boards.
- **H2.** On the three hard boards the total time of the warm choice without the prescreen is at least 1.5 times that with the prescreen. Both are run again in the same process, alternating.

### Method

- **Profile (exploratory).** From the stored anchor sequences of the three hard boards we took four states of the scouting phase per board: 0, about one third, about two thirds and the last anchor before the end. In every state we measured the time of the warm trial LP of every unchosen anchor in four parts: building the rows, adding to HiGHS, simplex, and deleting with basis restoration. We also counted the simplex iterations. [Profile code](experiments/profile_lookahead_trials.py)
- **Prescreen.** We keep fixed the current LP point \(x_S\) and the values \(y^\*\) of its pair variables. Then we ask whether the product equations of anchor \(a\) can be satisfied using only its new pair columns. This is a small feasibility LP with about 300 rows. If the answer is yes, the point \((x_S,y^\*)\) stays feasible in the extended model. Then the smallest move is zero and the maximum weight of wrong candidates does not decrease either. Such an anchor gets the score \((0,0)\) without a trial LP. If the answer is no, the trial LP decides as before. The feasibility tolerance was \(10^{-9}\).
- **Interface.** The new option is `run(..., warm=True, screen=True)`. With the defaults, `run()` gave the result of step 14 unchanged.

### Results

**Profile.** Time was measured for four states per board.

| Board | Anchors | Simplex | Other parts | Iterations per trial LP | Zero-effect trial LPs | Prescreen hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Norvig `hardest` no. 2 | 0 / 5 / 10 / 15 | 0.3 / 5.9 / 22.7 / 33.4 s | 0.1–0.2 s | 98 / 406 / 850 / 1,386 | 199 / 103 / 44 / 127 | 199 / 77 / 19 / 116 |
| Norvig `hardest` no. 6 | 0 / 5 / 10 / 14 | 0.5 / 3.2 / 11.8 / 18.2 s | 0.2 s | 107 / 269 / 641 / 768 | 208 / 159 / 138 / 161 | 208 / 98 / 49 / 127 |
| Tdoku 1106 no. 2 | 0 / 4 / 8 / 12 | 0.4 / 2.0 / 6.7 / 32.8 s | 0.2–0.3 s | 80 / 109 / 214 / 1,202 | 236 / 232 / 198 / 149 | 236 / 62 / 39 / 117 |

- **Simplex takes almost all the time.** Building the rows, adding them and restoring the basis together took about 0.2–0.3 s per state.
- **The prescreen was correct.** In no state did it mark as zero an anchor whose trial-LP effect was positive after rounding. On the other hand it found 8–100% of the actual zero effects and spent 0.5–1.2 s per state.

**Full experiment.** [Experiment report](results/step18/lp_screen_benchmark.json) · [Progress log](results/step18/lp_screen_benchmark_progress.log)

| Board | Warm | Warm + prescreen | Speed-up | Trial LPs skipped | LPs, warm → with prescreen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Norvig `hardest` no. 2 | 237.5 s | 199.5 s | 1.19× | 1,117 | 3,098 → 1,981 |
| Norvig `hardest` no. 6 | 124.2 s | 123.1 s | 1.01× | 1,529 | 3,047 → 1,518 |
| Tdoku 1106 no. 2 | 105.2 s | 107.7 s | 0.98× | 1,097 | 3,018 → 1,921 |
| **Total** | **466.8 s** | **430.3 s** | **1.08×** | 3,743 | 9,163 → 5,420 |

- **H1.** All 33 runs with the prescreen gave the same anchor sequence and result as the archive of step 14.
- **H2.** The prescreen skipped 36–50% of the trial LPs, but the total speed-up was only 1.08×.
- **Main sample.** On the `top95` boards of the main sample the variant with the prescreen became about twice as slow as the warm run of step 17, 1–2 s → 2–7 s. On Tdoku no. 1 the time was 97.9 s, against 104.9 s in step 17. These comparisons are based on different runs.

### Interpretation

**H1 was confirmed and H2 was rejected.** The prescreen is correct and does not change the choice, but it gave no practical speed-up. The most likely explanation: the zero-effect trial LPs skipped were already cheap. When the current point stays feasible, dual simplex needs few pivots. State 0 of the profile supports this: all 199–236 trial LPs had zero effect and took only 0.3–0.5 s in total. The whole cost is in the trial LPs with positive effect, which need thousands of iterations. We did not store the iterations per trial LP separately, so this explanation remains unconfirmed. On small boards the fixed cost of Python and `linprog` in the prescreen is larger than the price of the LPs saved.

Taking steps 17 and 18 together, neither the warm start nor the zero-effect prescreen reduces the time considerably. The cost of one hard board is set by the trial LPs with positive effect, 40–150 of them in late rounds, and their long simplex runs.

### Decisions

`screen=True` remains optional and is not used by default. `warm=True` stays in use. A further speed-up must reduce either the number of trial LPs with positive effect or their price. Possible directions are:

- choosing several of the best anchors from one look-ahead round, which reduces the number of rounds but may increase the number of anchors;
- solving trial LPs in parallel within a round;
- using upper bounds to stop trial LPs that can no longer beat the best.

### Open questions

- How many iterations go to trial LPs with positive and with zero effect separately? This can be measured with an extension of the profile.
- Do the two or four best anchors of every round keep reaching a certificate, and how much do they reduce the number of rounds?
- The follow-up of the 30 budget boards of step 16 still waits for a faster run or one with a longer budget.

### Reproducibility

- **Commits**
  - `b8c0ae22340f6b6ee9f264cd64c43aad111d3503`: profile, prescreen and pre-registration;
  - `693a948ecd538e349ff97f6177184916566a6299`: results.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. The machine was an Intel i7-13700K and the experiment ran in one process. Times depend on the machine and the load. In step 17 the warm run of Norvig no. 2 took 184 s, here 237 s.
- **Seeds** Scouting seeds 0–4 in the main sample, seed 0 on the hard boards.
- **Artifacts** [Profile code](experiments/profile_lookahead_trials.py) · [Profile](results/step18/lp_lookahead_profile.json) · [Prescreen and warm implementation](experiments/lp_lookahead_warm.py) · [Experiment code](experiments/lp_screen_benchmark.py)

```powershell
python -m pip install -r requirements-incremental.txt
python profile_lookahead_trials.py --output lp_lookahead_profile.json
python lp_screen_benchmark.py --output lp_screen_benchmark.json
```

## 2026-11-28 · 19 · Several look-ahead anchors in one round

### Hypothesis

Steps 17 and 18 showed that the cost of one hard board comes from the trial LPs with positive effect. There are dozens of them in every round, and they are needed for every round. We checked whether adding several of the best anchors in one round reduces the number of rounds and the computational work.

The user pointed out an important nuance: single effects do not necessarily describe the joint effect. Two useful anchors may carry the same information, while two weak ones may be strong together. We therefore measured the joint effect of the chosen anchors after every round with several anchors.

Before the full run we fixed four hypotheses in commit `9e28ceefc350c1701b063be9fc47fdb1ab9567f2`. Samples A and B are described in the method.

- **H1.** Over A+B in total, batch2 needs at most 60% and batch4 at most 40% of the rounds of the baseline.
- **H2.** In sample B, batch4 needs fewer simplex iterations than the baseline.
- **H3.** batch2 and batch4 reach an exact certificate in all 33 A+B runs.
- **H4.** Over A+B in total, adaptive needs fewer rounds than the baseline and fewer anchors than batch4.

Before the pre-registration we made one code check: Tdoku 1106 no. 1, seed 0.

### Method

- **Variants.** All used the warm-started blind `lookahead` and an anchor limit of 48.
  - `baseline` adds the one best anchor per round, as in step 14.
  - `batch2` and `batch4` add the two and the four best.
  - `adaptive` adds up to four of the best anchors whose effect is at least half of the best. If every effect is zero, it adds one.
- **Joint effect.** After every round with several anchors we solved one diagnostic LP. It measured the joint effect of all chosen anchors against the same point: the move in the scouting phase and the drop of the wrong-candidate weight in the uniqueness phase. Classification:
  - **redundant:** the joint effect does not exceed the best single effect;
  - **partial:** the joint effect is larger than the best single effect but below the sum of the single effects;
  - **synergistic:** the joint effect exceeds the sum of the single effects.

  The time of the diagnostics was subtracted from the timings.
- **Samples.**
  - **A:** six main boards, seeds 0–4.
  - **B:** three hard boards, seed 0.
  - **C (exploratory):** the six lowest-numbered budget boards of step 16 (11, 33, 62, 88, 97 and 101), seed 0, budget 1,200 s.

  All 156 jobs ran in 14 single-threaded processes. The main cost measure is the number of simplex iterations. Wall-clock times are measured under load and therefore noisy.
- **The first attempt was aborted.** Under 14-fold load the solve of one warm trial LP exceeded the 15-second time limit inherited from step 14. The code treated this as a critical error and stopped the whole benchmark. Because the results were written to the file only at the end, about 40 minutes of computation were lost. Only four summary lines of sample C remained. The results of samples A and B had not been seen by then. [Log of the first attempt](results/step19/lp_batch_benchmark_attempt1.log)
- **Amendment 1** is in commits `3863127f3d37f5cdd5f2075fc6f8ba3bc72e6026` and `65545236b196d44c42b1deaf84fa258e8f4b891d`:
  - the LP time limit is 120 s;
  - an error of one job is stored as a result and the other jobs continue;
  - every result is written to a JSONL file at once, and the run can resume from there.

  The first amendment commit contained a syntax error: a newline escape sequence became a real newline in the file, and the chain of commands continued despite a failed import check. The second commit fixed it. The hypotheses, variants and samples stayed the same.
- **A limit the amendment missed.** The diagnostic LP of the joint effect used a 15-second limit from another module that the amendment did not cover. Because of it, the batch4 job on board no. 88 of sample C was aborted. It was stored as an error and did not stop the run.

### Results

| A+B, 33 runs | Rounds | Anchors | Simplex iterations | Pair columns | Exact certificate | Time under load |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 112 | 112 | 6.82 M | 21,353 | 32 / 33 | 762 s |
| batch2 | 82 (73%) | 164 | **5.67 M** | 30,605 | **33 / 33** | 795 s |
| batch4 | 67 (60%) | 268 | 5.74 M | 49,113 | 32 / 33 | 1,161 s |
| adaptive | 92 (82%) | 248 | 6.56 M | 44,881 | 32 / 33 | 1,021 s |

| B, 3 hard boards | Rounds | Anchors | Iterations | Exact certificate |
| --- | ---: | ---: | ---: | ---: |
| baseline | 44 | 44 | 4.38 M | 2 / 3 |
| batch2 | 25 | 50 | **3.10 M** | 3 / 3 |
| batch4 | 20 | 80 | 3.47 M | 3 / 3 |
| adaptive | 28 | 80 | 3.75 M | 2 / 3 |

- **Runs without a certificate.** All five A+B runs that ended without a certificate reached the solution, and their wrong-candidate weight went to zero numerically. Only the rationalised dual was missing. These runs were:
  - Norvig `hardest` no. 2 with baseline and adaptive. In step 14 the baseline certificate of the same board was recovered with the \(\ell_1\) method;
  - Tdoku 1106 no. 1 with batch4, seed 1.
- **The `top95` boards of the main sample** were solved in one round by every variant. These 25 rounds cannot decrease.
- **Joint effect in rounds with several anchors.** Only rounds where at least one anchor had a positive effect are counted.

| Variant | Redundant | Partial | Synergistic | All effects zero |
| --- | ---: | ---: | ---: | ---: |
| batch2 | 66 (49%) | 57 (42%) | 12 (9%) | 33 |
| batch4 | 39 (42%) | 47 (51%) | 6 (7%) | 19 |
| adaptive | 51 (53%) | 45 (46%) | 1 (1%) | 0 |

  The adaptive rows also include one exactly additive round.

| C (exploratory), 6 budget boards | Exact certificate | Zero weight, no dual | Budget ran out | Error |
| --- | ---: | ---: | ---: | ---: |
| baseline | 0 | 0 | 6 | 0 |
| batch2 | 0 | 1 (no. 62) | 5 | 0 |
| batch4 | 1 (no. 33) | 0 | 4 | 1 (no. 88, diagnostics) |
| adaptive | 1 (no. 62) | 1 (no. 33) | 4 | 0 |

[Experiment report](results/step19/lp_batch_benchmark.json) · [Results by job](results/step19/lp_batch_benchmark.jsonl) · [Progress log](results/step19/lp_batch_benchmark_progress.log)

### Interpretation

- **H1 was rejected.** The rounds decreased to 73% for batch2 and to 60% for batch4, not to the limits of 60% and 40%. This is partly structural, because the 25 `top95` rounds cannot decrease. Even without them the shares were 66% and 48%.
- **H2 was confirmed.** In sample B batch4 made 21% fewer iterations than the baseline. batch2 made even 29% fewer.
- **H3 held for batch2 and was rejected for batch4**, where one run remained without an exact dual. The same happened to the baseline.
- **H4 held formally.** adaptive needed fewer rounds than the baseline and fewer anchors than batch4, but in iterations it was not better than the baseline.

**The user's nuance was clearly confirmed by the data.** In almost half of the rounds with several anchors the joint effect was not larger than the best single effect: the other anchors added no measurable information. Synergy was rare (1–9%). Simply choosing the four best therefore adds many redundant relations. This enlarges the model (+130% pair columns for batch4), so the price of one iteration grows. Because of this batch4 was not faster as measured under load, although it had fewer iterations.

The best balance was batch2: 17% fewer iterations (29% on the hard boards) and an exact certificate in all A+B runs. The price was a model about 43% larger. In the exploratory part, the multi-anchor variants reached the solution and zero weight on two budget boards (no. 33 and 62), two of which ended with an exact certificate. These two boards are not counterexamples. The baseline reached no solution on any C board in 20 minutes.

Scope: one scouting seed in samples B and C, times measured under 14-fold load, and only six boards in sample C.

### Decisions

- In further experiments we use both the baseline and batch2 as reference.
- batch4 and adaptive are not developed further in their present form.
- The next step follows the user's proposal. First a recording run that stores the scores of all anchors and the iterations of the trial LPs in every round. Then an offline analysis: the temporal stability of the scores, simulation of lazy and multi-stage choice, and cheap proved upper bounds. Only then a new implementation.
- Choosing anchors that complement each other is a new hypothesis. The network features of step 11 are candidates that could be used when building an anchor group.
- Engineering debt. Every LP-based time limit must be unified or tied only to the board budget. Two consecutive aborts came from inherited 15-second limits.

### Open questions

- Are the certificates of the five zero-weight runs without a dual exact with the \(\ell_1\) recovery of step 10? Do numbers 33 and 62 of sample C thereby join the confirmed certificates?
- Can redundancy be predicted in advance, for example from the common conflict neighbours of the anchors or from the structure of the effect?
- Do two anchors chosen to avoid redundancy give a better result than batch2?

### Reproducibility

- **Commits**
  - `9e28ceefc350c1701b063be9fc47fdb1ab9567f2`: pre-registration and implementation;
  - `3863127f3d37f5cdd5f2075fc6f8ba3bc72e6026` and `65545236b196d44c42b1deaf84fa258e8f4b891d`: amendment 1 and the syntax fix;
  - `718d7e1c2c023b5c8dc996226a02773656881369`: results.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. The machine was an Intel i7-13700K, with 14 workers in use.
- **Seeds** Scouting seeds 0–4 in sample A, seed 0 in samples B and C.
- **Artifacts** [Experiment code](experiments/lp_batch_benchmark.py) · [Selection rules](experiments/lp_blind_lookahead_experiment.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_batch_benchmark.py --output lp_batch_benchmark.json
```

## 2026-11-28 · 20 · Temporal stability of anchor scores and evaluation with limited iterations

### Hypothesis

The user proposed that before a new implementation we must understand how much of the information computed now is actually needed for the anchor choice. The two candidate strategies were lazy re-evaluation and two-stage evaluation with limited simplex iterations. Both could be evaluated on the existing choices if all scores of every round are stored. The runs so far stored only the score of the chosen anchor. We therefore made a recording run without changing the algorithm and analysed its results offline.

Before the recording run we fixed three decision rules in commit `42ae82d3f64e34aefa4d49c97928f71693fb34ff`.

- **H1.** Lazy re-evaluation is worth implementing if the median Spearman correlation of consecutive rounds is at least 0.7 and the best anchor of the next round is in the top 20 of the previous round in at least 90% of the rounds.
- **H2.** Two-stage evaluation is worth implementing if ranking by the lower bound after 50 iterations, together with a full solve of the top 10, chooses the anchor with the best effect in at least 90% of the rounds and saves at least 50% of the iterations.
- **H3.** The explanation of step 18 holds if the median number of iterations of zero-effect trial LPs is at most one fifth of that of trial LPs with positive effect.

### Method

- **HiGHS pre-check.** We checked that after an iteration limit `run()` continues with the same basis and reaches the same final value. The intermediate values were monotonically increasing lower bounds, as expected from dual simplex on a minimisation problem.
- **Recording run.** We used the unchanged baseline, that is the blind `lookahead`: one anchor per round, warm start, seed 0 and up to 48 anchors. The boards were the three hard boards and the six boards of sample C of step 19, the latter with a budget of 1,200 seconds. No LP-based time limit was used. For every trial LP of every round we stored the effect, the move, the simplex iterations, and the dual simplex objective value after 10, 50 and 200 cumulative iterations. The nine boards ran in nine parallel processes. Validity condition: the anchor sequences of the hard boards must match step 14.
- **Pre-checks.** A validation run on Tdoku 1106 no. 2 gave the same choice, and no lower-bound violation occurred. We checked the analysis code on Tdoku 1106 no. 1, which is not in the recording sample. We saw its output before fixing the thresholds, but did not change the thresholds.
- **Analysis.** We analysed questions Q1–Q5 and simulations S1–S2 as pre-registered. Rounds where every effect was zero were left out of the ranking statistics and counted separately. The simulations follow the recorded trajectory, so if a strategy chose differently, its next rounds are not observable.

### Results

**Validity.** The anchor sequences of all three hard boards matched step 14. Tdoku no. 2 and Norvig no. 6 reached an exact certificate. Norvig no. 2 reached zero weight without a rationalised dual, as before. The boards of sample C reached 23–26 anchors by the end of the budget. No. 33 found the solution; the others remained in the scouting phase. In total 128 evaluated rounds and 43,217 trial LPs were recorded. There were 67 rounds where every effect was zero.

| Question | Result |
| --- | --- |
| Q1 median correlation of consecutive rounds (114 pairs) | **0.61** |
| Q2 best of the next round among the previous top 10 / top 20 / top 30 | 44% / **54%** / 62% |
| Q3 a zero-effect anchor reaches the top 10 of the next round | 1.9% of the zero-effect anchors |
| Q4 median correlation, early / late rounds | 0.35 / 0.66 |
| Q4 top-20 hit rate, early / late rounds | 44% / 57% |
| Q5 median iterations, zero effect / positive effect | **229 / 1,353** |
| Q5 share of iterations of trial LPs with positive effect | 61%; number of trial LPs 9,398 vs 33,819 with zero effect |

| Simulation | Same anchor | Anchor with the same effect | Iterations saved |
| --- | ---: | ---: | ---: |
| S1 lazy top 10 | 37% | 44% | 93% |
| S1 lazy top 20 | 46% | 54% | 85% |
| S1 lazy top 30 | 53% | 62% | 78% |
| S2 two-stage, top 5 | 16% | 18% | 91% |
| S2 two-stage, top 10 | 20% | **21%** | 88% |

**Additional analysis, not in the pre-registration.** Among the 117 rounds where both the previous and the current round had anchors with positive effect:

- **30 rounds (26%):** the best anchor of the next round had **zero effect** in the previous round;
- **70 rounds:** the best came from the top 30 of the previous round;
- **17 rounds:** the best had a positive effect in the previous round but was outside the top 30.

The median previous-round rank of the best anchor was 14, with quartiles 3 and 58. Of the trial LPs with positive effect, only **6.7%** (of 9,390 trial LPs) had a lower bound above zero after 50 iterations.

[Recorded scores](results/step20/lp_score_record.jsonl) · [Analysis](results/step20/lp_score_stability.json)

### Interpretation

**H1 was rejected.** The effects of the anchors are not stable enough from round to round. The correlation rises in late rounds from 0.35 to 0.66, but the best of the next round is in the previous top 20 in only half of the rounds. A lazy top-k would save a lot of computation but would choose another anchor in half of the rounds. Going by the results of steps 13 and 14, the quality of the choice matters for reaching a certificate.

The most interesting observation is in the additional analysis. In a quarter of the rounds the next best anchor comes from the zero-effect anchors of the previous round. These anchors become useful only after other anchors have been added. This is a temporal form of synergy that the one-off joint-effect measurement of step 19 did not see. A single zero-effect anchor has a small probability of rising into the top 10 in the next round (1.9%), but since there are many zero-effect anchors, the next best often comes from there.

**H2 was clearly rejected.** The dual simplex lower bound is almost always zero after 50 iterations. The problem is strongly degenerate, and the objective value starts to grow only at the end of the solve. The two-stage ranking was therefore close to a random choice: the right anchor in 21% of the rounds. The intermediate values of dual simplex give no useful preliminary information in this problem, neither as a heuristic nor for pruning.

**H3 was confirmed.** Zero-effect trial LPs need 5.9 times fewer iterations at the median, so the explanation of step 18 holds. Because there are so many of them, they still make up 39% of all iterations. The prescreen of step 18 caught about half of them, which is consistent with the measured 8% time gain.

Scope: nine boards, one seed and one selection rule. The simulations show one-step agreement on the recorded trajectory, not the real final result of the strategy.

### Decisions

We do not implement lazy re-evaluation or the two-stage evaluation based on dual bounds in their present form. The data show that for the present choice a large part of the computed information is indeed needed: a useful anchor can also come from the zero-effect anchors of the previous round.

Further directions:

- **Predicting the change of the effect.** We study what makes a zero-effect anchor useful in the next round. Is it related to the anchor just added, for example through shared pairs, common conflict neighbours or the same cell and unit? The recorded data allow checking this without new LPs.
- **Engineering steps that do not change the choice.** These are still the only certain speed-ups: parallelism within a round and unifying the time limits.

### Open questions

- Can the rise of the best anchor of the next round be predicted from how it is related to the anchor just added?
- Does some other cheap signal predict the effect better than the intermediate value of dual simplex? Candidates are the upper bounds of primal simplex or analytic bounds.
- Do the results repeat with other seeds and with the batch2 choice?

### Reproducibility

- **Commits**
  - `42ae82d3f64e34aefa4d49c97928f71693fb34ff`: pre-registration, recording implementation and analysis;
  - `d6431b36d772014c69abe19c5978eb0baf69dcef`: recorded scores (2.5 MiB) and the analysis result.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. The machine was an Intel i7-13700K, with 9 parallel processes in use.
- **Seeds** Scouting seed 0.
- **Artifacts** [Recording and analysis](experiments/lp_score_stability.py) · [Warm implementation with checkpoints](experiments/lp_lookahead_warm.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_score_stability.py record
python lp_score_stability.py analyze
```

## 2026-11-28 · 21 · The activation structure of anchors

### Hypothesis

The additional analysis of step 20 showed that in a quarter of the rounds the best anchor had zero effect in the previous round. The user phrased this in the language of a set function \(F\). The marginal effect of an anchor is \(\Delta(a\mid S)=F(S\cup\{a\})-F(S)\). The data of step 20 pointed to cases where \(\Delta(a\mid S)=0\) but \(\Delta(a\mid S\cup\{b\})>0\): adding one relation opens the deductive power of another.

We checked two questions.

- **A.** Is activation predicted by a structural relation of anchor \(a\) with the anchor \(b\) just added?
- **B.** Is activation a property of the model getting stronger, or only a side effect of the scouting point moving? In the scouting phase the move is measured against the current point, and that point changes together with the model.

In commit `07d429f62d2a47e926e22c8325332d111fb8a214` we fixed two hypotheses. Before that we looked only at the number of events: 185 pairs of scouting rounds, 32,807 zero-effect anchors and 2,951 activations.

- **H1.** Structure-guided re-evaluation is worth implementing if some relation \(R\) catches at least 90% of the activations and sends at most 50% of the zero-effect anchors to re-evaluation.
- **H2.** At least 50% of the activations measured by the move are interactions according to at least one point-independent function, \(F_c\) or \(F_w\).

### Method

- **Data.** We used the recorded scores of step 20. An event is an anchor \(a\) whose effect was zero in scouting round \(t\) and that was evaluated again in round \(t+1\), after anchor \(b\) was added. Activation means that the effect in round \(t+1\) was positive.
- **Part A.** We studied six features proposed by the user:
  - compatibility, i.e. a shared pair variable \(y_{ab}\);
  - the Jaccard similarity of conflict neighbours;
  - the same cell;
  - the same row, column or box;
  - the distance in the conflict graph of the candidates;
  - the number of pairs with the anchors already chosen \(S\cup\{b\}\).

  The null model permuted the activation labels within every round among the zero-effect anchors of that round. That keeps the added anchor \(b\) fixed. We used 2,000 permutations, with seed 291130, and the Bonferroni limit \(0.01/6\). Coverage: for every relation \(R\) we computed the hit rate and the cost. The hit rate is the share of activated anchors for which relation \(R\) holds. The cost is the share of zero-effect anchors for which relation \(R\) holds.
- **Part B.** We used two point-independent monotone set functions.
  - \(F_c(S)\) is the minimum of a fixed scouting objective \(c\cdot x\), with seed 0. This function is blind and grows when the model gets stronger.
  - \(F_w(S)\) is the maximum weight of wrong candidates. It is diagnostic and decreases when the model gets stronger.

  With seed 291130 we chose 300 activations and 300 controls. For every case we computed the effect in state \(S\) and in state \(S\cup\{b\}\), 8 LPs per case in total. An interaction means that the effect was zero in state \(S\) and positive in state \(S\cup\{b\}\).
- **Error in part B.** The first summary computed the effect of \(F_w\) with the wrong sign, \(F_w(S\cup a)-F_w(S)\). Because of this every case had zero effect according to \(F_w\). The stored LP values were correct. The summary was recomputed from the same sample with the correct sign \(F_w(S)-F_w(S\cup a)\), without new LPs. The original output is kept in the file `lp_activation_part_b_raw.json`.

### Results

**Part A.** [Results](results/step21/lp_activation_part_a.json)

| Feature | Activated | Null-model mean (95% range) | Difference |
| --- | ---: | ---: | --- |
| Shared pair variable | 0.953 | 0.959 (0.953–0.965) | no |
| Jaccard of conflict neighbours | 0.027 | 0.022 (0.021–0.024) | yes |
| Same cell | 0.014 | 0.013 (0.010–0.016) | no |
| Same row, column or box | 0.250 | 0.236 (0.223–0.249) | no, \(p=0.035\) |
| Distance in the conflict graph | 2.88 | 2.92 (2.90–2.94) | yes |
| Pairs with the chosen anchors | 13.45 | 13.51 (13.48–13.54) | yes, slightly smaller |

| Relation \(R\) | Hit rate | Cost |
| --- | ---: | ---: |
| Shared pair variable | 95% | 96% |
| Jaccard > 0 | 29% | 27% |
| Distance ≤ 2 | 29% | 27% |
| Same row, column or box | 25% | 25% |
| Same cell | 1.4% | 1.4% |
| At least one pair with the chosen anchors | 100% | 99.7% |

The number of pairs has an important confounder. The mean of all zero-effect anchors was 9.3, that of the activated ones 13.4. The reason is that later rounds have both more chosen anchors and more activations. The null model that permutes within a round removes this effect and leaves only a small difference in the opposite direction.

**Part B.** [Corrected summary](results/step21/lp_activation_part_b.json) · [Original output](results/step21/lp_activation_part_b_raw.json)

| Cases, 300 + 300 | \(F_c\): 0 → + | \(F_w\): 0 → 0 | \(F_w\): 0 → + | \(F_w\): + → + | \(F_w\): + → 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Activations | **300** | 174 (58%) | **40 (13%)** | **81 (27%)** | 5 |
| Controls | 0 | 272 (91%) | 7 (2.3%) | 16 (5%) | 5 |

All 600 cases came from all nine boards. No negative effects occurred, which confirms monotonicity.

### Interpretation

**H1 was rejected.** Activation is not local. Some differences are statistically significant but very small. In the coverage, the hit rate of every relation is about equal to its cost, so no relation guides re-evaluation better than a random choice of the same size.

**H2 held formally, but the \(F_c\) result is largely tautological.** With a scouting objective of random integer coefficients the optimum is almost always unique. Then the move is positive exactly when the point \(x_S\) becomes infeasible, that is when \(F_c\) grows. This result shows that activation measured by the move is exactly the non-submodularity of \(F_c\). The movement of the scouting point is therefore not a separate confounder but a natural part of \(F_c\). On the other hand \(F_c\) is tied to one random objective direction.

**The independent \(F_w\) changes the picture.** Excluding wrong candidates is exactly what the certificate needs in the end.

- **13%** of the activations were real interactions according to \(F_w\), against 2.3% of the controls. Interaction exists in the function that matters for the certificate, but it is much rarer than the move suggested.
- **58%** of the activations did not affect \(F_w\) in either state. These anchors changed only the optimum of the random scouting direction.
- **27%** of the activated anchors reduced the weight of wrong candidates **already before** anchor \(b\) was added, although their move effect was zero. The score measured by the move did not see their usefulness for the certificate.

It follows that the anchor usefulness measured in steps 13–20 depends largely on the random scouting direction \(c\). Part of the instability and poor predictability seen in step 20 may come from the fact that we did not measure the quantity that matters for the certificate. A blind choice cannot use \(F_w\), because it needs the solution.

Scope: nine boards, one scouting seed, and 600 cases in part B.

### Decisions

We do not implement structure-guided re-evaluation. The user's observation is now supported by data: the existence of a small certificate and finding it efficiently is the central problem of the whole study. In addition the data show that the present selection measure is tied to one random objective direction.

From here we do not pile up new predictors. First we rethink what to measure as the usefulness of an anchor. The question is which blind quantity corresponds better to \(F_w\), rather than to \(F_c\) of a random direction.

### Open questions

- Does the average move over several independent scouting directions, or the width of the relaxation in several directions, approximate \(F_w\) better than the move in one direction?
- How many anchors would a shorter certificate choose if the selection measure were \(F_w\)? The oracle of step 13 used the \(F_w\) effect and needed 6 anchors on Tdoku no. 1, the blind choice 8–10.
- Do the \(F_w\) interactions (13%) cluster around some structure that the move-based sample did not distinguish?

### Reproducibility

- **Commits**
  - `07d429f62d2a47e926e22c8325332d111fb8a214`: pre-registration;
  - `2531a8069d6e6f1d905827b47a4a521701ab4344`: part A, the original output of part B, the sign fix and the corrected summary.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS from the folder `.deps`. Part B used 14 workers.
- **Seeds** Permutations and sample with seed 291130, scouting objective with seed 0.
- **Artifacts** [Analysis code](experiments/lp_activation_analysis.py) · [Source data](results/step20/lp_score_record.jsonl)

```powershell
python lp_activation_analysis.py a --output lp_activation_part_a.json
python lp_activation_analysis.py b --output lp_activation_part_b_raw.json
python lp_activation_analysis.py b-summary --input lp_activation_part_b_raw.json --output lp_activation_part_b.json
```

The current code also writes the corrected summary in mode `b`. The original summary with the wrong sign is kept in the commit's file.

## 2026-11-28 · 22 · Blind usefulness measures and the effect that matters for the certificate

### Hypothesis

Step 21 showed that the current selection score depends on one random scouting direction. A quarter of the zero-effect anchors of this score reduced the weight of wrong candidates \(F_w\) in the same state. At the user's suggestion we checked, in fixed model states, whether some blind measure predicts the effect that matters for the certificate, \(\Delta F_w\), better than the current score. A blind measure does not need the actual solution. Nothing was optimised in this step.

The measures are variants of one idea: the width of the projection of the relaxation in direction \(c\), \(w_c(S)=\max_S c\cdot x-\min_S c\cdot x\).

- **One random direction** gives the current score, i.e. one half of the width.
- **Opposite objectives** give the full width.
- **The average over several directions** estimates the mean width of a convex set. It is monotone and equals zero exactly when the projection is one point.
- **Candidate ranges** are widths in the coordinate directions.
- **\(F_w\)** is one particular direction, the sum of wrong candidates.

In commit `29ebeb34f22e81939f32713e1222c7b03a85b4dd` we fixed a decision rule. A measure is promising if all three conditions hold:

- its median correlation with \(\Delta F_w\) is at least 0.5;
- it exceeds the correlation of the current score M0;
- the best anchor by \(\Delta F_w\) is in the top 8 of the measure in at least 80% of the states.

### Method

- **States.** From the recorded trajectories of step 20 we took three scouting states per board: a quarter, a half and three quarters of the way from the start of the trajectory. In total 27 states with 3–18 anchors. In every state every unchosen anchor was added separately, with a warm start and without an LP-based time limit.
- **Measures.** All measures are increases of optima of minimisation problems and therefore non-negative.

| Measure | Description |
| --- | --- |
| \(\Delta F_w\) | drop of the maximum weight of wrong candidates; needs the solution, used only for evaluation |
| M0 | the recorded score of step 20, i.e. the move of the scouting point in one direction |
| M1 | decrease of the width in one Gaussian direction |
| M2 | decrease of the mean width in eight Gaussian directions |
| M3 | one-sided effect in the same eight directions |
| M4 | total decrease of the weight ranges of eight candidates with a positive range |
| M5 | decrease of the mean pairwise distance of the 16 optimal points of M2 |

  Directions and candidates were chosen for every state with seed \(291131+\text{state index}\).
- **Evaluation.** In every state we computed the Spearman correlation and the top-8 hit rate. States where no anchor had a positive \(\Delta F_w\) were left out.
- **Disclosure.** A timing check computed the largest state (index 11, 919 s) but printed only the run time and the field names. The values were discarded.
- **Implementation.** The 27 states ran on 14 workers. Results were written to the file at once and no errors occurred.

### Results

In four states of 27 no anchor had a positive \(\Delta F_w\). They were the boards Tdoku no. 2, forum no. 101, no. 11 and no. 97 at a quarter of the trajectory. 23 states were evaluated. 1–148 anchors per state had a positive \(\Delta F_w\), and the largest \(\Delta F_w\) was in the range 0.05–1.56.

| Measure | Spearman median | Quartiles | Top-8 hit rate | Promising |
| --- | ---: | --- | ---: | --- |
| M0 current score | 0.10 | 0.00–0.19 | 17% | no |
| M1 width in one direction | 0.14 | 0.03–0.26 | 35% | no |
| **M2 mean width, 8 directions** | **0.28** | 0.13–0.36 | 26% | no |
| M3 one-sided, 8 directions | 0.23 | 0.15–0.37 | 22% | no |
| M4 candidate ranges | 0.00 | 0.00–0.19 | 9% | no |
| M5 spread of the points | 0.16 | 0.08–0.28 | 26% | no |

[Summary](results/step22/lp_utility_metrics.json) · [All anchors and measures by state](results/step22/lp_utility_metrics.jsonl)

### Interpretation

**No blind measure met the decision rule.** The current score correlates very weakly with the effect that matters for the certificate: median 0.10 and a top-8 hit rate of 17%. This confirms the conclusion of step 21 by direct measurement. The mean width over eight directions is clearly better than M0: its correlation is 2.8 times larger and the highest of all measures. It is still weak, though, because the best anchor is in its top 8 in only a quarter of the states.

The ranking of the measures matches the geometric expectation: the more directions a measure averages, the better it follows the particular direction \(F_w\). But eight random directions are few in a 230-dimensional candidate space. \(F_w\) is a sparse direction concentrated on wrong candidates. Random Gaussian directions may never hit it.

The coordinate ranges (M4) were not informative, because eight random candidates are few and their ranges change rarely.

The most important conclusion for the study: an anchor useful for the certificate cannot be identified through a general narrowing of the relaxation in an arbitrary direction. That would require knowing the direction the certificate needs, but that direction depends on the solution. This sharpens the user's observation about the difference between the existence of a short certificate and finding it: finding it is hard partly because usefulness is direction-specific.

Scope: 23 evaluated states from nine boards, eight directions and eight candidates per state, and one seed. With more directions the correlation of M2 may grow. The extent of that growth was not measured.

### Decisions

For now we do not adopt a blind geometric usefulness measure in a form that would replace the current score. M2 is the best candidate, but its present predictive power does not justify an eightfold cost.

As the next step we consider two directions:

- **Measuring how the correlation depends on the number and distribution of directions.** Sparse directions concentrated on the currently fractional candidates resemble \(F_w\) more than Gaussian directions do.
- **Using dual information.** The certificate is a dual object. Useful anchors may have to be sought by their contribution to the dual certificate, not by the narrowing of the primal relaxation.

### Open questions

- Does increasing the number of directions from 8 to, say, 32 or 64 bring the correlation of M2 to the level of the decision rule?
- Do sparse directions concentrated on fractional candidates predict \(\Delta F_w\) better than Gaussian directions?
- Do the dual variables of the current LP or an estimated support of the dual certificate predict the anchors useful for the certificate?

### Reproducibility

- **Commits**
  - `29ebeb34f22e81939f32713e1222c7b03a85b4dd`: pre-registration and implementation;
  - `53288b29e85a03b2799f1e47c0661ed03ff356ab`: results.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. The machine was an Intel i7-13700K, with 14 workers in use. The whole run took about 37 minutes.
- **Seeds** Directions and candidates with seed \(291131+\text{state index}\). The states come from the trajectories of step 20 with scouting seed 0.
- **Artifacts** [Experiment code](experiments/lp_utility_metrics.py) · [Source data](results/step20/lp_score_record.jsonl)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_utility_metrics.py --output lp_utility_metrics.json
```

## 2026-11-28 · 23 · The structure of dual certificates

### Hypothesis

Steps 20–22 studied the primal solution space: how an anchor changes the feasible points and the width of the relaxation. No blind primal measure predicted the effect that matters for the certificate well enough. At the user's suggestion we looked at the problem from the dual side: which conclusions combinations of constraints allow. We used only the existing exact dual certificates stored in steps 08–16. We used the final certificate only as an analysis label, not as an input of a blind choice.

Dual certificates are not unique. Every statement concerns the stored certificate or the dual returned by HiGHS.

In commit `2ff1210e8f30e890b9cf9c8c88c6de767d3f8746` we fixed two hypotheses. Part A is descriptive.

- **H2.** The median within-round AUC of at least one dual feature for predicting later certificate anchors is at least 0.7.
- **H3.** The median Spearman correlation of at least one dual feature with \(\Delta F_w\) is at least 0.5 and its top-8 hit rate at least 80%, as in the rule of step 22.

### Method

- **Certificates.** We used 28 exact certificates:
  - five Tdoku 1106 no. 1 certificates: the full model of step 08 and, from steps 09–10, the blind seed-0 certificate, the reference-guided one, the graph-choice one and the recovered seed-3 one;
  - five Norvig `hardest` full-model certificates from step 11 (no. 3, 7, 8, 10, 11);
  - three lookahead certificates of step 14;
  - 15 forum certificates of step 16.

  Before the statistics we checked that the row indices of every certificate fit the rebuilt models. The original count of 27 was wrong, because one Tdoku certificate had been overlooked. We corrected it in the pre-registration before the commit.
- **Part A** was descriptive. A support anchor is an anchor with at least one non-zero dual multiplier. We compared the composition of the support rows with the composition of all rows of the same model. The row types were base rows and product rows by the kind of the group \(G\): cell, row, column or box. We also measured the signs and denominators of the multipliers, the concentration of the anchor weight \(\sum|y|\) and the overlap of the support anchors of the five Tdoku no. 1 certificates.
- **Part B.**
  - **B3:** on eighteen lookahead trajectories we re-solved the scouting LP of every scouting state, with seed 0. For every unchosen anchor we computed four features:
    - the absolute value of the reduced cost of \(x_a\);
    - the sum of the absolute values of the duals of the base rows that contain \(a\);
    - the sum of the duals of the product rows of the chosen anchors in which \(a\) occurs as a partner;
    - fractionality.

    The label was whether \(a\) is a support anchor of the final certificate of the board.
  - **B4:** the same features in the states of step 22, against \(\Delta F_w\).

### Results

**Part A.** [Results](results/step23/lp_dual_structure_a.json)

| Share of support rows / share of model rows | Median | Range | Certificates with a ratio above 1 |
| --- | ---: | --- | ---: |
| Base rows | **2.11** | 1.32–40.4 | 28 / 28 |
| Cell product rows | **1.09** | 0.88–1.40 | 26 / 28 |
| Row product rows | 0.94 | 0.49–1.07 | 3 / 28 |
| Column product rows | 0.92 | 0.32–1.03 | 3 / 28 |
| Box product rows | **0.80** | 0.35–0.90 | **0 / 28** |

- **Use of anchors.** In the adaptive and lookahead certificates 380 of 401 chosen anchors (95%) were used in the certificate. The most unused anchors were in the graph-choice certificate (6/32) and in the certificate of forum no. 325 (6/12). The support of the full-model certificates covered most of the anchors, for example 195/212 and 175/199. The exception was Norvig no. 7 (22/91).
- **Concentration of weight.** In the full-model certificates 20% of the support anchors carried a median of 89% of the total weight, in the adaptive and lookahead certificates 71%.
- **Signs of the multipliers.** 51–58% of the multipliers were negative in every certificate.
- **The overlap of the support anchors of the five Tdoku no. 1 certificates** was in the Jaccard range **0.06–0.25**.

**Part B.** [Results](results/step23/lp_dual_structure_b.json)

| Feature | B3 AUC for predicting certificate anchors (257 states) | B4 Spearman with \(\Delta F_w\) (23 states) | B4 top-8 hit rate |
| --- | ---: | ---: | ---: |
| reduced cost | 0.41 | −0.01 | 0% |
| base-row dual | 0.49 | 0.01 | 13% |
| partner-row dual | 0.50 | 0.00 | 4% |
| fractionality (comparison) | 0.61 | 0.03 | 4% |

The AUC for predicting the later choice without the usage condition was almost the same, because 95% of the chosen anchors belonged to the certificate.

### Interpretation

**H2 and H3 were rejected.** The duals of the scouting LP contain no information about the later certificate anchors or about the effect that matters for the certificate. The reduced cost even has the opposite sign (AUC 0.41): anchors whose reduced cost is zero end up in the certificate more often. This is the same phenomenon as in steps 21–22. The primal solution and the dual of the scouting LP describe the optimality of one random objective direction, whereas the certificate needs another direction: the exclusion of wrong candidates.

**Part A gives the first repeated algebraic structure.** In all 28 certificates, on all nine different boards and in certificates found by four different methods:

- base rows are strongly over-represented;
- cell products are slightly over-represented;
- box products are always under-represented.

A cell product row \(\sum_{b\in G} y_{ab}=x_a\) expresses the conclusion "if \(a\) holds, cell \(G\) must take some value compatible with \(a\)". In the language of human Sudoku techniques this resembles forcing chains that run through cells. Box products, on the other hand, are probably largely covered by the row and column relations. The baseline is the row composition of the model itself, not a null model of valid certificates. So the result is descriptive and a causal explanation remains unchecked.

The small overlap of the Tdoku no. 1 certificates shows that the same board has many substantially different small certificates. This is consistent with the user's observation that the support of one certificate does not describe every useful anchor combination. It also explains why no local feature can predict a particular certificate in advance.

Scope: 28 certificates on nine boards, scouting seed 0 and one dual from HiGHS per scouting state.

### Decisions

We do not use the duals of the scouting LP as a selection signal. The joint conclusion of steps 20–23 is that every primal and dual signal computed blindly so far is tied to the random scouting direction. The certificate, however, needs the exclusion direction, which is known only after the solution has been found. After the solution is found, \(F_w\) becomes blind and the certificate follows at once, according to steps 12–16. So the open problem is narrower than it seemed: we need a blind measure of progress **before** the solution is found that describes the approach to an integral point, not the optimum of a random direction.

The repeated composition (cell products over-represented, box products under-represented) remains a new hypothesis. It could be tested as a model-building rule: do anchors with only cell and row or column products give the same proving power with a smaller model?

### Open questions

- Which blind measure describes the approach to an integral point in the scouting phase? Candidates are the sum of fractionality at the optima of several directions and the entropy of the cells.
- Does leaving out the box product rows keep the proving power and reduce the model? Does this result also hold against a null model of valid certificates?
- Do the different certificates of the same board share some common core, for example at the level of pairs, which the analysis of step 11 already partly showed?

### Reproducibility

- **Commits**
  - `2ff1210e8f30e890b9cf9c8c88c6de767d3f8746`: pre-registration;
  - `33c7a2d53a397950f750eefbd39f7888e48b5e53`: results.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and SciPy HiGHS from the folder `.deps`. Part B took 41 s.
- **Seeds** Scouting objective with seed 0. No other randomness was used.
- **Artifacts** [Analysis code](experiments/lp_dual_structure.py)

```powershell
python lp_dual_structure.py a --output lp_dual_structure_a.json
python lp_dual_structure.py b --output lp_dual_structure_b.json
```

## 2026-11-29 · 24 · Reduced product rows and scouting towards integrality

The user proposed two directions: 24a reduces the model and 24b changes the scouting objective. Both are pre-registered separately.

### 24a · Are box products needed?

**Hypothesis.** In all 28 certificates of step 23 the box products were under-represented and the cell products over-represented. We checked whether reduced row types keep the deductive power of the degree-2 model. In commit `67944371f6f9dbf428ee1bcc18e6fc28668f2527` we fixed two hypotheses.

- **H_a1.** \(R_1\) reaches an exact zero on every board where \(R_0\) does, or where step 15 proved uniqueness.
- **H_a2.** The same holds for \(R_2\).

**Method.** We used the full model, where every open candidate is an anchor. We compared three representations:

- \(R_0\) contains all product rows;
- \(R_1\) has no box products;
- \(R_2\) contains only cell products.

The base rows were always kept. \(R_1\) and \(R_2\) are relaxations of \(R_0\), so their wrong-candidate weight can only grow. There were nine boards: Tdoku 1106 no. 1 and no. 2, Norvig `hardest` no. 2, 3, 6, 7, 8, 10 and 11. The LP time limit was 600 s and there were 14 workers. As a check: the number of \(R_0\) rows for Tdoku no. 1 was 48,568, exactly the same as in the full model of step 09.

**Results.** [Results](results/step24/lp_constraint_kinds.json)

| Board | \(R_0\) rows · weight · time | \(R_1\) rows · weight · time | \(R_2\) rows · weight |
| --- | --- | --- | --- |
| Tdoku 1106 no. 1 | 48,568 · 0, exact · 0.6 s | 36,484 · 0, no dual · 325 s | 12,316 · 51.5 |
| Norvig no. 3 | 30,272 · 0, exact · 0.2 s | 22,752 · 0, exact · 0.2 s | 7,712 · 37.0 |
| Norvig no. 7 | 13,988 · 0, exact · 0.1 s | 10,530 · 0, exact · 0.1 s | 3,614 · 24.0 |
| Norvig no. 8 | 13,740 · 0, exact · 0.1 s | 10,340 · 0, exact · 0.1 s | 3,540 · 22.5 |
| Norvig no. 10 | 26,824 · 0, exact · 0.2 s | 20,164 · 0, exact · 0.1 s | 6,844 · 30.0 |
| Norvig no. 11 | 44,804 · 0, exact · 0.4 s | 33,660 · 0, exact · 0.3 s | 11,372 · 36.25 |
| Norvig no. 2 | 44,004 · 0, no dual · 38 s | 33,059 · 0, no dual · 104 s | 11,169 · 48.2 |
| Norvig no. 6 | 46,820 · time limit | 35,172 · 0, no dual · 329 s | 11,876 · 50.8 |
| Tdoku 1106 no. 2 | 54,040 · time limit | 40,588 · time limit | 13,684 · 53.0 |

The number of pair columns was the same in all three representations, because every pair also occurs in rows of the other types.

**Interpretation.**

- **H_a1 held numerically on all eight boards solved to the end, and exactly on five of them.** On three boards the dual did not rationalise. Tdoku no. 2 remained undecided. The box products were not needed for the derivation on these boards.
- **\(R_1\) brought no computational gain.** Although it had 25% fewer rows, it solved much more slowly on the three larger boards: 325 s for Tdoku no. 1, against 0.6 s for \(R_0\). The redundant box rows seem to help the convergence of simplex. We did not profile this.
- **H_a2 was rejected on all nine boards.** The model with only cell products gives for Tdoku no. 1 the same value 51.5 as the ordinary LP without products (step 13). The over-representation of cell products in the certificates does not mean that they derive anything on their own: they work only together with the row and column products.

### 24b · Scouting towards integrality

**Hypothesis.** The user's observation: since the candidates of every cell sum to 1, the relaxation satisfies \(I(x)=\sum_i x_i(1-x_i)=81-\|x\|^2\). This is zero exactly at integral points. Integrality therefore means the maximum of the squared norm. Linearising it at the previous scouting point gives the next scouting objective \(\max 2x^{(t)}\cdot x\). As a heuristic for a non-convex problem it can get stuck at a fractional point.

In commit `96aedec47840e782c4b677dc79adda83c3d2931e` we fixed three hypotheses. Samples A, B and C are described in the method.

- **H1.** Summed over the seeds, `ids` needs fewer anchors than the baseline on at least four boards of six in sample A.
- **H2.** In sample B `ids` needs fewer anchors in total.
- **H3.** In sample C `ids` reaches an exact certificate or zero weight on more boards than the baseline.

Before the run we made only one code-path check on `top95` no. 4.

**Method.**

- **Variants.**
  - `baseline` uses a random scouting direction in every round.
  - `ids` uses a random direction in round 0 and the direction \(-x^{(t-1)}/\|x^{(t-1)}\|\) afterwards.
  - `ids_mix` adds 0.2 times a random unit vector to it.

  Every variant used the blind `lookahead` with a warm start, one anchor per round, an anchor limit of 48 and no LP time limit.
- **Samples** were the same as in step 19:
  - A: six main boards, seeds 0–4;
  - B: three hard boards, seed 0;
  - C: six budget boards, with a budget of 1,200 s.

  In total 117 jobs on 14 workers.
- **Launch error.** I first started the run inside an ordinary command with `&`, so the application did not track it. The user noticed that the run was not visible. The process still ran and was not interrupted. I added a tracked waiting task that ended together with the final results file.

**Results.** [Results](results/step24/lp_ids_benchmark.json) · [Progress log](results/step24/lp_ids_benchmark_progress.log)

| Sample | baseline anchors · certificates | `ids` anchors · certificates | `ids_mix` anchors · certificates | Flat rounds b / ids / mix |
| --- | --- | --- | --- | --- |
| A, 30 runs | 68 · 30 | 63 · 30 | 66 · 30 | 18 / 9 / 11 |
| B, 3 boards | 44 · 2 (+1 zero weight) | 43 · **3** | 28 · 2 (1 error) | 7 / 7 / 5 |
| C, 6 boards | 146 · **0** | 134 · **2** | 129 · **2** | 60 / 33 / 31 |

| C board | baseline | `ids` | `ids_mix` |
| --- | --- | --- | --- |
| no. 33 | 26 anchors, budget ran out | **20 anchors, certificate, 630 s** | **21 anchors, certificate, 507 s** |
| no. 88 | 23 anchors, budget ran out | **19 anchors, certificate, 444 s** | **17 anchors, certificate, 299 s** |
| no. 11, 62, 97, 101 | budget ran out | budget ran out | budget ran out |

- **Sample A.** On five `top95` boards every variant needed one anchor, which is the floor value. On Tdoku no. 1 baseline, `ids` and `ids_mix` needed 43, 38 and 41 anchors summed over the seeds.
- **Sample B.** On Norvig no. 6 the result was 15 / 13 / 13 anchors. On Norvig no. 2 `ids` reached an exact certificate with 17 anchors, while the baseline reached only zero weight with 16 anchors.
- **Error.** `ids_mix` made an error on Norvig no. 2: HiGHS returned the status "Unknown" in a warm trial LP. The likely cause is non-integer objective coefficients. The error was stored and the other jobs continued.
- **Board no. 88 had not been solved before by any variant**, not even by the multi-anchor variants of step 19.

**Interpretation.**

- **H1 was rejected.** `ids` was better on only one board of six. On the five `top95` boards the one-anchor result cannot be improved. The pre-registration did not take this floor into account, so H1 was in substance testable only on Tdoku no. 1, where `ids` needed 12% fewer anchors.
- **H2 held narrowly**: 43 vs 44 anchors. In addition `ids` reached an exact certificate on all three hard boards.
- **H3 held**: two certificates, zero for the baseline. Both solved boards were solved in 5–10 minutes, although the baseline did not solve them in 20 minutes.

The most consistent change was **the reduction of flat rounds**: 18 → 9 in sample A and 60 → 33 in sample C. The integrality direction makes the scouting point move so that more anchors have a positive effect. This fits the conclusion of steps 21–23 that a random direction is poorly related to the goal of the certificate.

The integrality direction is the first change since step 14 that solved previously unsolved budget boards without changing the selection rule. Four C boards still remained unsolved, the sample is small and we used one seed. The results of samples B and C must be treated as descriptive.

### Decisions

- `scout_mode="ids"` is from now on the main scouting mode, and the random direction remains a comparison.
- \(R_1\) remains a valid representation, but gave no computational advantage in the full model. Its effect in the adaptive model must be measured separately.
- Engineering debt:
  - the warm trial LP needs a fallback, for example a cold solve, when HiGHS returns the status "Unknown";
  - long runs must always be started as a tracked background task.

### Open questions

- Does `ids` together with batch2 of step 19 solve more budget boards? Does it settle the follow-up of the 30 budget boards of step 16?
- Is the adaptive model with \(R_1\) faster or slower than \(R_0\) with warm trial LPs? Can the duals of \(R_1\) be recovered exactly with the \(\ell_1\) method?
- Does the integrality direction repeatedly get stuck at the same fractional point, and does the random component of `ids_mix` help it out?

### Reproducibility

- **Commits**
  - 24a: `67944371f6f9dbf428ee1bcc18e6fc28668f2527` (pre-registration) and `f895e82eb947ce60de56a9672bd147adc7f2a8ef` (results);
  - 24b: `96aedec47840e782c4b677dc79adda83c3d2931e` (pre-registration and `scout_mode`) and `100c86f79ec70644bcbdd3cdccd5d26f3610de4e` (results).
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. The machine was an Intel i7-13700K, with 14 workers in use.
- **Seeds** Scouting seeds 0–4 in sample A, seed 0 in samples B and C. The random component of `ids_mix` is the scouting direction with the same seed.
- **Artifacts** [24a code](experiments/lp_constraint_kinds.py) · [24b code](experiments/lp_ids_benchmark.py) · [Scouting modes](experiments/lp_blind_lookahead_experiment.py)

```powershell
python -m pip install -r requirements-incremental.txt
python lp_constraint_kinds.py --output lp_constraint_kinds.json
python lp_ids_benchmark.py --output lp_ids_benchmark.json
```

## 2026-11-29 · 25 · Checking the new certificates and a 2 × 2 comparison

### 25a · Independent check of the certificates of boards no. 33 and 88

Step 24b stored the anchor sequence of every run, but not the dual. The four certificates of sample C therefore had to be rebuilt separately:

- board no. 33 with the variants `ids` and `ids_mix`;
- board no. 88 with the variants `ids` and `ids_mix`.

The script built every final model from the anchor sequence only, solved the uniqueness LP and rationalised the dual. It checked the dual with exact fractions, packaged the certificate in the format of step 10 and ran the standard-library checker.

| Certificate | Anchors | Model (equations × columns) | Non-zero dual rows | Standard-library check |
| --- | ---: | --- | ---: | --- |
| no. 33 `ids` | 20 | 4,792 × 4,678 | 1,278 | passed |
| no. 33 `ids_mix` | 21 | 5,020 × 4,895 | 1,712 | passed |
| no. 88 `ids` | 19 | 4,724 × 4,700 | 1,503 | passed |
| no. 88 `ids_mix` | 17 | 4,252 × 4,264 | 1,797 | passed |

The HiGHS dual of all four certificates rationalised directly. The checker also confirmed the propagation eliminations: 287 eliminations on board no. 33 and 285 on board no. 88. These boards had no conditional eliminations. The negative controls of step 15 rejected every changed copy of the `ids` packages of boards no. 33 and 88.

**Board no. 88 is therefore an independently confirmed new case where the degree-2 relaxation decides the uniqueness of a hard Sudoku.** Steps 16 and 19 did not manage to solve this board. [Certificates](results/step25/lp_ids_proofs.json) · [Implementation](experiments/export_ids_proofs.py)

### 25b · Engineering debt

In step 24b HiGHS returned the status "Unknown" in a warm trial LP. Now `_Warm._run` tries the same LP once from scratch if the status is neither optimal nor a time limit. We checked that the anchor sequences of `top95` no. 4 and 9 stayed identical to step 14.

### 25c · 2 × 2: scouting direction × anchors per round

**Hypothesis.** We checked whether the advantages of the integrality direction (step 24b) and of the two-anchor choice (step 19) add up or interfere with each other. Three cells already existed under the same conditions: warm start, anchor limit 48, 14 workers and the same samples.

- **random + 1 anchor:** the `baseline` of step 24b;
- **random + 2 anchors:** the `batch2` of step 19, where the LP time limit was 120 s;
- **integrality + 1 anchor:** the `ids` of step 24b.

We ran only the fourth cell `ids_batch2` again: `scout_mode="ids"` and `batch=2`. In commit `1e58e7f49cfd1e7b91cada9a102daf7e138a5f45` we fixed three hypotheses:

- **H1.** `ids_batch2` decides at least three C boards of six. A board is decided if the run ends with an exact certificate or zero weight.
- **H2.** Over A+B it needs at most as many simplex iterations as `batch2` (5.67 million) and as `ids` (6.63 million).
- **H3.** An exact certificate in all 33 A+B runs.

**Results.** All 39 jobs ended without errors. [Results](results/step25/lp_ids_batch_benchmark.json) · [Progress log](results/step25/lp_ids_batch_benchmark_progress.log)

| Cell | A+B iterations | A+B certificates | B anchors | C anchors | C decided | Decided C boards |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| random + 1 | 6.82 M | 32 / 33 | 44 | 146 | 0 | – |
| random + 2 | **5.67 M** | 33 / 33 | 50 | 172 | 1 | no. 62 (zero weight) |
| integrality + 1 | 6.63 M | 33 / 33 | 43 | 134 | **2** | no. 33, no. 88 (certificates) |
| integrality + 2 | 5.86 M | 33 / 33 | 56 | 178 | **2** | no. 62 (certificate), no. 33 (zero weight) |

On the hard boards `ids_batch2` needed:

- Norvig no. 2: 22 anchors, 320 s;
- Norvig no. 6: 18 anchors, 118 s;
- Tdoku no. 2: 16 anchors, 106 s.

Boards no. 11, 88, 97 and 101 remained unsolved within 1,200 s, all with 30–32 anchors.

**Interpretation.**

- **H1 was rejected.** The combination decided two boards, as many as `ids` alone, but **different boards**. Board no. 88 remained unsolved with the two-anchor choice, and no. 62 was added.
- **H2 was rejected.** 5.86 million iterations is fewer than `ids` needed, but more than `batch2`.
- **H3 was confirmed.**

The advantages do not simply add up. According to step 19 the second anchor is often redundant. Combined with the integrality direction it changes the trajectory so that other boards get solved.

Over all variants of steps 19, 24 and 25 together, three of the six C boards are decided: no. 33, 62 and 88. No. 11, 97 and 101 remained unsolved with every variant. This points to a **portfolio**: running several variants in parallel and stopping after the first certificate would decide three boards of six in this sample.

Scope: one seed and six C boards. The cells collected earlier were measured on different days but under the same conditions. The `batch2` of step 19 used an LP time limit of 120 s, which did not abort that run.

### Decisions

- The one-anchor variant with the integrality direction (`ids`) remains the main one.
- The two-anchor choice is not better together with the integrality direction, so the combination is not developed further.
- The next step could be a follow-up with a small portfolio (`ids`, `ids_batch2`, `batch2`) on the remaining 24 budget boards of step 16. Every board would get one budget for all variants together, so that the cost stays comparable.

### Open questions

- What distinguishes boards no. 11, 97 and 101, which were not solved by any variant? Are they real counterexample candidates, or do they just need a longer budget?
- Does the `ids` trajectory get stuck at some fractional point on board no. 88 with two anchors?
- Does the portfolio result repeat with other seeds?

### Reproducibility

- **Commits**
  - `0120decf40f6490175223bb79a9a5fb857f8c51e`: 25a certificates;
  - `1e58e7f49cfd1e7b91cada9a102daf7e138a5f45`: pre-registration of 25b and 25c;
  - `64ffd8edebf237b56ecab8e840a18aa55823481b`: 25c results.
- **Environment** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. The machine was an Intel i7-13700K, with 14 workers in use. The certificate packages are outside Git in the folder `certificates_forum_sample/`, and they are recreated with the command `python export_ids_proofs.py`.
- **Seeds** Scouting seeds 0–4 in sample A, seed 0 in samples B and C.
- **Artifacts** [Certificate export](experiments/export_ids_proofs.py) · [2 × 2 code](experiments/lp_ids_batch_benchmark.py)

```powershell
python export_ids_proofs.py
python -I -S verify_adaptive_certificate.py certificates_forum_sample\forum1106_88_ids_certificate.json
python lp_ids_batch_benchmark.py --output lp_ids_batch_benchmark.json
```

## 2026-11-29 · 26 · A portfolio of variants on the remaining budget boards of step 16

**Hypothesis.** In step 25 different variants decided different boards of sample C. We checked whether the same pattern repeats on the remaining 24 budget boards of step 16, and whether a portfolio of three variants is better than the best single variant. The pre-registration is in commit `bfc6773892db414c94a4910f9a747c69ef5d603f`, before the first run.

- **H1.** `ids` proves at least 4 boards of 24 within 1,200 s.
- **H2 (diversity).** The union of the three variants, each with 1,200 s, proves at least 2 boards more than `ids` alone.
- **H3 (equal cost).** A portfolio where each variant has 400 s (1,200 s in total) proves at least as many boards as `ids` alone in 1,200 s. Going by sample C the score was 0 : 2, so we expected H3 to be rejected.

The main measure is an exact rational zero dual ("proved"). The secondary measure is "decided": proved or zero wrong weight.

**Method.**

- **Boards:** of the 30 budget boards of step 16, the 24 that were not in sample C: no. 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 219, 221, 239, 251, 257, 274, 284, 311, 318, 339, 343, 360 and 371. Seed 0.
- **Variants:** `ids` (integrality direction, one anchor per round), `ids_batch2` (the same direction, two anchors) and `batch2` (random direction, two anchors).
- **Settings:** warm start, anchor limit 48, no LP time limit, 14 single-threaded workers, and no joint-effect diagnostics.
- **Shorter budget:** the trajectory of a run depends on the budget only through the stopping time. So the 400 s result was read from the same run: whether the run ended within 400 s.
- **Certificates:** the dual was stored during the run. The packages were still rebuilt from the anchor sequence with the script of step 25, because the row order of the warm model differs from that of the assembled model. The script got the parameters `--source` and `--output`. A run with the defaults gave a result byte-identical to the file `lp_ids_proofs.json` of step 25.

**Results.** All 72 jobs ended without errors. The duration was 1 h 43 min, 10:01–11:44. [Results](results/step26/lp_portfolio_benchmark.json) · [Analysis](results/step26/lp_portfolio_analysis.json) · [Progress log](results/step26/lp_portfolio_benchmark_progress.log)

| Board | Variant | Time | Anchors | Pair variables | Iterations | Result |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| no. 219 | `ids` | 94 s | 13 | 2,947 | 0.87 M | certificate |
| no. 343 | `ids_batch2` | 200 s | 22 | 4,912 | 0.93 M | certificate |
| no. 274 | `batch2` | 223 s | 22 | 4,876 | 0.91 M | certificate |
| no. 239 | `batch2` | 953 s | 28 | 5,923 | 2.76 M | certificate |
| no. 311 | `ids` | 1,044 s | 25 | 5,272 | 4.09 M | certificate |
| no. 371 | `ids_batch2` | 967 s | 32 | 7,250 | 2.45 M | zero wrong weight, no exact dual obtained |

The other 18 boards remained unsolved with all three variants. Every such run used the whole 1,200 s budget and reached 22–34 anchors.

| | `ids` | `ids_batch2` | `batch2` | Union |
| --- | --- | --- | --- | --- |
| proved within 1,200 s | no. 219, 311 | no. 343 | no. 239, 274 | **5** |
| proved within 400 s | no. 219 | no. 343 | no. 274 | **3** |
| decided within 1,200 s | no. 219, 311 | no. 343, 371 | no. 239, 274 | **6** |

- **H1 was rejected:** `ids` proved 2 boards, not at least 4.
- **H2 was confirmed:** the union proved 5 boards, `ids` alone 2.
- **H3 was confirmed on this sample:** the equal-cost portfolio proved 3 boards, `ids` alone 2. This was the opposite of our expectation from sample C.

The standard-library checker confirmed all five certificates, also in an isolated run with `python -I -S`. The negative controls of step 15 rejected every changed copy of all five packages (PASS). Every dual rationalised directly from the HiGHS solution. [Certificates](results/step26/lp_portfolio_proofs.json)

The mean number of anchors was 24.3 for `ids`, 29.2 for `ids_batch2` and 29.8 for `batch2`. In total the variants made 88.3, 72.3 and 66.1 million simplex iterations. Since almost all runs ended because of the budget, these numbers show throughput rather than efficiency.

**Interpretation.**

- **The variants solve different boards.** On all 30 budget boards together (sample C and the 24 new ones) there are 8 certificates: `ids` no. 33, 88, 219 and 311, `ids_batch2` no. 62 and 343, and `batch2` no. 239 and 274. No board got a certificate from two variants. So no variant is simply faster than another. The trajectory of the anchor choice decides whether a certificate is found.
- **Equal cost is not a certain win.** On the new sample the portfolio was better by 3 : 2, but in sample C worse by 0 : 2. Both samples together give 3 : 4. With such small numbers this means that the equal-cost portfolio and `ids` are about equivalent. The clear advantage of the portfolio comes when CPU time is added: 3 × 1,200 s gave 8 certificates on 30 boards, `ids` alone 4.
- **The solved boards needed few anchors.** The fast certificates arose with 13–22 anchors. The unsolved runs, on the other hand, reached 25–34 anchors without a certificate. The number of anchors is therefore not the bottleneck of finding a certificate. Rather, the search takes a wrong direction and does not turn back.
- **Scope:** one seed. Time was measured under the load of 14 parallel jobs. The original run of step 16 was cold and used one random anchor, so part of the gain simply comes from the warm start.

### Decisions

- The certificates of all three variants are useful, because they do not overlap. A practical solver can use a portfolio that splits the same budget between the variants. When extra CPU is available, it pays to run every variant with the full budget.
- 18 + 3 = 21 boards remained unsolved with every variant. We do not treat them as counterexamples, because no run showed that there is no SA-2 certificate. They are boards that are hard for the search.

### Open questions

- Does running several seeds (the same variant, different scouting seeds) give as much diversity as different variants? If so, one variant with several seeds is enough for a portfolio.
- Why did the zero wrong weight of the `ids_batch2` run on board no. 371 remain without an exact dual? Would the ℓ1 recovery find it?
- Is any of the 21 unsolved boards solved with a longer budget or a larger anchor limit? Or is one of them a real counterexample for SA-2? This could be checked with the full SA-2 model, which is large but perhaps feasible for one board.

### Reproducibility

- **Commits:** `bfc6773892db414c94a4910f9a747c69ef5d603f` (pre-registration and experiment code), `ebee8ab0d3384e5a234c0897177f385076e051f7` (results, analysis, certificates and exporter parameters).
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). The machine was an Intel i7-13700K, with 14 workers in use.
- **Seeds:** scouting seed 0.
- **Certificate packages:** are outside Git in the folder `certificates_forum_sample/`.
- **Artifacts:** [Experiment code](experiments/lp_portfolio_benchmark.py) · [Analysis](experiments/lp_portfolio_analysis.py) · [Certificate export](experiments/export_ids_proofs.py)

```powershell
$env:PYTHONPATH = ".deps"
python lp_portfolio_benchmark.py --output lp_portfolio_benchmark.json
python lp_portfolio_analysis.py
python export_ids_proofs.py --source lp_portfolio_benchmark.json --output lp_portfolio_proofs.json
python -I -S check_verifier_tamper.py certificates_forum_sample\forum1106_219_ids_certificate.json
```

## 2026-11-29 · Planned research direction · Vector representations and similarity search

This is a planned direction, not an experiment carried out. The user proposed it between steps 26 and 27. The current runs continue unchanged.

### Question

Can successful exact certificates and the effects of anchors be encoded as vectors so that their similarity helps to predict useful relations for a new Sudoku? Similarity would not be a certificate. It would be a cheap way to guide the certificate search, with every hint still checked by an exact LP and a rational dual.

### Three possible representations

1. **State vector:** the candidate weights of the LP, 729 dimensions. It could be used to compare successful and failed trajectories, for example to find a restart signal. Comparing directly with the solutions of other boards makes no sense, because renaming the digits changes the vector although the problem stays the same.
2. **Anchor effect vector:** \(v_a = x_{\text{after}} - x_{\text{before}}\) after every trial LP. Instead of one score it describes the effect of the anchor as a whole. Anchors with high cosine similarity are probably redundant; anchors with low similarity may complement each other.
3. **Certificate vector:** the constraint types used, the relations between candidates, the structure of the certificate graph and the distribution of the dual multipliers. The structure of an unsolved board would be compared with that of proved boards, i.e. one would look for similar certificates.

Start with hand-built features, cosine similarity and clustering. No neural network or learned embedding at first, because there are currently about 13–30 exact certificates.

### Assessment based on earlier steps

- **Representation 2 is the cheapest and most concrete.** Lookahead solves the trial LP of every candidate anyway, so storing \(x_{\text{after}}\) costs almost nothing. A checkable hypothesis: the cosine similarity of the effect vectors of two chosen anchors predicts whether the second anchor is redundant. Step 19 showed that the second anchor is often redundant, and one possible application would be choosing a diverse pair of anchors per round. The check needs a joint-effect measurement of the type of step 19.
- **Representation 1 would help with the restart question.** Step 26 showed that the variants solve different boards. If the states of failed trajectories cluster early (for example near the final point or on fractionality plateaus), the decision to abort could be made from the vector instead of a time limit.
- **Representation 3 needs care.**
  - The pairs of the certificates of different seeds of the same board overlapped little in step 11: Jaccard similarity 0.036–0.159.
  - The local structural features of step 21, matched against controls, predicted the usefulness of anchors weakly.
  - A comparison between boards needs features that do not change when digits are renamed or under the symmetries of the board.
  - If even the certificates of the same board are so different, similarity of certificates between boards is probably not a strong signal.
  - A good first null test: is the similarity of the certificate vectors of two boards greater than for matched random controls?

### Planned order

1. Store the \(x_{\text{after}}\) vectors of the lookahead trial LPs on one existing set of boards and measure whether cosine similarity predicts the joint effect better than a matched random control.
2. After step 27b, compare the state vectors of successful and failed trajectories.
3. If 1 or 2 shows a signal, try symmetry-invariant certificate vectors.

## 2026-11-29 · Planned research direction · Clarification: vector search as an anchor prescreen

This is a planned direction, not an experiment carried out. It clarifies the previous entry "Vector representations and similarity search".

### Goal

The user clarified the goal. Vectors are not used to solve Sudoku. They are used to reduce the set of anchors for which the expensive trial LP is made. The design has two stages: first a cheap similarity search, then an exact check.

1. For each of the about 230 free anchors a cheap feature vector is built. It describes the neighbourhood of the anchor and the current state of the model, and must not depend on the labelling of the digits.
2. The nearest neighbours are found among the useful anchors of earlier runs, by cosine similarity.
3. The exact lookahead trial is made only for the best 10–20.

A bad prescreen reduces only success and speed. It does not affect the correctness of the certificates produced, because every certificate is still checked exactly.

### What earlier steps say

- **A one-feature prescreen has already failed.** In step 14 `lookahead_top16` made trial LPs among the first 16 anchors by the priority of step 09. On easy boards it worked well and was 3.5 times faster: 65 s instead of 225 s. On the three hard boards, however, it found no solution with 32 anchors, although the full `lookahead` found one with 13–16 anchors. On the hard boards the useful anchors were outside the first 16 by priority. A vector prescreen must therefore be better than this priority exactly on the hard boards.
- **Single features predicted weakly (steps 20–22).** They were fractionality, graph distance, dual multipliers, the effect score of the previous round and the decrease of the relaxation width. Whether their **joint** pattern carries more information has not been checked.
- **The data exist.** The record of step 20 (`lp_score_record.jsonl`) has 128 rounds of 9 boards and 43,217 trial LPs in total, with the effect of every candidate in every round. From it one can compute afterwards features that do not depend on the labelling of the digits: the domain size of the cell, the number of candidates of the units, fractionality, row violation and the graph distance to the anchors already chosen.
- **The full-model result sets a limit (step 27a).** On board no. 196 even the ℓ1-minimal dual used 228 anchors of 232. If the unsolved boards need almost the whole lift, a prescreen speeds up the boards that are solved, but probably does not solve the unsolved ones.

### Planned first test (without new LPs)

- **Data:** the record of step 20.
- **Validation:** leave one board out (*leave-one-board-out*). The vectors are normalised and predicted by nearest neighbours. No machine learning is used.
- **Measure:** *recall@k* (k = 10, 20), i.e. whether the best k include at least one anchor whose gain is at least half of the best of the round. Hard boards and zero-effect rounds are reported separately.
- **Controls:** a random choice of k and the top k by the priority of step 09, which is what `lookahead_top16` used.
- **Go further only** if the vector search clearly beats the priority top k on the hard boards. Only then is it worth checking the prescreen in a real lookahead run.
- **Caution:** the best gain of a round does not necessarily mean an anchor useful for the certificate (steps 22 and 26). Later the anchors actually used in the certificate should also be used as the target.

## 2026-11-29 · 27 · Sufficiency of the full model and the effect of early choices

We checked two different questions. Step 27a studies **sufficiency**: whether the information needed for an exact certificate is present in the degree-2 lift at all on the unsolved boards. Step 27b studies **finding**: how much the success of the lookahead search depends on early choices. Both experiments were pre-registered before the run. 27a was run first and only then 27b, so that the runs would not compete for the processor.

### 27a · The full model on 22 unsolved boards

**Hypothesis.** The pre-registration is in commit `9772b860ebfd8a68024f1a8abf5a4d8ff6e9a641`. Before it, one trial run was made on board no. 103: the 54,060 × 25,759 model was built in 0.2 seconds, the interior-point method with crossover solved it in 373 seconds with a wrong weight of −1.2·10⁻⁸, and dual simplex reached the time limit of 900 s.

- **H1.** On all 22 boards the largest wrong weight of the full model is numerically ≤ 10⁻⁶.
- **H2.** For all of them an exact rational dual is obtained that the standard-library checker accepts.

**Method.**

- **Boards:** of the 30 budget boards of step 16, the 22 without an exact certificate: no. 11, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 221, 251, 257, 284, 318, 339, 360 and 371.
- **Full model:** every candidate is an anchor, i.e. the model contains every product row used in steps 9–26. So a zero of the full model is a lower bound for every adaptive model. The known solution was used only as a diagnostic objective.
- **Solver:** the HiGHS interior-point method with crossover, a time limit of 3,600 s per board, 11 single-threaded workers. The floating-point solution and dual were stored before the exact-arithmetic stage.
- **Exact stage:** the dual was rationalised directly. If that did not work, the ℓ1 recovery of step 10 was used.

**Results.** All 22 boards were solved, and the time limit was reached on none. The LP time was 104–1,557 s and the whole run lasted 12:12–12:44. [Results](results/step27/lp_full_sa2_check.json) · [Progress log](results/step27/lp_full_sa2_check_progress.log)

- **The largest wrong weight** was in the range −1.7·10⁻⁸ … +8.2·10⁻⁸ on every board. The largest value, 8.2·10⁻⁸, was on board no. 371. **H1 holds numerically.** The C-sample boards no. 11, 97 and 101, which no search variant solved, also got a numerical zero. No counterexample candidate was found.
- **No exact dual was obtained on any board (0/22). H2 was rejected.** The exact-arithmetic stage ended on every board in about 33 seconds without a certificate.

**Exploratory probes on board no. 196.** These were made after seeing the first results and were not pre-registered. [Probes](results/step27/lp_full_sa2_probes.json)

| Probe | Result |
| --- | --- |
| Non-zero rows of the HiGHS dual | 19,032 rows touching 228 anchors of 232 |
| Model of these 228 anchors, dual simplex (amendment 1, [code](experiments/lp_full_sa2_reduce.py)) | wrong weight 7.1·10⁻⁹, no exact dual |
| Anchors by dual mass, top k ([code](experiments/lp_full_sa2_rank_probe.py)) | k = 16: wrong weight 52.5; k = 32: 51.8; k = 64: 48.1; k = 96: 43.5 |
| ℓ1-minimal dual on the full model, \(b^\top y \ge -10^{-9}\) ([code](experiments/lp_full_sa2_l1_probe.py)) | 638 s, 18,169 support rows, 228 anchors, max \(\lvert y\rvert\) = 84; the submodel again without an exact dual |

The largest absolute values of the HiGHS dual were about 4·10⁵.

**Interpretation.**

- On all 22 boards the optimum of the full model is numerically zero. The result is **promising but mathematically unconfirmed**: a numerical zero without an exact certificate does not rule out a point with a very small positive wrong weight. A similar value, 1.8·10⁻⁹, was found in step 07, and the question remained open then too.
- The exact certificate failed because **the dual is not sparse**. Even the ℓ1-minimal dual used 18,169 rows and 228 anchors on board no. 196. The certificates of the solved boards used 13–28 anchors and about 700–2,000 dual rows. Our rationalisation rounds every multiplier separately and requires every column constraint to hold exactly. That does not work for a dense, ill-conditioned dual.
- **A candidate explanation**, not a proved claim: if these boards are decided by SA-2, they need almost the whole lift, not a small set of anchors. Then a search that stops at 25–34 anchors cannot find a certificate. The top-k probe supports this: with 96 anchors the wrong weight was still about 43. The probes of one board and the non-uniqueness of the ℓ1 solution do not yet allow generalising this.
- **The questions of sufficiency and finding are separated only numerically.** A rigorous separation needs an exact LP solver or a sparse exact dual.

### 27b · The effect of early choices on board no. 219

**Hypothesis.** The pre-registration is in commit `4994be3347149c43b8b55d931c5f9806891a5c84`. Board no. 219 was solved in step 26 by the `ids` variant in 94 seconds with 13 anchors. In `ids` mode the seed affects only the random direction of the first scouting LP; after that the trajectory is deterministic. The branches, each with 10 runs:

- `seeds`: seeds 0–9;
- `first1`: seed 0 and a random forced first anchor, ten different anchors;
- `first3`: seed 0, the same first anchor as in the `first1` run, and two random extra anchors, so that the branches are nested.

Hypotheses:

- **H1.** At least 3 of the nine new seeds fail.
- **H2.** At least 3 runs of the `first1` branch fail.
- **H3.** More runs fail in the `first3` branch than in the `first1` branch.

The overlap of the final anchor sets (Jaccard) was added to the analysis at the user's request after the pre-registration, but before seeing the results. It is a descriptive measure.

**Method.**

- **Settings:** warm start, anchor limit 48, no LP time limit, a budget of 1,200 s per run, 14 workers. The function `run()` now has a parameter `prefix`, whose default is empty. Seed 0 repeated the run of step 26: 13 anchors and 87 s.
- **Timing confounder:** during the first about 8 minutes of 27b one process of the ℓ1 probe of 27a ran at the same time.

**Results.** All 30 jobs ended without errors, duration 12:44–13:09. [Results](results/step27/lp_early_choice.json) · [Analysis](results/step27/lp_early_choice_analysis.json)

| Branch | Certificates | Failed | Certificate anchors | Certificate time |
| --- | ---: | --- | --- | --- |
| `seeds` | **4 / 10** | seeds 3–8, all because of the budget | 13, 17, 22, 23 | 87–911 s |
| `first1` | **10 / 10** | – | 12–22 (median 14) | 82–752 s |
| `first3` | 8 / 10 | run 0 (budget), run 6 (zero wrong weight without an exact dual) | 15–22 | 160–786 s |

- **H1 was confirmed:** 6 of the nine new seeds failed.
- **H2 was rejected:** no run failed in the `first1` branch.
- **H3 was confirmed:** 2 runs failed in the `first3` branch, 0 in the `first1` branch.

**Phases.** Five of the six failed seeds (4–8) found no solution at all, i.e. stayed in the scouting phase. Seed 3 found the solution already with 3 anchors, but did not reach a uniqueness certificate within 1,200 s.

**Overlap of the final anchor sets with the set of seed 0** (mean Jaccard):

| Branch | Mean overlap | Range |
| --- | ---: | --- |
| `seeds` | 0.17 | 0.03–0.30 |
| `first1` | 0.68 | 0.41–0.93 |
| `first3` | 0.43 | 0.16–0.81 |

The mean overlap among the successful runs was 0.38, among the failed ones 0.08, and between successful and failed 0.14.

**A preliminary restart simulation** based on the time distribution of the `seeds` branch: the expected time to a certificate is 987 s with a restart after 100 s, 1,384 s after 300 s, and 2,318 s without a restart (after 1,200 s).

**Interpretation.**

- **The scouting direction affects the search much more than the first anchor.** When the scouting direction of seed 0 was kept, the search always recovered from a random first anchor: 10/10 certificates, and the final set overlapped the original by 0.68 on average. Another scouting direction led to a completely different trajectory, with a mean overlap of 0.17, and ended without success in six cases of ten. Three forced anchors disturbed the search more than one, but less than another seed.
- **Failures are mainly in the scouting phase.** The search does not find the solution; it does not get stuck proving uniqueness. Successful trajectories reach similar anchor sets, failed ones scatter in different directions.
- **Step 26 must be re-evaluated in this light.** The 94-second solution of board no. 219 was partly a lucky seed: of ten seeds, four solved it within 1,200 s and only one under 100 s. So the diversity seen in the portfolio of step 26 ("every board was solved by only one variant") may come largely from the randomness of scouting, not from the differences between the variants themselves.
- **The restart estimate is uncertain.** It is based on four successful runs, one of which was very fast. A short restart seems useful, but this must be checked with a real restart algorithm with a fixed budget on several boards.
- **Scope:** one board, 30 runs, time measured under the load of 14 parallel jobs.

### Decisions

- The full model gives a numerical zero on the unsolved boards. We do not stop optimising the anchor search, but the next step towards a rigorous separation is an exact LP solver (for example the rational mode of SoPlex or QSopt_ex). Downloading it needs the user's permission.
- Further comparison of restart and portfolio must include **seeds** as well, not only variants. One variant with several seeds may give the same diversity as several variants.
- This result does not change the vector direction (the two previous planned entries). The importance of the scouting phase suggests, however, that state vectors (representation 1) could detect a failing trajectory early.

### Open questions

- Does an exact LP solver confirm the zero of the full model? If it finds a rational point with positive wrong weight on some board, that is a counterexample.
- How small is the smallest anchor set with zero wrong weight on an unsolved board? The probes give only a weak hint that it is large.
- Does a real restart algorithm with a fixed budget (a new seed every T seconds) solve more budget boards than one long run? Is the portfolio "one variant with several seeds" as good as the three variants of step 26?
- Why did seed 3 find the solution already with 3 anchors but not prove uniqueness within 1,200 s?

### Reproducibility

- **Commits:**
  - `9772b860ebfd8a68024f1a8abf5a4d8ff6e9a641`: 27a pre-registration;
  - `4994be3347149c43b8b55d931c5f9806891a5c84`: 27b pre-registration and `prefix`;
  - `92c9742c9bf394233e03284ea443773963560e5d`: results, probes and analysis.
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). The machine was an Intel i7-13700K. The full-model solutions (`*_full_solve.npz`) are outside Git in the folder `certificates_forum_sample/`.
- **Seeds:** 27a uses no randomness. 27b uses scouting seeds 0–9 and forced anchors `Random(1000).sample` and `Random(2000 + i)`.
- **Artifacts:** [Full-model code](experiments/lp_full_sa2_check.py) · [Early-choice code](experiments/lp_early_choice_experiment.py) · [Analysis](experiments/lp_early_choice_analysis.py)

```powershell
$env:PYTHONPATH = ".deps"
python lp_full_sa2_check.py --output lp_full_sa2_check.json
python lp_full_sa2_reduce.py --output lp_full_sa2_reduce.json --boards 196
python lp_full_sa2_rank_probe.py 196 16 24 32 48 64 96
python lp_full_sa2_l1_probe.py 196 1e-9
python lp_early_choice_experiment.py --output lp_early_choice.json
python lp_early_choice_analysis.py
```

## 2026-11-29 · 28 · A vector prescreen for anchors (retrospective test)

**Hypothesis.** We checked the first test of the planned research direction: can a cheap anchor vector with nearest neighbours choose a small set of candidates that almost always contains at least one useful anchor? If so, trial LPs could be made only for that set. The pre-registration is in commit `bbe80807cf8336fa61cc7ed2dc3d044544dc15be`, before any feature was computed.

- **H1.** kNN recall@20 ≥ recall@20 of the priority of step 09 + 0.10.
- **H2.** kNN recall@20 ≥ 0.90.
- **H3.** kNN puts the best anchor of the round among its top 20 more often than the priority.

The prescreen is worth trying in a real run only if both H1 and H2 hold.

**Method.**

- **Data.** The record of step 20: nine hard boards, three from sample B and six from sample C. The search was the unchanged lookahead with random scouting and seed 0, and for every round the exact gain of every unused anchor is known. No new trial LPs were solved.
- **Recovering the point of a round.** The record does not store the LP point of the round, so every scouting round was rebuilt from the anchor sequence: the same model, the scouting cost of seed 0 and the same `solve()`. As a check, the move of the chosen anchor was recomputed with a cold LP in three rounds of every board. **All 27 checks agreed with the recorded gain to within 10⁻¹³.**
- **Anchor vector, 11 features.** Every feature is computed only from the state of the round and does not depend on the labelling of the digits:
  - \(x_a\) and fractionality;
  - the row-violation flag of step 09;
  - the smallest partner capacity minus \(x_a\);
  - the domain size of the cell and three sorted unit sizes;
  - the largest \(x\) among the group mates;
  - the number of fractional candidates in the four groups;
  - the number of chosen anchors in these groups.

  Every feature was z-normalised within the round.
- **Prediction.** Each board was left out in turn (*leave-one-board-out*). The score of a candidate was the mean label of its 50 nearest neighbours (cosine similarity).
- **Label "useful":** the gain is at least half of the best of the round.
- **Comparisons:** the priority of step 09, which is the same ranking that the failed `lookahead_top16` used in step 14, and the expected recall of a random top k.
- **Amendment 1**, before seeing any feature or result: the first run was aborted, because the last round of a budget board can break off in the middle of the trial LPs, and then the chosen anchor is missing. Such rounds were left out. An error at the board level is now stored as a result instead of aborting the run. Commit `fa98df2f5fe52bc4014e21314670f909fa7fa742`.

**Results.** 122 rounds were analysed. The 67 zero-effect rounds were left out, as were the broken rounds and the rounds of the uniqueness phase. On average **3.8%** of the candidates of a round were useful, i.e. about 9 anchors of 230. [Results](results/step28/lp_vector_prefilter.json) · [Features](results/step28/lp_vector_prefilter_features.npz)

| recall | kNN | priority | random |
| --- | ---: | ---: | ---: |
| @10, all | **0.50** | 0.20 | 0.29 |
| @20, all | **0.61** | 0.39 | 0.47 |
| @20, B (3 boards, 37 rounds) | 0.49 | 0.57 | 0.53 |
| @20, C (6 boards, 85 rounds) | **0.67** | 0.32 | 0.44 |
| best anchor of the round in the top 20, all | **0.18** | 0.13 | – |

- **H1 was confirmed:** 0.61 ≥ 0.39 + 0.10.
- **H2 was rejected:** 0.61 stayed far below 0.90.
- **H3 was confirmed:** 0.18 > 0.13.

**Exploratory addition, not pre-registered:** recall for larger k. [Curves](results/step28/lp_vector_prefilter_curve.json) · [Code](experiments/lp_vector_prefilter_curve.py)

| k | 30 | 40 | 60 | 80 | 120 |
| --- | ---: | ---: | ---: | ---: | ---: |
| kNN | 0.77 | 0.82 | 0.89 | 0.92 | 0.98 |
| priority | 0.52 | 0.56 | 0.72 | 0.80 | 0.89 |
| random | 0.58 | 0.66 | 0.77 | 0.83 | 0.91 |

**Interpretation.**

- **On the hard boards the priority is worse than a random choice.** Its recall@20 was 0.39 against 0.47 for a random choice, and 0.32 and 0.44 in sample C. This explains the result of step 14: `lookahead_top16` left the useful anchors out systematically, not just by chance.
- **The joint pattern of the features carries information** that no single feature gave (steps 20–22). In sample C the recall@20 of kNN was 0.67, of the priority 0.32. Still, the best anchor of the round is in the top 20 of kNN in only 18% of the rounds.
- **This is not enough for a prescreen of 20 anchors.** Reaching 90% recall needs about 60–80 candidates of 230. That would save trial LPs about 3–4 times, not by an order of magnitude.
- **In sample B kNN was not better than a random choice.** These are the boards that lookahead solves. So it is not certain that a prescreen would keep the success exactly where it currently exists.
- **Scope.** Only 9 boards and one seed. The label is the gain of a round, which does not necessarily mean an anchor useful for the certificate (steps 22 and 26). The recorded trajectory is evaluated: if the prescreen chose differently, the next rounds would no longer be observable. The curves for larger k are not pre-registered.

### Decisions

- By the pre-registered criterion **we do not make a real run with the prescreen**, because H2 did not hold.
- The vector direction is not closed: the joint pattern of the features predicts clearly better than the priority in sample C. If a prescreen is considered later, it should be "kNN top 60–80", i.e. a saving of about 3 times. Before that the sample-B problem must be checked, and the anchors actually used in the certificate must be used as the target.
- The priority of step 09 must not be used as a prescreen.

### Open questions

- Does kNN predict better when the target is an anchor used in the certificate? That needs a record of runs together with certificates, for example from the proved boards of steps 26–27.
- Do the effect vectors (\(x_{\text{after}} - x_{\text{before}}\), planned representation 2) predict better than state features?
- Why did kNN not work in sample B? Is the reason the small number of B rounds (37), or that the useful anchors of these boards differ from those of the C boards?

### Reproducibility

- **Commits:**
  - `bbe80807cf8336fa61cc7ed2dc3d044544dc15be`: pre-registration;
  - `fa98df2f5fe52bc4014e21314670f909fa7fa742`: amendment 1;
  - `30b94a7afa48926a067bd5d41249fb31a190c4fc`: features, results and exploratory curves.
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). Computing the features took a few minutes with 9 processes, the analysis a few seconds.
- **Seeds:** scouting seed 0 of the record. The analysis uses no randomness.
- **Artifacts:** [Experiment code](experiments/lp_vector_prefilter.py) · [The record of step 20](results/step20/lp_score_record.jsonl)

```powershell
$env:PYTHONPATH = ".deps"
python lp_vector_prefilter.py features
python lp_vector_prefilter.py analyze
python lp_vector_prefilter_curve.py
```

## 2026-11-29 · 29 · Exact full-model certificates via strict complementarity

**Hypothesis.** In step 27a the wrong weight of the full model was numerically zero on all 22 boards, but no exact dual was obtained for any of them (H2 0/22). The duals were dense and rounding violated the column conditions. A one-off use of an exact LP solver (the exact mode of SCIP 10) did not succeed: the PySCIPOpt 6.3.0 Windows package, 48.3 MB and downloaded with the user's permission, was compiled without the exact mode ("SCIP was compiled without exact solve support") and was removed.

Instead we built the exact certificate ourselves. If the lifted solution \(x^*\) is the unique optimum of the full model, the Goldman–Tucker strict complementarity theorem gives an optimal dual \(y\) with \(A_T^\top y = c_T\) on the support \(T\) of the solution and a strictly positive slack on every other column. Rounding does not break such a dual. After rounding, only the equalities on \(T\) need to be restored exactly. If they hold exactly, then \(b^\top y = (Ax^*)^\top y = c^\top x^* = 0\).

**Method.** [Implementation](sudoku_lp/lp_strict_dual.py) · [Run](experiments/lp_full_sa2_exact.py)

1. **Dual with strict slack.** We solved the LP: maximise \(\delta\) subject to \(A_T^\top y = c_T\), \(A_N^\top y + \delta \le c_N\), \(\lvert y\rvert \le 10^4\), \(\delta \le 1\). The solver was the HiGHS interior-point method without crossover, since an interior point suits this even better than a vertex.
2. **Rounding.** \(y\) was rounded to the grid \(1/2^{32}\).
3. **Restoring the equalities.** We chose \(\lvert T\rvert\) rows \(R\) so that the block \(A[R, T]\) is invertible: the rows touched by an LU with row pivoting. Then we solved \(A[R,T]^\top z = c_T - A_T^\top y_{\text{round}}\) with exact fractions, by sparse elimination in the pivot order of the floating-point LU.
4. **Exact check.** Every equality and inequality was checked with integers. Then came `verify_and_select`, package construction and the standard-library checker.

**Prototype on board no. 196,** made before the pre-registration:

- \(\lvert T\rvert = 1{,}711\) and \(A_T\) had full rank.
- LP with crossover: 2,700 s, smallest slack 1.0.
- LP without crossover: 775 s, smallest slack 9.6, equality residual \(5\cdot10^{-11}\).
- The exact step took 1.8 s.
- One bug had to be fixed on the way: `scipy.linalg.lu(..., p_indices=True)` means \(A = L[p]U\), not \(A[p] = LU\).

**The pre-registration** is in commit `3bb3aa9f88cd17d96f25d0b78a003cc29de5ec8d`.

- **H1.** All 22 boards get an exact certificate that the standard-library checker accepts.
- If a converged LP gives \(\delta \le 10^{-9}\), the solution is not the unique optimum, i.e. a counterexample candidate.
- Settings: 11 workers, time limit 3,600 s.

**Amendment 1** (commit `05b4bf3f56f9f082aa0afdb6fba8643bbd3e871f`) was made when 11 boards of 22 were done and 3 of them had reached the time limit.

- The script wrongly marked the time-limit cases `no_strict_dual: True`. The equality residual of these iterates was about \(5\cdot10^4\), i.e. the LP had not converged. They therefore say nothing about uniqueness.
- The classification was fixed: only a converged LP counts as a counterexample candidate.
- The boards that reached the time limit were later run again into a separate output file: 3 workers, time limit 10,800 s.

**Results.** [First run](results/step29/lp_full_sa2_exact.json) · [Rerun](results/step29/lp_full_sa2_exact_rerun.json) · [Progress 1](results/step29/lp_full_sa2_exact_progress.log) · [Progress 2](results/step29/lp_full_sa2_exact_rerun_progress.log)

| Run | Boards | Proved | Time limit | Error |
| --- | ---: | ---: | ---: | ---: |
| First, 11 workers, 3,600 s (14:22–16:21) | 22 | 12 | 10 | 0 |
| Rerun, 3 workers, 10,800 s (16:22–19:35) | 10 | 10 | 0 | 0 |
| **Total** | **22** | **22** | – | 0 |

- **All 22 boards proved:** no. 11, 97, 101, 103, 141, 162, 177, 187, 196, 197, 203, 205, 214, 218, 221, 251, 257, 284, 318, 339, 360 and 371.
- **The slack LPs** all converged (status `Optimal`). The smallest slack was 1.65–13.8, smallest on board no. 221 and largest on board no. 284.
- **The denominators of the certificates** had 10 digits on every board.
- **The total time per board** was 2,065–3,199 s under the load of 11 workers, and 2,487–3,825 s in the rerun with 3 workers.

**Independent checks.** All 22 packages passed the isolated standard-library checker (`python -I -S`) and the negative controls of step 15. All 22 were PASS, and changed copies were rejected 145 times in total. The models had 47,492–59,396 equations and 23,655–31,008 columns. [Checker log](results/step29/lp_full_sa2_exact_standalone.log) · [Negative controls](results/step29/lp_full_sa2_exact_tamper.log)

**Interpretation.**

- **All 30 budget boards of step 16 are now rigorously decided by the degree-2 Sherali–Adams relaxation.** 8 of them got a sparse search certificate (steps 25 and 26), 22 a full-model certificate. The C-sample boards no. 11, 97 and 101, which no search variant solved, also got an exact certificate.
- **The questions of sufficiency and finding are now rigorously separated.** On these boards the certificate existed all along, but the search did not find it. The phrasing of step 27a, "separated only numerically", is thereby superseded.
- **The full model is a search-free solver for these boards.** If the feasible set of the lift contains only one point in the \(x\) variables, an LP with any objective gives the solution directly. The price is one large LP, about 54,000 × 25,000, and 15–60 minutes.
- **The method is general.** The strict-slack dual, rounding and exact repair of the equalities suit any large LP whose optimum is unique and integral. When the smallest slack is large (here at least 1.65), rounding at \(2^{-32}\) precision breaks nothing.
- **Scope.** The result holds for all 30 boards of a 50-board forum sample after proved preprocessing: strong propagation and proved eliminations. It does not prove that SA-2 decides every 9 × 9 Sudoku.

### Decisions

- The H2 failure of step 27a is superseded. A full-model certificate can now always be obtained when uniqueness holds and the strict-slack LP converges.
- Next: a group-sparse dual on board no. 196. Does this board have a short certificate, i.e. a small sufficient set of anchors, now that we know a certificate exists?
- After that come the covariance-matrix experiments in the agreed order: stability, the candidate score \(s_i\), the spectral trace on the data of 27b and a spectral portfolio.

### Open questions

- How small is the smallest sufficient anchor set of these 22 boards? To check: a group-sparse dual and a deletion filter for an upper bound, indispensable anchors for a lower bound.
- Does the same method solve a larger and harder sample, for example boards with 17 clues or of the `hardest` type?
- Can the slack LPs be sped up, for example with a warm start from the full-model solution or with a smaller box?

### Reproducibility

- **Commits:** `3bb3aa9f88cd17d96f25d0b78a003cc29de5ec8d` (pre-registration and method), `05b4bf3f56f9f082aa0afdb6fba8643bbd3e871f` (amendment 1), `71f90519eda8e8f88d9e20f5a9eba238010d105c` (results and check logs).
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). The machine was an Intel i7-13700K. The packages `forum1106_*_fullstrict_*` are outside Git in the folder `certificates_forum_sample/` and are recreated with the command below.
- **Seeds:** no randomness is used.
- **Source:** strict complementarity, A. J. Goldman and A. W. Tucker, "Theory of linear programming" (1956).

```powershell
$env:PYTHONPATH = ".deps"
python lp_full_sa2_exact.py --output lp_full_sa2_exact.json
python lp_full_sa2_exact.py --output lp_full_sa2_exact_rerun.json --boards 101 197 203 205 214 221 257 339 360 371 --workers 3 --time-limit 10800
python -I -S verify_adaptive_certificate.py certificates_forum_sample\forum1106_196_fullstrict_certificate.json
python -I -S check_verifier_tamper.py certificates_forum_sample\forum1106_196_fullstrict_certificate.json
```

## 2026-11-29 · 30 · Searching for a short certificate and the stability of the covariance

### 30a · Group-sparse dual on board no. 196

**Hypothesis.** Board no. 196 has an exact certificate in the full model (step 29), but no lookahead variant found it. We checked whether the same certificate is also available with a small anchor set that stays within the 48-anchor limit of the search. The pre-registration is in commit `7d5ce8d38aeabf8e4eac67c4f677efd00b6d7094`.

- **H1.** Some round finds a set with at most 48 anchors whose model has an exact zero certificate.

**Method.** Among all optimal duals we minimised a weighted sum of anchor-based quantities:
\[
\min \sum_a w_a t_a \quad\text{subject to}\quad A_T^\top y = c_T,\; A_N^\top y \le c_N,\; \lvert y_r\rvert \le t_{\text{anchor}(r)} .
\]
This is a convex surrogate of the number of anchors. Base rows were not penalised. The solver was the HiGHS interior-point method with crossover. The weights were all 1 in round 0, and \(w_a = 1/(t_a + 10^{-3})\) in later rounds. There were up to three rounds. [Code](experiments/lp_group_sparse_dual.py)

**Amendment 1** (commit `7c46d5b9682f0971ee08b77802a8c4e08a02d928`). In the first attempt round 0 gave 220 anchors in 2,171 seconds. Then the script started checking the submodel of 220 anchors, which is almost the full model, without a time limit. At the user's request the run was stopped. The amendment:

- the submodel check is skipped if the set has more than 48 anchors, because H1 concerns only sets with at most 48 anchors;
- the \(y\) and \(t\) of every round are stored at once;
- round 0 was redone.

The 36 minutes of the first attempt were lost. [Log of the first attempt](results/step30/lp_group_sparse_dual_196_attempt1.log)

One bug also had to be fixed on the way: a bash heredoc turned `\n` into a real newline and the script did not compile. It was fixed before the commit.

**Results.** [Results](results/step30/lp_group_sparse_dual_196.json) · [Progress](results/step30/lp_group_sparse_dual_196_progress.log)

| Round | Anchors \(t_a > 10^{-6}\) | \(t_a > 0.1\) | \(t_a > 1\) | LP time |
| --- | ---: | ---: | ---: | ---: |
| 0 (\(w = 1\)) | 220 | 212 | 121 | 2,159 s |
| 1 | 172 | 150 | 92 | 1,420 s |
| 2 | 135 | 109 | 81 | 704 s |

Round 0 of the rerun repeated the result of the first attempt, 220 anchors. **H1 was rejected:** no round gave a set with at most 48 anchors.

**Interpretation.**

- The \(y\) of every round is an optimal dual of the full model that uses only the rows of the anchors of set \(S\). Therefore \(S\) is a **numerically** sufficient anchor set. The upper bound of the certificate size of this board is thus about **135 anchors of 232**. An exact certificate for the 135-anchor model was not made, because the check was skipped under the amendment.
- The reweighting reduced the set by about 22% per round, so the bound has not yet stabilised. More rounds could reduce the set further. The pre-registration limited it to three rounds.
- The dual weight is spread evenly. Even in round 2, 81 anchors still have \(t_a > 1\).
- **How to read it:** this surrogate did not find a short certificate. That does not prove that no short certificate exists. That would need a lower bound, for example a full-model test with each anchor removed (indispensable anchors).
- On this board lookahead reached 23–34 anchors. If the real need is in the tens of anchors above 48, the search could not reach a certificate with the present limit.

### 30b · Effective dimension of the covariance (descriptive)

**Question**, written down before the run (commit `b8a20da`): is the uncertainty of the intermediate relaxations concentrated in a few directions, and does it differ between board no. 219 with a short certificate and board no. 196 with a probably long certificate?

**Method.** On both boards the anchor sequence of the `ids` run of step 26 was followed. After 0, 5, 10, 15 and 20 anchors the model was solved with 32 random Gaussian objectives. The null model of isotropic noise was 32 Gaussian points in the same space. [Code](experiments/lp_covariance_dimension.py) · [Results](results/step30/lp_covariance_dimension.json)

**Results.**

| | Participation ratio | Top-5 share | Largest principal angle 16 vs 16 |
| --- | ---: | ---: | ---: |
| no. 219 (0–10 anchors) | 16.1 | 46% | 88–90° |
| no. 196 (0–20 anchors) | 15.7–16.3 | 45–46% | 84–90° |
| isotropic noise | 27.3 | 26% | 89° |

On board no. 196 the total variation fell from 11.9 to 9.7 over 20 anchors.

**Interpretation.** The uncertainty is more concentrated than in isotropic noise, i.e. there is structure. But there was no difference between the boards, so the effective dimension does not predict the length of the certificate. With a sample of 16 points the top-5 subspace is unstable.

### 30c · Stability of the covariance by sample size (descriptive)

**Question**, written down before the run (commit `9fa1397`): which quantities derived from the covariance stabilise as the sample grows? The user proposed measuring eigenvectors, the subspace, candidate scores and the spectrum separately. We compared two independent samples of size n = 16, 32, 64 and 128. The states were board no. 219 after 0, 5 and 10 anchors and board no. 196 after 0, 10 and 20 anchors. The comparison was an isotropic null model. [Code](experiments/lp_covariance_stability.py) · [Results](results/step30/lp_covariance_stability.json)

**Results** (ranges over the states):

| Quantity | n = 16 | n = 128 | Null model |
| --- | --- | --- | --- |
| Candidate variance \(C_{ii}\), Spearman | 0.56–0.68 | **0.88–0.94** | ≈ 0 |
| Spectral score \(s_i\) (k = 5), Spearman | 0.47–0.65 | 0.75–0.88 | ≈ 0 |
| Top-20 overlap, \(C_{ii}\) | 2–8 / 20 | 13–14 / 20 | – |
| Relative difference of the top-10 eigenvalues | 0.09–0.14 | 0.04–0.05 | – |
| Smallest principal angle (top 5) | 33–48° | 19–26° | 74–79° |
| Fifth principal angle (top 5) | 83–89° | 65–88° | 86–89° |
| \(\lvert\cos\rvert\) of the first eigenvector | 0.01–0.50 | 0.55–0.74 | – |

**Interpretation.**

- **The most stable quantity is the ranking of candidates by variance.** With 128 points the Spearman correlation between two samples is 0.88–0.94. The simple variance \(C_{ii}\) is more stable than the spectral score \(s_i\).
- **The spectrum is stable already with 16 points.**
- **Directions stabilise slowly.** With 128 points the first 2–3 directions are fairly certain (smallest angles 19–26°), but the 4th and 5th directions stay unstable. The |cos| of the first eigenvector also stays in the range 0.55–0.74, which points to a small eigenvalue gap.
- The user's prediction held: single directions jump around, but the ranking of candidates is stable. Board no. 196 is slightly less stable than board no. 219.
- **Scope:** two boards, three states each. On board no. 219 states 0 and 5 are almost identical.

### Decisions

- The result of the short-certificate search on board no. 196 is that the upper bound is about 135 anchors (numerically). The certificate seems to be long, but we do not yet have a lower bound.
- The user noted that the goal is computational cost, not the number of anchors. On the hard boards the full model as one LP (2–25 minutes) is currently faster than lookahead. The next candidate is **doubling**: anchors are added by a cheap ranking in sizes 32 → 64 → 128 → all, one LP per size. For the ranking the most stable cheap quantity fits, the candidate variance \(C_{ii}\) from 64–128 points.
- Adaptive covariance estimation, where the next LPs are solved in the ± directions of the principal components, stays in the plan in case directions are needed for scouting.

### Open questions

- Do more reweighting rounds reduce the sufficient set of board no. 196 below 100 anchors? Can an exact certificate be obtained for the 135-anchor set?
- What is the lower bound of indispensable anchors on board no. 196?
- Does doubling with the \(C_{ii}\) ranking solve the hard boards faster than the full model and the easy boards faster than lookahead?

### Reproducibility

- **Commits:**
  - `7d5ce8d38aeabf8e4eac67c4f677efd00b6d7094`: 30a pre-registration;
  - `7c46d5b9682f0971ee08b77802a8c4e08a02d928`: 30a amendment 1;
  - `b8a20da` and `c406e4b`: 30b;
  - `9fa1397` and `2b1ca23`: 30c;
  - `358f05ed6b2a4b0400c3c85e5fc9298d821a3b80`: 30a results.
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). The machine was an Intel i7-13700K. 30b and 30c ran at the same time as 30a, each on one core.
- **Seeds:** 30b uses Gaussian directions with seeds 0–31. 30c uses seeds 0–127 and 1000–1127, with the sample size as the seed of the null model.

```powershell
$env:PYTHONPATH = ".deps"
python lp_group_sparse_dual.py --board 196 --output lp_group_sparse_dual_196.json
python lp_covariance_dimension.py
python lp_covariance_stability.py
```

## 2026-11-29 · Planned research direction · Diverse anchor choice with the Schur complement

This is a planned direction, not an experiment carried out. The user proposed it during step 31a. No new experiments are started today. The next experiment starts only after the current jobs have finished and the active processes have been checked. Heavy experiments are not run in parallel by default.

### Motivation

- **Step 30c:** the candidate variance \(C_{ii}\) and the spectral score \(s_i\) give a stable ranking, Spearman 0.88–0.94 with 128 points.
- **Step 31a**, preliminary results: the stable ranking was not useful. With 128 anchors the random ranking and the priority reached an exact certificate, including on board no. 196 with its long certificate. With the \(C_{ii}\) and \(s_i\) rankings the point stayed fractional at 128 anchors on boards no. 219 and 274, and the scouting LP of the full model reached the time limit under load.
- **A possible explanation:** candidates with large variance are correlated and describe the same degrees of freedom, so their set is large but redundant. This fits the observation of step 19 that the joint effect of anchors is often redundant.

**Hypothesis.** The off-diagonal information of the covariance makes it possible to build a more diverse anchor set, more useful for the certificate, without trial LPs.

### Method: greedy Schur complement (pivoted Cholesky)

Start with \(R^{(0)} = C\). At every step the candidate with the largest residual variance is chosen, \(a_t = \arg\max_{i \notin S} R^{(t)}_{ii}\), and the residual matrix is updated:
\[
R^{(t+1)} = R^{(t)} - \frac{R^{(t)}_{:,a_t} R^{(t)}_{a_t,:}}{R^{(t)}_{a_t a_t}}.
\]

This is a greedy maximisation of the determinant of a principal submatrix of the covariance, i.e. the choice of a diverse set.

### Limitations

- Adding an SA-2 anchor is not the same as fixing a candidate. The Schur complement is a heuristic estimate of redundancy, not a guarantee of the effect of an anchor.
- Correlation does not prove redundancy for the certificate.
- The rank of a covariance computed from \(m\) points is at most \(m-1\). With 128 points the rank is exhausted **exactly at the 128-anchor stage of doubling**. So before the experiment either \(m \ge 256\) points or a regularisation \(C + \varepsilon I\) with a fallback rule must be fixed.
- The stability of \(C_{ii}\) does not guarantee the stability of the Schur complements or of the resulting ranking.
- A greedy choice does not guarantee a global optimum.

### A cheap diagnostic check before solving

The LP points of steps 30c and 31a were not stored. They must be recomputed: 128–256 small LPs per board on the base model, a light single-core job.

**Rankings compared** for the first 16, 32, 64 and 128 anchors:

- random;
- the priority of step 09;
- \(C_{ii}\);
- \(s_i\);
- pivoted Cholesky;
- **an extra control: stratified random choice.** This is a random ranking that spreads the anchors evenly over the cells, rows, columns and boxes. The success of the random ranking may come simply from covering the board evenly, not from statistical independence. This control separates the two explanations.

**Measures:**

- the mean absolute pairwise correlation;
- the share of strongly correlated pairs;
- the distribution over cells, rows, columns and boxes;
- the covered and the remaining variance;
- the stability of the ranking between independent point samples.

### Integration with doubling

If the diagnostics give a reason to continue, the ranking `cholesky` and, if possible, `stratified` are added to the file `lp_doubling.py`. The rest stays the same: growing 32 → 64 → 128 → all, the same scouting, solving and certification. The known solution, the certificates of other boards and training data are not used.

**Initial hypotheses**, whose exact thresholds are fixed in the pre-registration:

- **H1.** Cholesky reduces statistical redundancy compared with \(C_{ii}\).
- **H2.** Cholesky reaches an exact certificate with a smaller anchor set than \(C_{ii}\) on at least some boards.
- **H3.** The total cost of Cholesky is smaller, or its success larger, than that of the random ranking with the same budget. This is the practically most important hypothesis.

**Measures:**

- the total computation time, including the covariance LPs;
- the number of LP calls;
- the time to find the solution and to the exact certificate;
- the first sufficient anchor set;
- the model size;
- the number of boards proved;
- the jobs that reached the time limit;
- the peak memory.

Every certificate is checked with the independent exact checker.

The doubling experiment should avoid the design flaw of step 31a: the scouting LP of the full model had too small a time limit under load. It should also use measures that do not depend on the load, such as the model size and the number of LP calls.

### Principle

The goal is the smallest computational cost to a correct and exactly checkable result, not the smallest anchor set. Cholesky must compete with a simple random ranking. If the random ranking is as successful and cheaper, that is also a valuable result.

### Addendum: first test the explanation (at the user's insistence)

Before building the Cholesky ranking we must check whether redundancy explains the failure of the \(C_{ii}\) ranking at all. The competing explanations give different predictions:

| Explanation | Prediction |
| --- | --- |
| a) correlation, i.e. redundancy | the mean pairwise \(\lvert\text{corr}\rvert\) of the \(C_{ii}\) top 128 is clearly larger than that of a random set of 128 |
| b) poor coverage | the \(C_{ii}\) anchors cluster in a few cells and units, the random ones do not |
| c) low-variance anchors are needed | the reversed ranking (smallest \(C_{ii}\) first) works at least as well as random |
| d) chance | the random ranking with other seeds also fails at 128 anchors |

**Order of the diagnostics:**

1. Without large LPs: the correlation and coverage of the same sets from points of the base model. This checks explanations a and b.
2. The 128-anchor model in four variants: \(C_{ii}\) high, \(C_{ii}\) low, random with several seeds and stratified random. The integrality and the wrong weight of the scouting point are measured. This checks explanations c and d.

The Cholesky ranking is built only if explanation a is confirmed and explanations c and d are not.

## 2026-11-29 · Audit of the certificates and the experiment code

**Hypothesis.** The main results of the project must be checkable from the original Sudoku clues and the archived artifacts. We check separately whether a certificate is mathematically valid, whether it belongs to the sample, and whether the experiment code supports the conclusions about performance and heuristics.

**Method.** We reviewed the base model, the second-degree Sherali–Adams model with equalities, the anchor constraints, the conditional elimination, the construction and checking of the exact dual, and the selection, measurement and resume logic of the later experiments. For the Forum1106 sample we compared the 50 board numbers with the selection seed and the clues of every board with the archived result. The standalone checker of the certificate packages built the matrices from the clues and candidate domains and checked the dual with rational numbers without an LP solver. On five conditional boards we recomputed the certificates of the eliminations and checked the rational bound of every batch before changing the domains. We reproduced step 06 and repeated the early check scripts. We also ranked the candidates of step 20 over completed rounds only, and computed, next to the hit rate of the vector prescreen of step 28, the coverage of the useful candidates. We checked the syntax of all 54 Python files in the project root folders.

**Results.**

- In the Forum1106 sample we proved the uniqueness of exactly **50/50 boards**. Five boards closed with conditional elimination, 15 got a sparse certificate in the first pass, eight a sparse certificate in the follow-up and 22 a full-model certificate. In the original run of no. 62 the 24-anchor sequence was kept, but the dual multipliers were not stored. Solving the fixed model gave 1470 non-zero multipliers. The new certificate passed the standalone check, and the multipliers are in [the audit report](results/audit/audit_forum_certificates.json). The check of the four earlier certificate packages in the root folder also passed.
- The rerun of step 06 gave JSON identical to the stored one. All 12 previously unsolved control boards were fully determined, with 754 added candidate eliminations and 430 fixed cells. The early checks confirmed the 4 × 4 count of 13,579,680 uniquely solvable clue sets, the 40 boards of the base experiment, and the rule check in 810 units. Among the 102,242 stored intermediate scouting points there was no dual objective value that exceeded the final optimum by more than 1e−7.
- The `no_strict_dual` of step 29 can arise from the ±10,000 range of the dual multipliers even when a strict dual exists for the unbounded model. In a small analytically solvable control LP we got a slack of 0 with this multiplier bound and a slack of 1 with the bound ±20,000. All ten entries of the original JSONL marked `no_strict_dual` at the time were time limits. This earlier status error is documented in step 29. Rerunning the ten time-limited boards into the same output would leave all ten unrun because of the resume logic. In the archive the rerun was made into a separate output, and the exact certificates passed the audit.
- The ranking analysis of step 20 counted six unfinished rounds where the whole candidate set had not been evaluated. With completed rounds only, the strict top-20 hit rate of S1 changed 54/117 → 54/111 and the top-10 hit rate of S2, taking the tie rule into account, 27/128 → 26/122. The decision of step 20 not to continue the two-stage filter stands. The kNN top 80 of step 28 found at least one useful candidate in 91.8% of the rounds and covered, as the arithmetic mean over rounds, 51.0% of all useful candidates. The script of the larger-`k` curve does not apply the `valid` filter of the repeat check. All boards of this artifact were valid. [Computation report](results/audit/audit_experiment_diagnostics.json)

**Interpretation.** The feasibility of a complete legal solution proves that a solution exists. An exactly feasible dual bounds the total weight of wrong candidates by zero and proves uniqueness, because every other solution satisfying the Sudoku would give a feasible lift with positive wrong weight. This conclusion holds for the audited boards. On the basis of a numerical residual of zero, a time limit or a bounded dual optimum, the question remains open. The audit did not measure performance again and does not prove general sufficiency for 9 × 9.

**Decisions.** We stored the audit scripts and outputs. Fixes of the experiment code were left out of this review. The audit did not change the files of the follow-up experiment of no. 196. When interpreting production results, the state of a certificate is separate from the state of the solver and from the hit rate of the heuristics.

**Open questions.** An independent archive should contain complete certificate packages or recoverable certificates for every successful run. The resume logic needs a test where a time-limited job is started again with the same output. A second-degree counterexample would need a uniquely solvable board together with an exactly feasible fractional point with positive wrong weight.

**Reproducibility.** The audited source state is `d512840`. The check scripts and outputs are in commit `7395d80a10d5f6f43459256bceab8d4e9348d9a8`. Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1 and highspy 1.16.0. Seed of the Forum1106 sample `20261128`; other computations use stored or deterministic inputs. We checked the composition of the sample from the local artifact. The checksum of the original TDoku ZIP archive was not recomputed this time. The existing Forum1106 certificate packages must be placed in the folder `certificates_forum_sample`.

```powershell
$env:PYTHONPATH = '.deps'
$env:OPENBLAS_NUM_THREADS = '1'
python -B audit_forum_certificates.py --output audit_forum_certificates.json
python -B audit_experiment_diagnostics.py --output audit_experiment_diagnostics.json
python -B lp_experiment_quadratic_9x9.py
python -B verify_unique_counts.py
python -B verify_lp_9x9.py
python -B verify_lp_rules_9x9.py
Get-ChildItem -File -Filter '*certificate.json' | ForEach-Object {
    python -I -S -B verify_adaptive_certificate.py $_.FullName
}
```

## 2026-11-29 · 31 · Model doubling and the continued reweighting on board no. 196

Both experiments were pre-registered in commit `e7bdaa2f09262fd822861e184eeb7dee83412868`, and they **ran at the same time**: 10 doubling workers and one reweighting process. As a result the times in both experiments are about 2–3 times longer because of the load. The user pointed this out, and from now on heavy experiments are not run at the same time. Below, times are compared only within the same run, and load-independent quantities are used as well: the number of anchors, the model size and the number of LPs.

### 31a · Doubling with a cheap ranking

**Hypothesis.** After step 30 the user restated the goal: what matters is the computational cost, not a small anchor set. We checked whether a one-off cheap ranking and geometric growth of the model (32 → 64 → 128 → all) replace thousands of trial LPs.

- **Rankings**, all computed on the base model without anchors: random (`Random(0)`), the priority of step 09 at the scouting point of seed 0, the variance \(C_{ii}\) and the spectral score \(s_i\). For the last two, 128 LPs with random objectives were solved.
- **At every size:** one scouting LP. If the point was integral, a uniqueness LP followed. If the wrong weight was zero, an exact certificate was built.
- **Boards:** no. 219, 274 and 343 with short certificates; no. 196 and 218 with long certificates.
- **H1.** On at least two boards with a short certificate, \(C_{ii}\) reaches an exact certificate with at most 128 anchors, faster than the random ranking and the priority.
- **H2.** On at least one board with a long certificate, some ranking reaches an exact certificate with at most 128 anchors.

[Code](experiments/lp_doubling.py) · [Results](results/step31/lp_doubling.json) · [Progress](results/step31/lp_doubling_progress.log)

**Two design flaws found during the run, not corrected in the pre-registration:**

1. **The zero threshold was too strict.** The wrong weight counted as zero only if it was \(\le 10^{-9}\). The interior-point method with crossover gives noise of the order of \(10^{-9}\)–\(10^{-8}\). In steps 27 and 29 the threshold was \(10^{-6}\), and every such case turned out to be exactly zero. Because of this flaw no certificate was made at 128 anchors in four runs: the random ranking of no. 218 and 274 (\(1.1\cdot10^{-9}\) and \(3.3\cdot10^{-9}\)) and the priority of no. 219 (\(3\cdot10^{-9}\)). These runs moved on to the full model. In two runs the wrong weight is unproved in the full model too because of the same threshold.
2. **The time limit of 3,600 s for the scouting LP of the full model was too small under load.** Eight \(C_{ii}\) and \(s_i\) runs reached this time limit in the scouting LP of the full model. They are stored as errors and did not abort the run.

**Results at 128 anchors.** These are independent of both flaws: whether the point is integral and how large the wrong weight is.

| Board | random | priority | \(C_{ii}\) | \(s_i\) |
| --- | --- | --- | --- | --- |
| no. 219 | 0, **certificate** | \(3\cdot10^{-9}\) (≈ 0) | fractional | fractional |
| no. 274 | \(3\cdot10^{-9}\) (≈ 0) | 0, **certificate** | fractional | fractional |
| no. 343 | **37.2** | 0, **certificate** | fractional | fractional |
| no. 196 | 0, **certificate** | 0, **certificate** | fractional | fractional |
| no. 218 | \(1\cdot10^{-9}\) (≈ 0) | 0, **certificate** | **44.0** | **39.1** |

At 32 and 64 anchors the point was integral in no run.

| Ranking | Numerically sufficient with 128 anchors (threshold \(10^{-6}\)) | Exact certificate with 128 anchors | Times when the certificate came at 128 anchors |
| --- | ---: | ---: | --- |
| priority | **5 / 5** | 4 | 387–853 s |
| random | 4 / 5 | 2 | 626–884 s |
| \(C_{ii}\) | 0 / 5 | 0 | – |
| \(s_i\) | 0 / 5 | 0 | – |

- **H1 was rejected.** \(C_{ii}\) found no solution at 128 anchors on any board, except no. 218, where the wrong weight was 44.
- **H2 was confirmed.** On board no. 196 the random ranking (626 s) and the priority (853 s) made a certificate with 128 anchors. On board no. 218 the priority did (692 s).
- The exact certificate on the 128-anchor model (29,000–30,000 rows) always came from the strict-slack method. Direct rationalisation did not work. Making the certificate took 250–720 s and was the larger part of the total time.

**Interpretation.**

- On board no. 196, which no lookahead variant solved, doubling gave an exact certificate **without a single trial LP**, with 3 + 1 large LPs and an exact step, i.e. on a 128-anchor model with 29,416 rows. The full model has 52,216 rows.
- **The priority of step 09 worked best.** In step 28 it was worse than a random choice in recall@20 as a prescreen. These two results do not conflict. Step 28 asked whether the best anchor of a round is among the first 20. Here the question is whether about 55% of the anchors form a sufficient model. Sufficiency of a large set and finding the best anchor need different properties.
- **The random ranking is not always sufficient.** On board no. 343 the wrong weight with 128 random anchors was 37.2.
- **The variance-based ranking was clearly the worst.** The 128 anchors with the largest variance gave no solution or certificate on any board; on board no. 218 the wrong weight remained at 44. The reason is unknown. The planned diagnostics must separate correlation, poor coverage, the need for low-variance anchors, and chance. See the previous planned entry.
- **Scope:** five boards, one seed per ranking, times under load.

### 31b · Continued reweighting on board no. 196

**Method.** At the user's request the reweighting of step 30a was continued from the weights of round 2, rounds 3–5, with an exact check of the last set regardless of its size. Amendment 2 to the script of step 30a, same commit `e7bdaa2`. [Results](results/step31/lp_group_sparse_dual_196_cont.json) · [Progress](results/step31/lp_group_sparse_dual_196_cont_progress.log)

**Results.**

| Round | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| anchors | 220 | 172 | 135 | 109 | 92 | **83** |

The LPs of rounds 3–5 took 1,670 s, 2,019 s and 1,138 s under load.

Round 5 gave a model with 83 anchors, of size 19,156 × 14,890. Its wrong weight was \(-7\cdot10^{-11}\), and the exact certificate came from the strict-slack method: \(\lvert T\rvert = 808\), smallest slack 4.2. The package `forum1106_196_groupsparse83_certificate.json` passed the isolated standard-library checker and the negative controls (PASS).

**Interpretation.** **83 anchors suffice rigorously on board no. 196.** This is an upper bound, not the size of the smallest set. The convex surrogate and the greedy reweighting do not guarantee the optimum, and the smallest sufficient set may be considerably smaller (the user's correction). The decrease slowed down from round to round: 22%, 19%, 16%, 10%. Something can be said about the size of the smallest set only on the basis of a lower bound, for example from a test of indispensable anchors.

### Decisions

- On the hard boards **doubling with the priority** is currently the best candidate for a practical solver: 5/5 boards were numerically sufficient with 128 anchors.
- Two things must be fixed before a repeat experiment: the zero threshold \(10^{-6}\) and the time limit of the full-model LP. The three cases left unproved because of the threshold can be proved exactly separately, one at a time, when nothing else is running.
- Before the Schur-complement ranking the planned diagnostics must be made: why did \(C_{ii}\) fail?

### Open questions

- What distinguishes the priority set of 128 from the \(C_{ii}\) set of 128: coverage, correlation or the share of fixed candidates?
- Would a 96-anchor stage between 64 and 128 reduce the cost?
- What is the lower bound of the smallest sufficient set of board no. 196?

### Reproducibility

- **Commits:** `e7bdaa2f09262fd822861e184eeb7dee83412868` (pre-registration and amendment 2), `629f857c617c2b972c7ad558e96e4de24e1fe9c1` (results).
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). The machine was an Intel i7-13700K.
- **Seeds:** random ranking `Random(0)`, scouting `Random(0)`, covariance points with Gaussian seeds 0–127.

```powershell
$env:PYTHONPATH = ".deps"
python lp_doubling.py --output lp_doubling.json
python lp_group_sparse_dual.py --board 196 --output lp_group_sparse_dual_196_cont.json --continue-from lp_group_sparse_dual_196_round2.npz --first-round 3 --rounds 3 --certify-last
python -I -S verify_adaptive_certificate.py certificates_forum_sample\forum1106_196_groupsparse83_certificate.json
```

## 2026-11-29 · Audit addendum · The 83-anchor certificate of board no. 196

**Hypothesis.** The 83-anchor package completed at the end of step 31b proves the uniqueness of the same sample board that the main part of the audit checked with the full model.

**Method.** We compared the clues and the solution of the package with the original Forum1106 run, and the anchor labels of the product rows of the certificate with the anchor labels of the last round of step 31b. We ran the exact standard-library checker in isolated mode. No large LPs or reweighting were run again.

**Results.** The clues and the solution matched, and the 83 distinct anchors used in the certificate matched the set of the last round. The checker confirmed 301 propagation eliminations and one conditional elimination, and the rational dual certificate of a model with 19,156 equations and 14,890 variables.

**Interpretation.** 83 is a checked upper bound on the number of anchors sufficient for this board. The times measured in the same experiment and the size of the smallest possible set need separate evidence.

**Decisions.** The audit's conclusion also covers the last certificate of step 31b. The original package and the experiment results were left unchanged.

**Open questions.** The size of the smallest sufficient set, and how well the choice that led to 83 anchors generalises to other boards.

**Reproducibility.** Experiment results commit `629f857c617c2b972c7ad558e96e4de24e1fe9c1`. Python 3.12.14, only the standard library and the existing certificate package. The check used no randomness. Sources of the comparison: [Forum1106](results/step16/lp_forum_sweep.jsonl) and [the results of step 31b](results/step31/lp_group_sparse_dual_196_cont.json).

```powershell
python -I -S -B verify_adaptive_certificate.py certificates_forum_sample\forum1106_196_groupsparse83_certificate.json
```

## 2026-11-29 · Fixes · Four findings of the Codex code review

Codex reviewed the code and found four problems. We checked all four against the code and the data, and all of them held. No exact certificate published earlier changes because of them. The fixes are in commit `2e972b2424df4c009810a344f4b4131226d68725`.

1. **The box-bounded strict-slack dual (steps 29 and 31).** When the dual is bounded by the box \(\lvert y\rvert \le 10^4\), \(\delta = 0\) means only that the box contains no strictly complementary dual. It does not prove non-uniqueness. The sentence of the step 29 pre-registration "\(\delta \le 0\) → counterexample candidate" was therefore logically wrong. We checked this on the 13-anchor certificate model of board no. 219:
   - box \(10^2\): the LP is infeasible;
   - box \(10^4\): \(\delta = 0.0025\);
   - box \(10^6\): \(\delta = 1\).

   An LP with free variables was not a solution, because the interior-point method without crossover answered "infeasible" for the same model. **Fix:** `strict_slack_dual_robust` enlarges the box step by step (\(10^4\), \(10^6\), \(10^8\)). If even the largest box gives no positive \(\delta\), the result is marked `inconclusive_at_bound`, not a counterexample. The rounding denominator of the exact step now shrinks automatically, so that larger values of \(y\) do not cause an int64 overflow. All 22 boards of step 29 had \(\delta \approx 1\), so their results do not change.
2. **A rerun with the same output skipped time-limited jobs.** Four scripts read every entry of the JSONL file as finished, including errors and time limits. In step 29 we used a separate output for the rerun, so the results were not affected. **Fix:** a new helper module `lp_resume.py`. Every script decides itself when a job is finished, unfinished jobs are run again, and the final output keeps the last entry of every key. Check on the first run of step 29: the 12 proved boards are skipped and the 10 time-limited boards are run again.
3. **The analysis of step 20 read in 6 broken rounds.** The record had 195 rounds with trial LPs, of which 6 broke off because of the budget before an anchor was chosen. We fixed the same error for step 28 with an amendment, but it did not reach the analysis of step 20. **Fix:** `scored_rounds` leaves these rounds out. The new analysis is in the file [lp_score_stability_corrected.json](results/step20/lp_score_stability_corrected.json); the original file is kept. Examples of the changes:
   - S1 top-20 strict hit rate 46.2% → 48.6%;
   - S2 (m = 10) strict hit rate 19.5% → 20.5%;
   - Q1 median 0.608 → 0.598.

   All three decision rules H1–H3 stay the same. Lazy and two-stage evaluation are still not adopted.
4. **A successful experiment stored only the status of the certificate.** For example the certificate of board no. 62 (step 25) had to be rebuilt from the anchor sequence. `lp_doubling.py` of step 31a checked the certificates but did not store them. So the 128-anchor certificates of step 31a for boards no. 196, 218, 274 and 343 were checked (`verify_and_select`), but cannot currently be checked again without solving the LP again. **Fix:** a successful stage now stores the dual and the anchors and builds a package, which the standard-library checker reviews at once. Check: the job board no. 343 with the priority, run alone, stored the certificate `forum1106_343_doubling_priority_128_certificate.json` (29,416 × 22,530), and the isolated checker confirmed it. **Side observation:** this job took 140 s when run alone, 387 s under the load of step 31a. This confirms that the load slows things down about 2.8 times.

In addition we already noted in step 31 that the zero threshold \(10^{-9}\) in the file `lp_doubling.py` was too strict. That has not been fixed yet. The threshold must be changed to \(10^{-6}\) before the next doubling experiment.

## 2026-11-30 · 32 · Why the variance ranking failed in doubling

**Hypothesis.** In step 31a the first 128 anchors of the \(C_{ii}\) and \(s_i\) rankings gave a sufficient model on none of the five boards, although the priority (5/5) and the random ranking (4/5) did. Before building the Schur-complement ranking we checked, at the user's request, whether redundancy explains this result at all. The pre-registration is in commit `d8449ed`. Before it, the zero threshold of doubling was changed to \(10^{-6}\) (commit `f457d19`).

| Explanation | Pre-registered criterion |
| --- | --- |
| a) correlation | the mean \(\lvert\text{corr}\rvert\) of the \(C_{ii}\) set exceeds that of the random seed-0 set by at least 0.05 on at least 4 boards of 5 |
| b) coverage | the \(C_{ii}\) set covers fewer cells than the random one on at least 4 boards of 5 |
| c) low-variance anchors are needed | the reversed ranking (smallest \(C_{ii}\) first) is sufficient on at least 3 boards of 5 |
| d) chance | the random ranking is sufficient in fewer than 70% of the 25 (board, seed) pairs |

**Method.** The boards were the same as in step 31a: no. 219, 274, 343, 196 and 218. On the base model 128 LP points with Gaussian objectives were computed. Rankings:

- \(C_{ii}\) high and low;
- priority;
- random, seeds 0–4;
- stratified random, seeds 0–2: the cells are visited in a random cycle.

Part 1 computed the statistics of the first 128 anchors of every ranking. Part 2 solved the scouting LP of the 128-anchor model and, if the point was integral, the uniqueness LP too. **Sufficient** means an integral point and a wrong weight of at most \(10^{-6}\). Part 2 ran alone, with 10 workers, 55 jobs in total and no errors. [Code](experiments/lp_ordering_diagnostic.py) · [Part 1](results/step32/lp_ordering_diagnostic_stats.json) · [Part 2](results/step32/lp_ordering_diagnostic_solve.json)

**Results, part 1** (ranges over the five boards):

| Set (128 anchors) | Mean \(\lvert\text{corr}\rvert\) | Cells | Units |
| --- | --- | --- | --- |
| \(C_{ii}\) high | 0.132–0.147 | 56–57 | 165–173 |
| priority | 0.124–0.140 | 45–56 | 147–167 |
| random | 0.108–0.127 | 53–60 | 157–173 |
| stratified | 0.111–0.132 | 58–60 | 159–173 |
| \(C_{ii}\) low | 0.094–0.113 | 52–55 | 134–164 |

**Results, part 2:**

| Ranking | Sufficient |
| --- | ---: |
| \(C_{ii}\) low | **5 / 5** |
| priority | 5 / 5 |
| random | 23 / 25 |
| stratified random | 13 / 15 |
| \(C_{ii}\) high | **0 / 5** |

Failures outside the \(C_{ii}\) high ranking:

- no. 219, random seed 3: the point remained fractional;
- no. 343, random seed 0: wrong weight 37.2;
- no. 343, stratified seed 0: wrong weight 42.2;
- no. 343, stratified seed 2: wrong weight 42.6.

**Assessment of the hypotheses:**

- **H_a was rejected.** The \(C_{ii}\) set is indeed slightly more correlated than the random one on every board, but the difference is only 0.016–0.030.
- **H_b was rejected.** The \(C_{ii}\) set covers fewer cells than the random one on only two boards of five.
- **H_c was confirmed.** The reversed ranking was sufficient on all five boards.
- **H_d was rejected.** The random ranking was sufficient in 23 cases of 25 (92%), so the result of step 31a was not chance.

**Correlation and sufficiency**, a descriptive analysis on all 55 sets: leaving out the \(C_{ii}\) high ranking, the mean \(\lvert\text{corr}\rvert\) of the failed sets is 0.115 and that of the sufficient ones 0.117. **Correlation does not predict sufficiency.**

**Exploratory addition, not pre-registered.** We checked how many of the board's 40 lowest-variance candidates are in each set. [Code](experiments/lp_ordering_lowvar_check.py) · [Results](results/step32/lp_ordering_lowvar_check.json)

- \(C_{ii}\) high: **0** of 40 on every board;
- \(C_{ii}\) low: 40;
- priority: only **8–13**, but it was sufficient 5/5;
- random and stratified: 15–27 in the sufficient sets, 18–19 in the failed ones.

**Interpretation.**

- The \(C_{ii}\) ranking did not fail because of redundancy or poor coverage. Its 128 anchors **completely leave out** the low-variance candidates of the base relaxation, i.e. those whose weight hardly changes across random LP points. When these anchors are entirely missing, the model is not sufficient. When there are at least a few of them (8–13 in the priority), the model is sufficient. Their number does not, however, predict sufficiency for random sets: the failures lie within the range of the successes. So the absence of low-variance anchors alone does not explain everything.
- A possible mechanism, not checked: the product rows of low-variance candidates tie stable quantities to uncertain ones and therefore carry a large part of the information in the certificate. This can be checked with the distribution of the dual weights of the certificates of steps 29–31 by \(C_{ii}\).
- **The motivation for the Schur complement is gone.** Diversity, i.e. low correlation, does not predict sufficiency, and the Schur complement would consistently choose candidates with large residual variance, i.e. the same type of set that failed with the \(C_{ii}\) high ranking.
- **Scope:** five boards, one point sample, one scouting seed. Board no. 343 is the only board where random sets often failed.

### Decisions

- The Schur-complement (Cholesky) ranking **is not built**. The criterion fixed before the diagnostics was not met.
- The priority and the \(C_{ii}\) low ranking are suitable for practical doubling. Each was 5/5 here.

### Open questions

- In the exact certificates of steps 29–31, is the dual weight of the rows of low-variance anchors disproportionately large?
- Why did three random or stratified sets fail on board no. 343? What do they lack compared with the successful sets?
- Does the \(C_{ii}\) low ranking reach a sufficient model already with 64 or 96 anchors, i.e. is it cheaper than the priority?

### Reproducibility

- **Commits:** `f457d19` (threshold \(10^{-6}\)), `d8449ed` (pre-registration), `61f238c25c3fb6f8754cf4ccc61a0f34b40cc7dc` (results and exploratory addition).
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). Part 2 ran alone.
- **Seeds:** seeds of the Gaussian points 0–127, random ranking 0–4, stratified ranking 0–2, scouting `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_ordering_diagnostic.py stats
python lp_ordering_diagnostic.py solve
python lp_ordering_lowvar_check.py
```

## 2026-11-30 · 33 · Low-variance anchors: mean, duals, strength curves and new boards

**Note on commits.** The experiment was done at night and, at the user's request, without commits, because a commit needs consent and would have stopped the work. The proof of pre-registration is the SHA-256 hashes of the scripts with timestamps in the file `preregistration_hashes.txt`. They were stored before every stage was started. The commits and their hashes are added in the morning.

**Hypothesis.** In step 32 the ranking with the smallest \(C_{ii}\) was sufficient at 128 anchors on 5/5 boards and the one with the largest on 0/5. The user's question: does the small variance matter, or the mean LP weight? A low-variance candidate can be almost always 0, stably fractional, or almost always 1. These are different situations from the point of view of the certificate. The user suggested that the stably fractional case is the most interesting.

Pre-registration (hash `51dc7e04…`, 00:10:44):

- **H1.** The diagnostic wrong weight of `var_low` is smaller than that of `var_high` at every size on at least 4 boards of 5.
- **H2.** The wrong weight of `lowvar_mid` at 64 anchors is smaller than or equal to that of both `lowvar_zero` and `lowvar_one` on at least 3 boards of 5.
- **H3.** In the full-model certificates the Spearman correlation between the dual mass of an anchor and \(C_{ii}\) is negative on at least 15 boards of 22.
- **H4.** `var_low` is sufficient with 128 anchors on at least 8 of 9 new boards, and `var_high` on at most 3.

**Amendment 1** (hash `f03cc949…`, 00:21:20) was made after the strength-curve stage and before the generalisation stage. `lowvar_mid` at sizes 96 and 128 and `var_low` at size 96 were added to the generalisation stage.

- **H5.** `lowvar_mid` is sufficient with 96 anchors on at least 7 new boards of 9.
- **H6.** `lowvar_mid` is sufficient with 96 anchors on at least as many boards as `var_low`.

**Method.** The 128 LP points of the base model with Gaussian objectives are the same as in step 32. From them the mean \(\mu_i\) and the variance \(C_{ii}\) were computed. Groups: "zero" (\(\mu < 0.1\)), "one" (\(\mu > 0.9\)) and "mid" (in between).

Rankings:

- `var_low` and `var_high`;
- priority;
- random, seeds 0–2;
- `lowvar_zero`, `lowvar_mid` and `lowvar_one`: first the chosen \(\mu\) group by increasing \(C_{ii}\), then the rest by increasing \(C_{ii}\).

For every model the blind scouting LP was solved with seed 0. For the strength diagnostics the largest wrong weight against the known solution was also computed. It was never used for the choice. **Sufficient** means an integral scouting point and a wrong weight of at most \(10^{-6}\). The heavy stages ran one after the other, each alone with 10 workers. [Code](experiments/lp_lowvar_study.py)

### Results

**Mean and variance** ([lp_lowvar_meanvar.json](results/step33/lp_lowvar_meanvar.json)):

- The base model has no candidate with \(\mu > 0.9\). The group "one" is empty, so `lowvar_one` = `var_low`.
- The 40 lowest-variance candidates were all in the group "zero" on boards no. 219, 274 and 343. On boards no. 196 and 218, 34 and 25 of them were in the group "zero".
- The Spearman correlation of \(C_{ii}\) and \(\mu(1-\mu)\) was 0.75–0.88.
- In the base relaxation a low variance therefore mainly means "almost always 0".

**Dual weights** ([lp_lowvar_duals.json](results/step33/lp_lowvar_duals.json)):

- **H3 was confirmed on all 22 boards.** The Spearman correlation between the dual mass \(\sum\lvert y_r\rvert\) of an anchor and \(C_{ii}\) was −0.41 … −0.67. The correlation with \(\mu\) was weaker: −0.21 … −0.46. The full-model certificate thus uses low-variance anchors more.
- **Group-sparse dual on board no. 196:** the Spearman correlation of \(t_a\) and \(C_{ii}\) was −0.39 … −0.50 in rounds 0–5. The mean variance percentile of the chosen anchors fell from 0.49 to 0.36 during the reweighting.
- **The sparse lookahead certificates** (9 of them) do not show this shift: the mean percentile of the anchors used was 0.40–0.59. Lookahead chooses anchors by a different criterion.

**Strength curves, 5 boards.** 180 jobs, no errors. [Results](results/step33/lp_lowvar_curve.json)

First sufficient size:

| Ranking | no. 219 | no. 274 | no. 343 | no. 196 | no. 218 |
| --- | ---: | ---: | ---: | ---: | ---: |
| **`lowvar_mid`** | **64** | 96 | **96** | 96 | 96 |
| `var_low` (= `lowvar_one`) | 96 | 96 | 128 | 96 | 96 |
| `lowvar_zero` | 96 | 96 | 128 | 96 | 96 |
| priority | 128 | 128 | 128 | 128 | 96 |
| random 0 / 1 / 2 | 128 / 128 / 128 | 96 / 96 / 128 | – / 128 / 128 | 128 / 128 / 128 | 128 / 128 / 128 |
| `var_high` | – | – | – | – | – |

- At 32 and 64 anchors the diagnostic wrong weight was almost the same for every ranking, about 48–57. Sufficiency arises as a sharp jump between 64 and 128 anchors.
- `var_high` stayed far off at 128 anchors diagnostically too: 41–49.
- **H1 was rejected.** At 32 and 64 anchors `var_low` was not consistently better. For example on board no. 219 at 64 `var_low` had 53.7 and `var_high` 52.8. The advantage appears only at 96 anchors.
- **H2 was confirmed on 5/5 boards.** At 64 anchors the wrong weight of `lowvar_mid` was 0.0 / 48.6 / 44.7 / 44.7 / 45.3, that of `lowvar_zero` and `lowvar_one` 53.7 / 54.9–55.0 / 51.0–51.6 / 47.8 / 47.8.

**Generalisation, 9 new boards.** 63 jobs, no errors. [Results](results/step33/lp_lowvar_generalize.json)

| Ranking and size | Sufficient |
| --- | ---: |
| `var_low` 96 | **9 / 9** |
| `var_low` 128 | 9 / 9 |
| `lowvar_mid` 96 | 8 / 9 (not no. 101) |
| `lowvar_mid` 128 | 9 / 9 |
| random 0, 128 | 9 / 9 |
| priority 128 | 8 / 9 (not no. 101) |
| `var_high` 128 | 3 / 9 |

- **H4 was confirmed**: 9/9 and 3/9.
- **H5 was confirmed**: 8/9.
- **H6 was rejected**: on the new boards `var_low` at 96 anchors was 9/9, `lowvar_mid` 8/9.

### Interpretation

- **Low-variance anchors give a stronger relaxation than high-variance anchors.** This holds on all 14 boards and is confirmed by three independent observations:
  1. sufficiency at 96–128 anchors;
  2. the dual weights of the full-model certificates (22/22 boards);
  3. the shift of the group-sparse dual towards low variance.
- **The question of the mean.** The base relaxation has no "almost certainly chosen" candidates. A low variance there mostly means "almost excluded". The user's hypothesis about stably fractional candidates held in part:
  - on the five curve boards `lowvar_mid` was the fastest ranking, on one board already with 64 anchors;
  - on the new boards `var_low` was as good or slightly better.

  Both criteria are strong. Which is better depends on the boards, and the difference between them is small.
- **Practical conclusion.** A cheap \(C_{ii}\) from the base model (128 small LPs, under a second) together with a 96-anchor model was sufficient on 9/9 new and 4/5 old boards. Without a single trial LP it was better than both the random ranking and the priority.
- **Scope.** 14 boards in total from the same 50-board forum sample, one point sample and one scouting seed. No exact certificates were made in this step; sufficiency is numerical: a wrong weight of at most \(10^{-6}\). In steps 29–32 such cases always gave an exact certificate, but this was not checked here.

### Decisions

- `var_low` or `lowvar_mid` is a suitable default ranking for doubling, with the first attempt at 96 anchors. This must be checked together with exact certificates and the total time, not only numerical sufficiency.
- The Schur complement is not built (step 32). This result confirms the decision once more: the certificate needs low-variance anchors.

### Open questions

- Why do low-variance anchors help? A possible mechanism: the product rows \(x_a \cdot (\ldots)\) of an almost excluded candidate \(a\) give strong upper bounds on pair variables, and the full-model dual uses them. This has not been checked.
- Is 96 anchors the limit, or do 80 suffice on many boards? On board no. 196 the group-sparse dual had a set of 83 anchors, with a mean variance percentile of 0.36.
- Does the result hold in other collections too, for example Norvig `hardest`, `top95` and Tdoku?

### Reproducibility

- **Commits:** `cfe1c2e4144a49bebc823f0fdca2fceaba684b08` (script, hashes and results; the commit was made in the morning with the user's permission). The pre-registration hashes are in the file `preregistration_hashes.txt`. The final script matches the amendment 1 hash `f03cc949…`.
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). The machine was an Intel i7-13700K. The heavy stages ran alone.
- **Duration:** strength curves about 10 minutes of wall-clock time (total job time 5,593 s), generalisation about 25 minutes (6,089 s).
- **Seeds:** Gaussian points 0–127, random ranking 0–2, scouting `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_lowvar_study.py meanvar
python lp_lowvar_study.py duals
python lp_lowvar_study.py curve
python lp_lowvar_study.py generalize
```

## 2026-11-30 · 34 · The low-variance doubling pipeline with exact certificates

**Note on commits.** The experiment was done at night and, at the user's request, without commits. The pre-registration hashes are in the file `preregistration_hashes.txt`:

- main registration at 01:15:50 (hash of `lp_lowvar_pipeline.py` `970fbf43…`);
- amendment 1 at 01:34:34 (hash `09aa685f…`).

Both were stored before the corresponding stage was started. Before the main registration one trial run was made: board no. 219 with the `var_low` ranking, and `top95` no. 1.

**Hypothesis.** In step 33 sufficiency was only numerical. Here we checked the whole pipeline together with exact certificates. [Code](experiments/lp_lowvar_pipeline.py)

1. \(C_{ii}\) and \(\mu\) are computed from 128 LP points of the base model with Gaussian objectives.
2. Ranking: `var_low` (smallest variance first) or `lowvar_mid` (stably fractional first).
3. The model grows 64 → 96 → 128 → all anchors. At every size a blind scouting LP is solved. If the point is integral, a uniqueness LP with the solution found follows.
4. If the wrong weight is at most \(10^{-6}\), the exact dual follows: first rationalisation, otherwise the strict-slack dual with a growing box. Then come `verify_and_select`, the package and the standard-library checker.

The total time includes the 128 point LPs. The jobs ran with 5 workers, and nothing else ran at the same time.

Pre-registered hypotheses:

- **H1.** `var_low` gives an exact certificate accepted by the checker on all 30 budget boards of step 16.
- **H2.** `var_low` proves at least 25 boards of 30 with at most 96 anchors.
- **H3.** In the Norvig `hardest` (11) and `top95` (95) collections every board left unsolved after propagation and conditioning gets an exact certificate.
- **H4.** At least 80% of them are proved with at most 96 anchors.

**Amendment 1**, written after the Norvig stage. In the Norvig collections only 2 boards of 106 remained unsolved after preprocessing, so this stage was a weak test. Two harder collections were added from the Tdoku file `data.zip` of step 16, whose SHA-256 matched the pre-registration of step 16:

- `forum_hardest_1905_11+` (member SHA-256 `56236eaf…`);
- `magictour_top1465` (`ca0369f5…`).

30 boards were chosen from each, `Random(34).sample`. Hypotheses:

- **H5.** Every board left unsolved gets an exact certificate.
- **H6.** At least 80% of them are proved with at most 96 anchors.

### Results

**30 budget boards.** 60 jobs, no errors, duration 01:16–01:33. [Results](results/step34/lp_lowvar_pipeline_budget.json) · [Progress](results/step34/lp_lowvar_pipeline_budget_progress.log)

| Ranking | Exact certificate | 64 | 96 | 128 | Total time per board | Certificate model |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `var_low` | **30 / 30** | 0 | 28 | 2 (no. 257, 343) | median 74 s, 55–175 s | 20,568–29,932 rows |
| `lowvar_mid` | **30 / 30** | **8** | 20 | 2 (no. 101, 371) | median 74 s, 26–197 s | 14,564–29,932 rows |

Boards that `lowvar_mid` proved with 64 anchors: no. 33, 219, 221, 239, 284, 311, 318 and 360. Every certificate came from the strict-slack method, because direct rationalisation did not work. The certificate step took a median of 32–35 s. There were typically 132 LP calls: 128 points, 2 scoutings and 2 uniqueness LPs. On the 22 boards with long certificates `var_low` took 55–173 s.

- **H1 was confirmed**: 30/30.
- **H2 was confirmed**: 28/30 with at most 96 anchors.

**Norvig collections.** 106 boards, no errors, duration about 2 minutes. [Results](results/step34/lp_lowvar_pipeline_collections.json)

- `top95`: 29 solved by propagation and 66 by conditioning;
- `hardest`: 3 by propagation, 6 by conditioning and 2 by the pipeline. These two were the boards no. 2 and 6 already known from step 14. Both were proved with 64 anchors, about 22 s.
- **H3 and H4 were confirmed formally**, but the sample is only 2 boards.

**Tdoku collections.** 60 boards, no errors, duration about 4 minutes. [Results](results/step34/lp_lowvar_pipeline_tdoku.json)

- `forum_hardest_1905_11+`: 7 solved by conditioning, **23 proved by the pipeline**, 7 of them with 64 anchors and 16 with 96 anchors. Median 56 s, maximum 72 s. The certificate models had 14,304–22,508 rows.
- `magictour_top1465`: 13 solved by propagation and 17 by conditioning.
- **H5 was confirmed** (23/23) and **H6 was confirmed** (100% with at most 96 anchors).

**Independent checks.** All 85 new packages passed the isolated standard-library checker (`python -I -S`): 60 from the budget boards, 2 from Norvig and 23 from Tdoku boards. For three packages, one from each collection, the negative controls of step 15 were also run. All were PASS, and changed copies were rejected 21 times. [Checker log](results/step34/lp_lowvar_pipeline_standalone.log) · [Negative controls](results/step34/lp_lowvar_pipeline_tamper.log)

### Interpretation

- **The pipeline proved all 55 boards left unsolved after preprocessing**: 30 budget boards, 2 Norvig boards and 23 Tdoku `forum_hardest_1905_11+` boards. Every board got an exact certificate accepted by the checker. All were proved with at most 128 anchors, and 53 of them with at most 96 anchors. No trial LPs were used, and a typical board needed 132 LPs, most of them small point LPs.
- **Comparison with earlier methods.** Lookahead did not solve the 30 budget boards of step 16 within 1,200 s. The full-model certificate took 35–64 minutes on them (step 29, under the load of 11 or 3 workers). The new pipeline took 55–175 s under the load of 5 workers. These times are not exactly comparable, because the load differed. The difference in order of magnitude is clear, though.
- **`lowvar_mid` and `var_low` are almost equal.** `lowvar_mid` reaches a certificate more often already at 64 anchors (8 boards of 30). The total time is the same for both, median 74 s.
- **Scope.** The new harder boards come from only one Tdoku collection (23 boards). The boards of the other collections were solved by preprocessing. So the result does not prove that SA-2 decides every 9 × 9 Sudoku, but still no counterexample has been found.

### Decisions

- As the pipeline of a practical solver we choose doubling with the `var_low` or `lowvar_mid` ranking, starting from 64 anchors, together with the exact strict-slack certificate. This is a good basis for a command-line prototype (the user's GitHub idea).
- Lookahead and trial LPs are no longer needed for a practical solver. As research they are still valuable.

### Open questions

- Would one or two intermediate sizes (for example 80) reduce the time further?
- Does the pipeline also prove a wider sample of the hardest collection, for example 200–500 boards of `forum_hardest_1905_11+`?
- Why do low-variance anchors help? See step 33.

### Reproducibility

- **Commits:** `40d8976db64c1481ceddbc47d03d0640891cb649` (code, results, logs and pre-registration hashes). The pre-registration hashes are in the file `preregistration_hashes.txt`.
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps` (`PYTHONPATH=.deps`). The machine was an Intel i7-13700K, 5 workers. The Tdoku data were in the file `data.zip` of step 16, which is in a temporary folder outside Git.
- **Seeds:** Gaussian points 0–127, scouting `Random(0)`, Tdoku sample `Random(34)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_lowvar_pipeline.py budget
python lp_lowvar_pipeline.py collections
python lp_lowvar_pipeline.py tdoku --zip <path to data.zip>
```

## 2026-11-30 · 35 · Why low-variance anchors help: roles in existing certificates

**Hypothesis.** Steps 32–33 showed that low-variance anchors carry a large dual mass in the certificate, but not why. We checked two competing mechanisms. No new LPs were solved: we used only existing exact certificates. The pre-registration is in commit `9ade4e2` ([code](experiments/lp_mechanism.py)).

The anchor row \((a, g)\) is \(-x_a + \sum_{i \in g} x_{ai} = 0\). In the certificate \(c\cdot x - y^\top(Ax-b) \ge 0\) a row has two possible roles:

- **\(y > 0\), mechanism M2 (self-exclusion):** \(x_a\) is expressed through its pairs, and \(a\) is excluded by excluding the pairs. This corresponds to conditioning on \(a\).
- **\(y < 0\), mechanism M1 (the hypothesis of steps 32–33):** the upper bound \(\sum_i x_{ai} \le x_a\) is used. For an almost excluded \(a\) it bounds the pair variables strongly.

For every anchor we computed the positive mass \(P_a\), the negative mass \(N_a\), the total mass \(m_a = P_a + N_a\) and the negative share \(n_a = N_a/m_a\). As a second test of M2 an LP-free propagation probe was used: set \(x_a = 1\), apply naked and hidden singles and count the candidates removed (\(\text{reach}_a\)).

Pre-registered hypotheses on the 22 full-model certificates (step 29), on anchors of wrong candidates only:

- **H1.** \(\rho(m_a, C_{ii}) < 0\) on at least 15 boards of 22. Checks that the relation is not simply "wrong vs correct candidate".
- **H2.** The same as a partial correlation that takes the domain size of the cell into account.
- **H3.** Two-sided: if \(\rho(n_a, C_{ii}) < 0\) on at least 15/22 boards, it supports M1; if \(> 0\), it supports M2.
- **H4.** \(\text{reach}_a\) predicts the mass better than \(C_{ii}\) on at least 15/22 boards. That would be a cheaper basis for the ranking.

The replication was descriptive: the 83-anchor group-sparse certificate of board no. 196 (step 31b) and the 60 pipeline certificates of the budget boards (step 34). A warning fixed in advance: the dual is not unique, so we draw conclusions only when the different certificate types agree.

### Results

[Results](results/step35/lp_mechanism.json). The computation took about a minute, one process.

| Measure, 22 full-model certificates, wrong anchors | Range (median) | Boards in the direction |
| --- | --- | ---: |
| \(\rho(m_a, C_{ii})\) | −0.63 … −0.38 (−0.53) | **22 / 22** negative |
| partial correlation taking the domain size into account | −0.64 … −0.41 (−0.54) | **22 / 22** negative |
| \(\rho(n_a, C_{ii})\) | −0.83 … −0.61 (−0.74) | **22 / 22** negative |
| \(\rho(m_a, \text{reach}_a)\) | 0.04 … 0.25 (0.16) | 0 / 22 better than \(C_{ii}\) |

- **H1, H2 and H3 (M1) were confirmed on all 22 boards. H4 was rejected.**
- Of the total anchor mass, the negative share is 0.50 on every board. This is structural: every positive row loads the pair variables, and they must be covered by a negative row of the partner. So it is not the total of the signs that changes, but **who plays which role**. Low-variance anchors are mostly bounders (\(y<0\)), high-variance anchors mostly expressers (\(y>0\)).
- The share of base rows in the dual mass was 0.5%.
- The median mass of wrong anchors was slightly larger than that of correct ones (about 0.62 vs 0.56 million; the absolute values come from the box and are not meaningful).
- The propagation probe found no contradiction, as expected: LP conditioning had already removed those candidates. \(\text{reach}_a\) correlates strongly with \(C_{ii}\) (−0.62 … −0.41), but weakly with the mass.
- **Replication.** Group-sparse certificate (no. 196, 68 wrong anchors): \(\rho(n_a, C_{ii}) = -0.28\), \(\rho(m_a, C_{ii}) = -0.43\). Pipeline certificates: \(\rho(n_a, C_{ii}) < 0\) on 56 packages of 60 (median −0.35); the exceptions were 4 `lowvar_mid` packages (no. 205, 239, 318, 33). \(\rho(m_a, C_{ii}) < 0\) on 47/60. The anchor sets of the pipeline are already chosen by low variance, so the range of \(C_{ii}\) is narrow there.

### Interpretation

- **Mechanism M1 fits the data, M2 does not.** The certificate uses the rows of almost excluded candidates mainly as the upper bound \(\sum_i x_{ai} \le x_a\): these anchors "pay" for the pair variables. Uncertain, high-variance candidates are expressed through their pairs and excluded through them. In short: uncertain candidates are proved wrong using the pair bounds of certain candidates. Without low-variance anchors these bounds are missing, which explains the failure of the \(C_{ii}\) high ranking of step 32.
- The relation is not a confounding effect of wrong versus correct candidates or of the domain size.
- Propagation does not replace \(C_{ii}\). My earlier guess that M2 could give a free ranking instead of 128 point LPs was not confirmed.
- **Scope.** This is the distribution of roles in particular duals, not a causal proof. Three different certificate types (strict-slack full model, group-sparse, pipeline subsets) show the same direction, but none of them is a "canonical" dual. A causal test would be an ablation: removing only one row type from the low-variance anchors. That needs LPs.

### Decisions

- The open question "why" of steps 32–33 is answered at the level of mechanism: low-variance anchors are upper bounds for pairs.
- A propagation-based ranking is not developed.

### Open questions

- Does the certificate need every group of the low-variance anchors, or only those whose partners are high-variance candidates? If the latter, rows could also be chosen within an anchor and the model reduced further.
- Would an intermediate size (for example 80) speed up the pipeline?

### Reproducibility

- **Commits:** `9ade4e2ab424bf68b49de9f32ab9226197ecfd9f` (pre-registration and code), `b81dd97c3318af4ba7d4cce563715eea0bf307f0` (results).
- **Data:** the certificate packages in the folder `certificates_forum_sample/` (outside Git, steps 29, 31b, 34) and the base-model points `lp_lowvar_points_*.npz` (step 33, Gaussian seeds 0–127).
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1. No random numbers were used.

```powershell
$env:PYTHONPATH = ".deps"
python lp_mechanism.py
```

## 2026-11-30 · 36 · Row ablation in low-variance anchors

**Hypothesis.** Step 35 showed through correlation that the rows of low-variance anchors play the role of pair bounders in the certificate. The refined guess was: bounding is needed mainly in the rows where the partner is uncertain. We tested this causally by removing rows and solving the model again. If the guess holds, rows can also be chosen within an anchor. The pre-registration is in commit `a788706` ([code](experiments/lp_row_ablation.py)).

**Method.**

- Boards and model: the 30 budget boards, the `var_low` ranking and the number of anchors with which step 34 proved the board (96 or 128).
- The score \(h\) of every anchor row \((a, g)\) is the largest \(C_{ii}\) among the partners of the row.
- 1/3 of the anchor rows were removed; group rows were not removed.
- Variants:
  - `full`;
  - `drop_stable` (the rows with the smallest \(h\));
  - `drop_uncertain` (the rows with the largest \(h\));
  - random, seeds 0–2.
- **Sufficient** means as in steps 32–34: an integral scouting point and a wrong weight of at most \(10^{-6}\). No exact certificates were built.
- Hypotheses:
  - **H1:** `drop_stable` sufficient ≥ 24/30;
  - **H2:** `drop_uncertain` sufficient ≤ 10/30;
  - **H3:** the random ones lie between these two.
- Run: 180 jobs, 5 workers, nothing else ran at the same time, no errors.

### Results

[Results](results/step36/lp_row_ablation.json) · [Progress](results/step36/lp_row_ablation_progress.log)

| Variant | Integral point | Sufficient | Columns (median) | Time (median) |
| --- | ---: | ---: | ---: | ---: |
| `full` | 30 | **30 / 30** | 17,636 | 35 s |
| `drop_stable` | 0 | **0 / 30** | 16,316 | 8 s |
| `drop_uncertain` | 17 | **14 / 30** | 14,884 | 24 s |
| random 0 / 1 / 2 | 4 / 3 / 5 | 3 / 2 / 3 | about 17,470 | 8 s |

- **H1 and H2 were rejected; the result was the opposite.** H3 was rejected, although the random ones lay between the two variants, because the order was the opposite of the prediction.
- `drop_uncertain` was sufficient on 14 boards: no. 62, 162, 177, 205, 218, 219, 221, 257, 284, 311, 318, 339, 343 and 360.
- The times include the failed models, where the second LP was not solved, so they cannot be compared directly.

**Exploratory addition, not pre-registered**, on three boards (no. 196, 219, 343):

- Of the partners of "stable" rows, 45–68% are anchors themselves; of the partners of "uncertain" rows, 34–38%.
- The number of partners per row is similar, 3.5–4.5.

### Interpretation

- **The rows indispensable to the model are exactly those where the low-variance anchor has stable partners.** Removing a third of them leaves the model insufficient on every board. This is clearly worse than random removal. A third of the rows with uncertain partners can be left out on half of the boards, which is clearly better than random.
- **The refined M1 of step 35 ("pairs with uncertain partners are bounded") does not hold.** The main result of step 35 (low-variance anchors are bounders) is correlational and does not conflict with this. But the certificate needs above all relations between stable candidates.
- **A confounder.** The partners of stable rows are more often anchors themselves. Such a pair \(x_{ai}\) has two rows, one from each end, and the consistency of SA-2 ties them together. This ablation cannot tell whether what matters is the stability of the partner or that the partner is itself an anchor and the pair is closed. The explanation "a block of closed pairs between stable candidates" is an exploratory guess for now.
- **Practical conclusion.** Choosing rows within an anchor reduces the model only on some boards (14/30). That is not enough for a universal rule.

### Decisions

- Choosing rows by \(h\) is not added to the pipeline.
- The interpretation of step 35 is now narrower: the division of roles exists, but the causally important rows are those between stable candidates.

### Open questions

- A separating experiment: remove the same number of rows whose partners are anchors versus rows whose partners are not anchors, keeping the distribution of the partners' \(C_{ii}\) equal.
- Does the `drop_uncertain` model also give an exact certificate on these 14 boards, and is it faster?

### Reproducibility

- **Commits:** `a78870622e47b2225e32e0bf8d5fa533c01a9118` (pre-registration and code), `7da562cdae4543fc9baa167d4b0fe93b752c413b` (results).
- **Environment:** Python 3.12.10 on Windows, NumPy 2.5.5, SciPy 1.18.1 and `highspy` 1.16.0 from the folder `.deps`. 5 workers were used.
- **Seeds:** Gaussian points 0–127 (cache `lp_lowvar_points_*.npz`), scouting `Random(0)`, random row choice `Random(0..2)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_row_ablation.py
```

## 2026-11-30 · 37 · The "Nasty" Sudoku of Aragón Artacho, Borwein and Tam

**Hypothesis.** The user brought a test board that they identified as the "Nasty" Sudoku of the Douglas–Rachford paper of Aragón Artacho, Borwein and Tam [1]. In the paper it was hard for their method, and the authors link the difficulty to many "near-solutions". Question: does the pipeline of step 34 reach an exact certificate on this board? If not, it would be the first counterexample candidate. The experiment was not pre-registered; it is a single demonstration.

**Method.**

- The board was taken from the user's picture, and the user confirmed that it was entered correctly. It was not compared with the grid of the paper.
- The board is `7....9.5..1.....3...23..7....45...7.8.....2.......64...9..1.....8..6......54....7`, with 22 givens.
- The same code as in the Norvig and Tdoku stage of step 34 was used (`collection_job`), with the rankings `var_low` and `lowvar_mid`.
- In addition we tried the variant without the top-left 7, which is also studied in paper [1]. [Code](experiments/lp_user_puzzle.py)

### Results

[Results](results/step37/lp_user_puzzle.json) · [Log](results/step37/lp_user_puzzle.log) · [Isolated check](results/step37/lp_user_puzzle_standalone.log)

- **Uniqueness.** A solution-counting search found exactly one solution: `743829156518647932962351748624598371879134265351276489496715823287963514135482697`.
- **Preprocessing.** Propagation removed 301 candidates and conditioning 3 more. 59 cells and 227 candidates remained open.
- `var_low`: at 64 anchors the point was fractional, at 96 anchors an **exact certificate** was obtained. The model was 22,508 × 16,485. In total 54 s and 132 LPs.
- `lowvar_mid`: **an exact certificate already with 64 anchors**. The model was 15,084 × 12,060. In total 46 s.
- Both packages passed the isolated standard-library check (`python -I -S`).
- **Without the top-left 7** the board has exactly 5 solutions, so it is not a proper Sudoku. There can be no uniqueness certificate in this case, and the pipeline was not started.

### Interpretation

- A board hard for Douglas–Rachford is ordinary for the SA-2 pipeline. It is as fast as the Tdoku `forum_hardest` boards of step 34 (median 56 s), and `lowvar_mid` sufficed already at the smallest size.
- This is not a comparison of methods: DR searches for a solution with projections, we prove the sufficiency of a relaxation. "Near-solutions" do not hinder the SA-2 relaxation.
- The board was not easy for propagation and conditioning either, since 59 cells remained open.

### Decisions

- The "Nasty" board is added to the demo examples, for example for a future command-line prototype.

### Open questions

- Is the board exactly the same as the grid of the paper? It should be compared with the figure in the paper.

### Sources

1. F. J. Aragón Artacho, J. M. Borwein, M. K. Tam. *Recent Results on Douglas–Rachford Methods for Combinatorial Optimization Problems.* arXiv:1305.2657 (2013). https://arxiv.org/abs/1305.2657

### Reproducibility

- **Commit:** `b86666e4b51a1e4d804a54c09cf751400f578b8d` (code, results and logs). The certificate packages `user_nasty_pipeline_*` are outside Git in the folder `certificates_forum_sample/`.
- **Environment:** the same as in step 36, one process.
- **Seeds:** Gaussian points 0–127, scouting `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_user_puzzle.py
```

## 2026-11-30 · 38 · Partner stability or closed pairs: matched row ablation

**Hypothesis.** In step 36 the indispensable rows were those whose partners are stable. The exploratory addition showed, however, that the partners of these rows are more often anchors themselves, i.e. the pairs are "closed". Which property matters? We separated them with matched removal. The pre-registration is in commit `42800e3` ([code](experiments/lp_row_closure.py)).

**Method.**

- The models were the same as in step 36: the 30 budget boards, `var_low`, the size proved in step 34.
- For every anchor row two measures were computed:
  - \(h\): the largest \(C_{ii}\) of the partners;
  - \(s\): the share of anchors among the partners.
- The rows were split into 10 strata by one measure. In every stratum a third of the rows was removed by the other measure:
  - `closed_hmatched` and `open_hmatched`: strata by \(h\), the rows with the largest or smallest \(s\) removed;
  - `stable_smatched` and `uncertain_smatched`: strata by \(s\), the rows with the smallest or largest \(h\) removed.
- Hypotheses:
  - **H1:** `open` is sufficient on at least 8 boards more than `closed`;
  - **H2:** `uncertain` is sufficient on at least 8 boards more than `stable`.
- Run: 120 jobs, 5 workers, no errors.

### Results

[Results](results/step38/lp_row_closure.json) · [Progress](results/step38/lp_row_closure_progress.log)

| Variant | Mean \(s\) of the removed rows | Mean \(h\) of the removed rows | Integral | Sufficient |
| --- | ---: | ---: | ---: | ---: |
| all rows (comparison) | 0.36 | 0.084 | – | – |
| `closed_hmatched` | **0.61** | 0.083 | 0 | **0 / 30** |
| `open_hmatched` | **0.11** | 0.084 | 4 | **2 / 30** (no. 257, 343) |
| `stable_smatched` | 0.38 | **0.066** | 0 | **0 / 30** |
| `uncertain_smatched` | 0.36 | **0.103** | 17 | **15 / 30** |

- The matching worked: the matched measure differed little from the whole set.
- **H1 was rejected** (difference 2). **H2 was confirmed** (difference 15).
- `uncertain_smatched` was sufficient on almost the same boards as `drop_uncertain` of step 36.

### Interpretation

- **What matters is the stability of the partner, not the closure of the pairs.**
  - With \(h\) fixed, it makes no difference whether rows with closed or open pairs are removed. In both cases the result is as bad as random removal in step 36 (2–3/30), although the \(s\) contrast was very large (0.61 vs 0.11).
  - With \(s\) fixed, even a small \(h\) contrast (0.066 vs 0.103) creates the difference 0/30 vs 15/30.
- So the confounder of the exploratory addition of step 36 does not explain the result.
- The rows indispensable to the model are those that tie a low-variance anchor to other stable candidates. The division of roles of step 35 (stable anchors are pair bounders) stays valid, but the causally important constraints are those between stable candidates. A possible explanation, not checked: the certificate first "fixes" the block of stable, almost excluded candidates among themselves, and only this bounds the uncertain candidates.
- **In practice:** a third of the rows with uncertain partners can be left out on only about half of the boards. This is not a universal rule.

### Decisions

- The study of the mechanism is sufficient at this stage. Next we move on to boards with several solutions (see below).

### Open questions

- Is the block of stable candidates among themselves smaller than 96 anchors? That is: would, say, 64 anchors suffice if all rows with stable partners were kept and some others left out?

### Reproducibility

- **Commits:** `42800e36aabd797d80e5f766eafc9aefb17e856d` (pre-registration and code), `bf942c2ed16e816291e388c553df911ee2d47544` (results).
- **Environment:** the same as in step 36. 5 workers were used.
- **Note:** in steps 35–38 I checked before starting for running processes named `python.exe`, but the process is `python3.12.exe`. The check did not work, but jobs did not pile up, because I started them one at a time.
- **Seeds:** Gaussian points 0–127, scouting `Random(0)`, tie-breaking `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps"
python lp_row_closure.py
```

## Planned direction · Boards with several solutions without discrete branching (written 2026-11-30, not yet done)

**Motivation (the user).** The solver must also cope with boards that have several solutions. The Nasty board without the top-left 7 is an example of such a board: it has 5 solutions (step 37). There, the number of solutions came from a backtracking counter, not from SA-2. The goal is to distinguish the outcomes UNIQUE, MULTIPLE(k), UNSAT and UNKNOWN.

The main question: **can we find all solutions and prove their number without a single discrete branching?**

**Method.** \(P\) is the relaxation projected onto the candidates and \(S\) is the set of solutions found.

1. **Finding.** LPs with random objectives end at vertices. An integral vertex is a solution. When \(k\) solutions have been found, we search with an LP for a direction in which \(P\) sticks out of \(\mathrm{conv}(S_k)\). The result is either a new vertex or a certificate that there is no such direction.
2. **Proving the number**, i.e. a proof that \(P \subseteq \mathrm{conv}(S)\). According to the user's clarification the order matters:
   - (a) support: one LP proves that there is no weight outside the union of the solutions;
   - (b) **affine hull**: for every equation of \(\mathrm{aff}(S)\), its maximum and minimum are proved, except the equations that follow from the group equations. Without this, \(P\) could stick out of \(\mathrm{aff}(S)\) in a direction the facet check does not see;
   - (c) every facet within \(\mathrm{aff}(S)\), one LP per facet.

   Every LP gets an exact dual. If \(P \subseteq \mathrm{conv}(S)\), every integral point of \(P\) is one of the elements of \(S\), so there are exactly \(|S|\) solutions.
3. **A fractional vertex** means only that restoring the convex hull with this model did not succeed. It does not mean that the number of solutions cannot be proved with SA-2 (the user's clarification). The set of integral points of \(P\) can still be exactly \(S\).
4. **Covariance as a diagnostic** (not as a certificate). If there are 5 solutions:
   - a rank above four, when numerically reliable, points to extra degrees of freedom of the relaxation;
   - a low rank points to differences that are tied together.

   When the points are at vertices, the most direct indicator is the list of distinct vertices. Principal components can be used as search directions for the next vertex.

**Planned first experiment.** The Nasty board without the top-left 7. In addition some Nasty variants with one given removed. A backtracking counter is used only for comparison, not in the certificate.

## 2026-11-30 · Preliminary literature search and assessment of novelty

**Hypothesis.** The novelty may lie in how the SA-2 anchors are chosen from random LP optima of the base model, and in how often such a partial model gives an exact certificate. We also checked whether the full Sudoku model, the partial lift and the convex-hull certificate of several solutions have been described before.

**Method.** We searched with the keywords Sudoku LP, Sherali–Adams, partial RLT, set partitioning, random objectives and counting solutions. We followed the references of the closest papers and compared the model, the selection signal, the goal and the certificate output. We reviewed the results of steps 33–38 and the code of step 39, which was in progress. The analysis uses targeted web and literature search, whose results cannot establish who published first.

**Results.**

- **The closest predecessor is Sherali and Lee (1996).** The Sudoku candidate model is a set-partitioning problem \(Ax=\mathbf{1},\ x\in\{0,1\}^n\). §3 of the paper specialises RLT to the same problem class, including the zero products that come from a common equation. §5 recommends a partial lift to avoid a large model. The selection signal there is the variables left fractional at one optimal vertex of the base model, and the goal is to exclude that point. The project's `var_low` ranks candidates by the variance measured over the optima of 128 LPs with random objectives, smallest first. The search found no predecessor of this particular selection rule. Later RLT cut generation also often uses the violations of the point currently seen. [Sherali and Lee 1996](https://doi.org/10.1016/0166-218X(95)00060-5) · [Balas, Ceria and Cornuéjols 1993](https://doi.org/10.1007/BF01581273) · [Bestuzheva, Gleixner and Achterberg 2024](https://arxiv.org/abs/2211.13545)
- **Sudoku LP and uniqueness are an earlier line of research.** Provan (2009) proves the uniqueness of the base model for boards solvable by certain rules. Dukes and Nimegeers (2024) study the spectrum of the base model and the fractional completion of larger sparse Sudoku problems. Williams (2026, preprint) compares finding the solution and proving uniqueness with MILP and CP-SAT. The works reviewed give no SA-2 exactness experiment on a hard 9 × 9 sample that overlaps with the project. The original SA hierarchy and the principles of exact rational LP solving are earlier. [Provan 2009](https://doi.org/10.4169/193009709X460822) · [Dukes and Nimegeers 2024](https://arxiv.org/abs/2310.15279) · [Williams 2026](https://arxiv.org/html/2610.37411v1) · [Sherali and Adams 1990](https://doi.org/10.1137/0403036) · [Gleixner, Steffy and Wolter 2016](https://doi.org/10.1287/ijoc.2016.0692)
- **Distinguishing the variance signal.** Finding vertices with random linear objectives is known. With an isotropic Gaussian, the sample weights vertices by the angles of their normal cones. Our score prefers candidates that change little across these optima. According to step 33 they are often near zero, and the variance and \(\mu(1-\mu)\) had correlations of 0.75–0.88 on the five boards studied. In step 34, 55 boards got an exact certificate with at most 128 anchors, 23 of them open boards after preprocessing from a second Tdoku collection. On the original 30 budget boards the two rankings both gave 30/30. The 85 packages contain repeats of the same board with different rankings. [Damle and Sun 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC6393938/) · [Step 33 artifact](results/step33/lp_lowvar_meanvar.json) · [Step 34 check log](results/step34/lp_lowvar_pipeline_standalone.log)
- **For several solutions, the convex-hull check is standard polyhedral geometry.** The novelty candidate is the empirical finding that on concrete multi-solution Sudoku boards the candidate projection of a partial or full SA-2 can already be exactly the convex hull of the solutions. At the time of review the interim report of step 39 had 8/17 boards finished, all with exact checks according to the run. The current report stores the dual diagnostics but not the dual multipliers for a repeat check. The preprocessing eliminations also need certificates that can be checked together with the output. Step 39 was in progress and its final result was not assessed in this entry. [Avis and Fukuda 1992](https://doi.org/10.1007/BF02293050) · [Step 39 code](experiments/lp_multi_solution.py)

**Interpretation.** The best delimited possible contribution is the use of low variance computed from several random optima of the base model to choose the anchors of a partial RLT, together with a checkable measurement of exactness. The idea of a sparse lift itself is directly covered by earlier work. The exactness proved on single boards is a confirmatory experimental result. A universal 9 × 9 claim and the transferability of the method to other set-partitioning problems are open. The ablation of step 38 supports the role of rows with stable partners in the models studied. The precise mechanism of the certificate needs a separate check.

**Decisions.** Treat the work of Sherali and Lee as a direct predecessor. The phrasing of a claim for a paper could focus on the selection rule and the exactly checked Sudoku results. Distinguish the uniqueness experiments from the solution-set experiments, and report for both how checkable the certificate used is.

**Open questions.** On the same fixed new sample and with an equal anchor budget, compare the `var_low` ranking with ranking by the fractionality of one base-model vertex, with a random choice and with ranking by the mean \(\mu\) alone. Keep the success of the certificate and the time as separate measures. Extend the reference search to the later citations of the earlier set-partitioning works. Check the reproducibility of the final certificates of step 39 outside the solver.

**Reproducibility.** Source state of the comparison `66bf842aabfc89526eebbcd307e9db72e241d43f`. The [register](docs/related_work_sources.json) of keywords, sources and comparisons is in commit `a276415f60030e5ee9edb99886a53fa547cbae81`. No new LPs were run, and the preliminary search had no run commands, package versions or new random seeds.

## 2026-11-30 · 39 · Boards with several solutions: finding all solutions and proving their number without branching

**Hypothesis.** Does the SA-2 projection onto the candidates \(P\) equal the convex hull of the solutions \(\mathrm{conv}(S)\) on boards with several solutions? If so, all solutions can be found from the vertices of LPs with random objectives. Their number can be proved with exact duals, without discrete branching. The pre-registration is in commit `316a2af` ([code](experiments/lp_multi_solution.py)), and the planned direction is written above.

- **H1:** at least 12/17 boards reach, at some model size, the numerical equality \(P = \mathrm{conv}(S)\), where \(|S|\) is the reference count.
- **H2:** on at least 10/17 boards every final check gets an exact certificate.
- **H3:** (control, no violation expected) no proved count differs from the reference count.

**Method.**

- **Boards:** 17 boards.
  - Nasty without the top-left 7 (step 37).
  - 16 forum1106 budget boards with one given removed.
  - The reference count came from a backtracking counter and was used only for comparison.
- **Models:** `var_low` anchors at sizes 64, 96, 128, 192 and all.
- **For every size:**
  1. 16 LPs with random objectives (IPM with crossover gives a vertex).
  2. If some vertex is fractional, move on to the next size.
  3. If all vertices are integral, new vertices are searched for in the outward directions of the convex hull. This is done up to 50 times.
  4. Then the checks are made in the order the user required:
     - (a) support;
     - (b) the equations of \(\mathrm{aff}(S)\) that do not follow from the group equations, each through its min and max;
     - (c) every facet of \(\mathrm{conv}(S)\) within \(\mathrm{aff}(S)\).
- **Certificate:** every check gets an exact face certificate.
  - The strict-slack dual is computed in the boxes 1e4 → 1e6 → 1e8.
  - The certificate is rounded and repaired exactly in rational numbers.
  - The support \(T\) is the union of the rank-one lifts of the optimal face.
  - \(A^\top y \le c\) and \(b^\top y = 0\) are checked exactly.
- **Parameters:** 5 workers, a board time limit of 5400 s (applies only in the finding phase), an LP time limit of 3600 s.
- **Amendment 1** (`5b1bd26`):
  - In the first run HiGHS hit the error "Solve error" in the LPs with Gaussian objectives on 3 boards of 5.
  - Therefore the objectives are now integral, \(\mathrm{rint}(1000\,g)\).
  - On an IPM error dual simplex is used.
  - The files of the first run are kept under the names `lp_multi_solution_run1*`. All 17 boards were run again.
- **Stopping:**
  - The run was stopped by agreement after about 6 h 10 min.
  - Board no. 339−62 remained unfinished and has no record.
  - Because of the stop, `main()` did not write a summary. [The summary script](experiments/lp_multi_solution_summarize.py) computes the file `lp_multi_solution.json` from the JSONL with the same code.

### Results

[Results](results/step39/lp_multi_solution.json) · [Progress](results/step39/lp_multi_solution_progress.log)

| Board | Outcome | Count / reference | Anchors | dim aff(S) | Residual equations | Facets | Exact certificates | Time (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 187−64 | **COUNT(3) proved** | 3 / 3 | 96 | 2 | 0 | 3 | 4 / 4 | 628 |
| Nasty − 7 | **COUNT(5) proved** | 5 / 5 | 96 | 4 | 0 | 5 | 6 / 6 | 968 |
| 218−41 | **COUNT(4) proved** | 4 / 4 | 96 | 3 | 0 | 4 | 5 / 5 | 912 |
| 284−4 | **COUNT(4) proved** | 4 / 4 | 96 | 3 | 0 | 4 | 5 / 5 | 728 |
| 311−56 | **COUNT(2) proved** | 2 / 2 | 96 | 1 | 0 | 2 | 3 / 3 | 602 |
| 101−20 | **COUNT(2) proved** | 2 / 2 | 128 | 1 | 0 | 2 | 3 / 3 | 2001 |
| 97−37 | **COUNT(4) proved** | 4 / 4 | 128 | 3 | 0 | 4 | 5 / 5 | 2044 |
| 318−34 | **COUNT(3) proved** | 3 / 3 | 128 | 2 | 0 | 3 | 4 / 4 | 1850 |
| 318−54 | **COUNT(5) proved** | 5 / 5 | 128 | 4 | 1 | 5 | 8 / 8 | 2764 |
| 343−42 | **COUNT(3) proved** | 3 / 3 | 192 | 2 | 0 | 3 | 4 / 4 | 10752 |
| 343−68 | **COUNT(5) proved** | 5 / 5 | 192 | 4 | 0 | 5 | 6 / 6 | 10696 |
| 371−28 | **COUNT(5) proved** | 5 / 5 | 192 | 4 | 0 | 5 | 6 / 6 | 12173 |
| 197−0 | **COUNT(8) proved** | 8 / 8 | 192 | 6 | 0 | 8 | 9 / 9 | 18521 |
| 284−45 | numerical only | 8 / 8 | 128 | 7 | 3 | 8 | 4 / 15 | 5585 |
| 257−68 | time limit | – / 4 | 192 | – | – | – | – | 5735 |
| 219−59 | error: simplex reached the time limit | – / 7 | 64 | – | – | – | – | 7792 |
| 339−62 | unfinished (stopped) | – / ? | – | – | – | – | – | – |

- **In total:**
  - 13 boards of 17 got an exactly proved count;
  - 14 boards reached a numerical convex hull with the correct count;
  - **no count was wrong**.
- **H1 was confirmed** (14 ≥ 12), **H2 was confirmed** (13 ≥ 10), **H3 was confirmed**. The unfinished board cannot change the outcome of H1 or H2.
- **Proved dimensions:** on every proved board \(\dim \mathrm{aff}(S) = |S| - 1\) and the number of facets was \(|S|\). This means that the solutions found are affinely independent and \(\mathrm{conv}(S)\) is a simplex.
  - Only board 318−54 had one residual equation that does not follow from the group equations. Its min and max got an exact certificate.
- **No. 284−45:**
  - The board has 8 solutions, \(\dim = 7\), 3 residual equations and 8 facets. Only 4 facets of 8 got an exact certificate.
  - The support and all 6 affine checks ended with "no strict-slack dual", i.e. \(\delta = 0\) even in the box 1e8.
- **IPM errors:** there were 4 IPM errors, all on boards Nasty − 7, 218−41 and 101−20. In all these cases simplex continued successfully.
- **Time limits:**
  - No. 219−59: simplex reached the LP time limit (3600 s) at 64 anchors.
  - No. 257−68: at 192 anchors 4 solutions were obtained, but the board time limit ended the job.
- **Time depends mainly on the model size:**

  | Anchors | Time (s) |
  | ---: | --- |
  | 96 | 600–970 |
  | 128 | 1850–2760 |
  | 192 | 10,700–18,500 |

  Second, the time depends on the number of solutions, because every facet is a separate LP. For example, at 192 anchors the board with 8 solutions took 18,521 s, while the boards with 5 solutions took 10,696–12,173 s.
  - The certification phase has no board time limit. The 18,521 s of board 197−0 are therefore above the board time limit of 5400 s.

### Interpretation

- **The answer to the main question is yes on most boards.**
  - All solutions were found without a single discrete branching.
  - Their number was proved without a single discrete branching. The proof holds on 13 boards, including Nasty − 7 COUNT(5).
  - On these boards the projection of the partial SA-2 was exactly the convex hull of the solutions (a simplex).
- **The proved geometry is surprisingly simple.**
  - The solutions of every proved board were affinely independent.
  - It has not been checked whether this is a peculiarity of Sudoku (the differences form independent cycles) or a selection bias: boards with more complicated geometry may have failed.
  - No. 284−45 (8 solutions, \(\dim = 7\), but 3 residual equations) suggests that more complicated structure also occurs.
- **No. 284−45, an unchecked hypothesis.**
  - Hypothesis: the projection may be exact, but in the lifted space the mixed pairs \(x_{ab}\) (where \(a\) and \(b\) are in different solutions) have freedom.
  - Then the real support of the optimal face is larger than the union of the rank-one lifts. A strict-slack dual on this support does not exist (\(\delta = 0\)), although the claim being checked may itself be true.
  - This is a reasoned explanation, not yet a checked result. The check plan is in the open questions.
- **Scope of the certificate.**
  - All exact checks were made inside the process in rational numbers. The dual multipliers have not yet been exported or checked independently, as was done for the uniqueness certificates of step 34.
  - The preprocessing eliminations also need a checkable certificate.
  - So the result is currently "exactly checked during the run", not yet "an independently re-checkable certificate".

### Decisions

- The method works. Step 41 focuses on making it checkable and fast, not on a new idea.
- Known flaws, to be fixed in step 41:
  - the certification phase has no board time limit;
  - if a violation is only noise, an integral duplicate of a vertex may be added to \(S\). This did not affect the results in this run.

### Open questions

- **The lifted support of no. 284−45** (the user's check plan):
  1. Find an interior point of the optimal face with IPM (without crossover).
  2. Compare its support with the union of the rank-one lifts.
  3. Find the additional positive pair variables.
  4. Confirm the positivity of every additional pair exactly: maximise \(x_{ab}\) subject to \(Az = b\), \(z \ge 0\), \(c^\top z = 0\), rationalise the vertex and check it exactly as a witness.
  5. Construct the strict-slack certificate again with the extended support.
- **Exporting the dual multipliers:** export the dual multipliers of the COUNT certificates and extend the independent checker to multi-solution certificates.
- **Unfinished boards:** no. 219−59, 257−68 and 339−62 must be run again with the sped-up version.
- **Affine independence:** does it hold more widely, or only on the boards where the method succeeded?

### Reproducibility

- **Commits:**
  - `316a2af9d7501ccc9d36d6da9ef94a54ec14359e`: pre-registration and code;
  - `5b1bd263e294bf5c6b89179ed999d007ef17ba22`: amendment 1 and the files of the first run;
  - `52bc9165d4104829ae35c8b9dd75f6480321dd57`: results and the summary script.
- **Environment:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0 (highspy, `.deps`), i7-13700K. 5 workers were used.
- **Seeds:** Gaussian base points 0–127 (`var_low`); sample objectives `np.random.default_rng(0..15)` (the same on every board and size).

```powershell
$env:PYTHONPATH = ".deps"
python lp_multi_solution.py
python lp_multi_solution_summarize.py
```

## Planned directions · Steps 40–45 (written 2026-11-30, not yet done)

The user proposed the plan on the basis of the preliminary literature search. My comments are written at every step.

- **40 · Variance, mean, maximum and fractionality.** On a fixed new sample and with an equal anchor budget, the following rankings are compared: `random`, `fractional_single`, `mean_low`, `var_low`, `max_low`, `zero_frequency` and `lowvar_mid`. The success of the certificate and the time are separate measures.
  - Comment: we must measure how much the rankings overlap. If `var_low`, `mean_low` and `zero_frequency` choose largely the same anchors, their effects cannot be separated.
- **41 · A geometry-guided multi-solution method.**
  - Export the COUNT certificates and extend the independent checker.
  - Add a board time limit to the certification phase.
  - Check the lifted support of no. 284−45.
  - Start from one scout solution and stop at the first fractional point.
- **42 · Group anchors** (Sherali and Adams 1998).
  - Comment: useful only together with aggregated pair variables, because otherwise the model is the same as now.
- **43 · Projected SA-2 cuts** (Sherali, Lee and Kim 2005).
  - Comment: in steps 7–8 the cuts of a single anchor were weaker, so we must measure how many rounds are needed.
- **44 · Reduction conditions** (Sherali, Smith and Adams 2000).
- **45 · Other set-partitioning problems.**
- **Full texts:** permission to download full texts is asked separately, with the file name, source and size.
- **Sources:** Sherali and Adams (1998); Sherali, Lee and Kim (2005); Sherali and Lee (1996); Avis and Fukuda (1992); Emiris et al. (convex hull construction with an oracle); Sherali, Smith and Adams (2000). The references are in the [register](docs/related_work_sources.json).

## 2026-11-30 · Repository tidy-up, part 1: data, results and certificates into separate folders

**Hypothesis.** All ~270 files were in the root folder. Can we move the data, results and certificate packages into separate folders so that no earlier result or certificate changes and every script keeps working? This is an infrastructure step, not a research experiment. The user asked for the tidy-up after the run of step 39.

**Method.**

- **New layout.**
  - `data/`: input boards and the 9 × 9 control sample.
  - `results/stepNN/`: experiment outputs.
    - Every file went into the folder of the step that first mentions it in the log. Related files missing from the log (`*.jsonl`, `*_progress.log`, `*_run.log`, the round `*.npz`) went into the same folder as the main file.
    - `lp_lowvar_points_*.npz` belong to step 33.
  - `results/audit/`: the audit files.
  - `certificates/`: the certificate packages tracked in Git. The generated forum packages moved to the folder `certificates/forum_sample/`, which stays outside Git.
  - `docs/`: `ADAPTIVE_CERTIFICATE.md`, `related_work_sources.json` and `preregistration_hashes.txt`.
  - File names did not change.
  - The code (`*.py`) stayed in the root folder in this part.
- **Paths.** The function `artifact(name)` of [paths.py](sudoku_lp/paths.py) finds a file by its name.
  - The name must be unique, otherwise an error is raised.
  - New files that do not exist yet go into the folder `results/unsorted/`, which is outside Git.
  - In the scripts, `ROOT / "name"`, `Path(__file__).with_name(...)` and the command-line `--output`/`--source` type were replaced by the function `artifact`.
  - The standalone checkers import nothing from the project, not even `paths.py`. Their default paths are written directly.
- **Links.** The Markdown links of the README, the log and `docs/ADAPTIVE_CERTIFICATE.md` were pointed to the new locations. A check script found 0 broken links.
  - The text and commands of the earlier entries were left unchanged. They describe the layout of that time (see reproducibility).
- **Checks.**
  1. Every module was imported.
  2. Every package was checked with the standalone checker, and the tamper test was run.
  3. Light reruns: `lp_mechanism.py` (step 35) and the Nasty proof (step 37) with the same inputs.

### Results

- 203 files were moved with `git mv`. Git detected 202 file renames with 100% similarity. The only file that changed was `ADAPTIVE_CERTIFICATE.md`, where only links and the file paths of commands were changed.
- Every module imported. The exception is two probes with command-line arguments (`lp_full_sa2_l1_probe.py`, `lp_full_sa2_rank_probe.py`), which run code already on import and need a board number. They behaved the same way before the change.
- **Certificates:** 139/139 packages passed the standalone check: 4 tracked packages in the folder `certificates/` and 135 packages in the folder `certificates/forum_sample/`. The default package passed the check separately. The tamper test rejected every distortion.
- **Reruns:**
  - `lp_mechanism.py` gave, in 15 seconds, a byte-identical file `lp_mechanism.json`.
  - The result of the Nasty proof was identical apart from the timings: `var_low` proved at 96 anchors (132 LPs), `lowvar_mid` at 64 anchors (131 LPs), both with an exact certificate. The result file was not overwritten; the comparison was made in memory.

### Interpretation

- The tidy-up changed no result or certificate. The checked reruns gave the same outputs.
- Long experiments (for example step 39) were not run again. For them, correctness is confirmed only by the import and the path map. This is a deliberate limitation.

### Decisions

- New experiments (from step 40) write their outputs directly into the folder `paths.step_dir(N)`.
- In part 2 the code is moved into the folders `sudoku_lp/`, `verifier/` and `experiments/`.

### Open questions

- Should the commands of earlier steps be gathered into one new reproduction table in the README? Currently they apply to the layout of that time.

### Reproducibility

- **Commits:**
  - `8b98407cd2fce3e1bab356eaed0b8e51ce6010f5`: the tidy-up.
  - The last commit with the old layout is `827b225`. The commands of the earlier entries apply on this commit or an earlier one. With the new layout the same files are found by name with the function `paths.artifact`.
- **Environment:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. No new random seeds were used.

```powershell
$env:PYTHONPATH = ".deps"
python -I -S verify_adaptive_certificate.py certificates/forum_sample/user_nasty_pipeline_lowvar_mid_64_certificate.json
python -I -S check_verifier_tamper.py
python lp_mechanism.py
```

## 2026-11-30 · Repository tidy-up, part 2: code into the folders `sudoku_lp/`, `verifier/` and `experiments/`

**Hypothesis.** After part 1, can the code also be moved out of the root folder so that the results and certificates stay the same? This is an infrastructure step, not a research experiment.

**Method.**

- **Layout.**
  - `sudoku_lp/`: a common core that is closed as a package with respect to dependencies, i.e. no core module imports experiments. The core has 13 modules:
    - the candidate model (`lp_experiment*`, `lp_experiment_adaptive_9x9`, `lp_benchmark_external`);
    - preprocessing (`lp_experiment_rules_9x9`, `lp_experiment_quadratic_9x9`);
    - anchor rows (`lp_anchor_lookahead_experiment`, `analyze_adaptive_structure`);
    - exact duals (`lp_strict_dual`, `diagnose_adaptive_duals`);
    - certificate export (`export_adaptive_certificate`);
    - `lp_resume` and `paths`.
  - `verifier/`: the standard-library checker and the tamper test, which still run with `python -I -S`.
  - `experiments/`: the other 51 scripts.
- **Difference from the agreed plan.** In the plan the `sudoku_lp` modules were named by content (model, preprocessing, …). I kept the module names, because they are also the experiment scripts of steps 2–13 and the log refers to them by these names. Renaming would have broken the link with the log and changed the code that reproduces earlier results.
- **Imports.**
  - Core modules are imported as `sudoku_lp.<module>`.
  - The checker is imported as `verifier.verify_adaptive_certificate`. The exception is the tamper test, which imports the checker from its own folder so that it works with `-I`.
  - Experiments still import each other by name. The script's folder is first in `sys.path`, and the workers of the process pool get the same path.
  - `paths.ROOT` and the other `__file__`-based paths were moved one folder deeper.
  - Runs start from the root folder: `$env:PYTHONPATH = ".deps;."`.
- **Checks.**
  - Every module was imported from its folder.
  - Every package was checked with the checker from its new location, and the tamper test was run.
  - `lp_mechanism.py` was run again.
  - The Nasty proof was made through `ProcessPoolExecutor`, to check the serialisation of the job in the new layout.
  - The links and commands of the README, the log and `docs/ADAPTIVE_CERTIFICATE.md` were updated and checked for broken links.

### Results

- **Files moved:** 66 files, 13 + 2 + 51. Git detected all of them as renames. In 62 files only the import lines or the `__file__` paths changed.
- **Imports:** every module imported. The exception is the same two probes with command-line arguments as in part 1. They have the same `IndexError`.
  - One import was found and fixed that was followed by a comment and that the automatic replacement had missed (`lp_vector_prefilter.py`).
- **Certificates:** 139/139 packages passed the check. The default package passed the check separately. The tamper test rejected all 28 distortions and accepted the unchanged packages.
- **Reruns:**
  - `lp_mechanism.json` was byte-identical.
  - The Nasty result through the process pool was identical apart from the timings: `var_low` at 96 anchors with 132 LPs, `lowvar_mid` at 64 anchors with 131 LPs, both with an exact certificate.
- **Links:** there were 0 broken links. 16 links were updated in the README, 77 in the log and 4 in `docs/ADAPTIVE_CERTIFICATE.md`.

### Interpretation

- Code and data are now separated, and the results and certificates did not change.
- Long multi-worker runs (for example step 39) were not repeated. The working of the process pool was checked on Nasty.

### Decisions

- New steps are written into the folder `experiments/` and their outputs into the folder `paths.step_dir(N)`.
- New log entries use commands of the form `python experiments/<script>.py`.

### Open questions

- Is it worth giving the core modules descriptive names later, keeping the old names as compatibility modules? This is worth doing only once the core code stabilises, for example after step 41.

### Reproducibility

- **Commit:** `9ffee67549f2a26ef496d931c3af12de7b310304` (part 2). Part 1 is in commits `8b98407` and `e1c9b45`.
- **Environment:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. No new random seeds were used.

```powershell
$env:PYTHONPATH = ".deps;."
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/user_nasty_pipeline_lowvar_mid_64_certificate.json
python -I -S verifier/check_verifier_tamper.py
python experiments/lp_mechanism.py
python experiments/lp_user_puzzle.py nasty
```

## 2026-11-30 · Step 39 addendum · Were later boards slower because the workers wore out?

**Hypothesis.** The user's observation: in step 39 the first boards finished in about 10 minutes, the later ones in hours. Did the worker processes slow down with reuse, for example because of memory accumulation, or were the later boards simply harder? Reference: step 39, results in commit `52bc916`.

**Method.**

- The records have no separate timings by step. So I reconstructed the schedule of the workers:
  - `ProcessPoolExecutor` takes jobs in submission order;
  - the order comes from the function `boards()`: first Nasty, then `BOARD_REMOVALS` by board number;
  - the simulation has 5 workers, and the duration of every job comes from the record.
- The reconstructed completion order had to match the file `lp_multi_solution_progress.log`.
- In addition:
  - I searched the code for global caches (`lru_cache`, global variables);
  - I took the memory of the workers measured at the end of the run (`tasklist`, 16:40).

### Results

- The reconstructed completion order matched the progress log for all 16 boards.
- **The slowest board, no. 197−0 (5.1 h, 192 anchors, 8 solutions), started right at the beginning of the run with a fresh worker.**
- **A reused worker did not slow down.**
  - Example: worker 2 did in sequence the boards 101−20, 284−4, 311−56, 318−34, 318−54 and 343−68.
  - Its 96-anchor boards took 0.20 h and 0.17 h. On fresh workers the 96-anchor boards took 0.17–0.27 h.
- **The duration depended on the size, not on the order:**

  | Size | Duration |
  | ---: | --- |
  | 96 anchors | 0.17–0.27 h |
  | 128 anchors | 0.51–0.77 h (284−45: 1.55 h) |
  | 192 anchors | 2.97–5.14 h |

  The boards that needed 192 anchors (343−42, 343−68, 371−28 and probably 339−62) were at the end of the list because of the numerical order. That is why they also started and finished later.
- **Memory:** at the end of the run there were 4 idle workers, each 78–80 MB. The active worker (339−62, 192-anchor model) used 677 MB. Memory was released after every job.
- **Caches:** the code has only the file index of `paths`, which is small and does not grow.
- **Correction:** no. 339−62 started 2.02 h after the start of the run and ran until the stop for about 4.2 h. Earlier in the conversation I said "about 6 h", but 6 h 10 min was the duration of the whole run, not of this board. The README has been corrected.

### Interpretation

- The data show no wear of the workers or accumulation of memory. The longer time of the later boards comes from the large, 192-anchor boards happening to be at the end of the list.
- The conclusion rests on the reconstruction of the schedule and one memory measurement. There are no separate LP times, because they were not stored.

### Decisions

- In step 41 the time of every size and check is stored separately. In addition the boards are ordered by expected difficulty from largest to smallest, so that long jobs do not end up last.

### Open questions

- Does the time of the 192-anchor LPs come from IPM or from the strict-slack LP of the certificate? The timings of step 41 will show this.

### Reproducibility

- The data are in commit `52bc9165d4104829ae35c8b9dd75f6480321dd57`. The schedule was reconstructed with a few lines of Python (5 workers, submission order `boards()`, durations from the file `lp_multi_solution.jsonl`). No new LPs were run.

## 2026-11-30 · 40 · Variance, mean, maximum, zero frequency, single-point fractionality and random choice

**Hypothesis.** We find out whether `var_low` works because of the variance or whether a simpler signal is enough.
- For comparison there are the mean, the maximum and the zero frequency.
- In addition we compare with the fractionality of a single LP point. The classical choice of a partial RLT is the most fractional variables ([Sherali and Lee 1996](https://doi.org/10.1016/0166-218X(95)00060-5)).
- The plan came from the user's preliminary literature search (see the plan of steps 40–45).
- The pre-registration is in commit `33871d4` ([code](experiments/lp_ordering_compare.py)).

The main measure is P96, i.e. how many open boards get a certificate with at most 96 anchors:
- **H1:** `var_low` ≥ `mean_low` + 3;
- **H2:** `var_low` ≥ `zero_frequency` + 3;
- **H3:** `var_low` ≥ `fractional_single` + 5;
- **H4:** `var_low` ≥ the best random ranking + 5.

Decision rule: if H1 and H2 both fail, a simpler signal is enough. Then one should write "near-zero candidates", not "low variance".

**Method.**

- **Sample:** 40 new boards from the Tdoku collection `forum_hardest_1905_11+`.
  - The lines were chosen with `Random(40).sample` from the lines step 34 did not use. The overlap with step 34 is 0.
  - `data.zip` and the hash of the collection were checked.
  - The preprocessing was the same as in step 34.
- **Base points:** for every open board, 128 base-model points (Gaussian seeds 0–127). From them nine rankings were computed:
  - value-based: `var_low`, `mean_low`, `max_low`, `zero_frequency` (the share of points where \(x_i \le 10^{-6}\)) and `lowvar_mid`;
  - `fractional_single`: \(\lvert x_i-0.5\rvert\) at the point of seed 0;
  - random: `random_0..2`.
- **Ties:** in every ranking, ties were broken with the same random permutation (`default_rng(1000)`).
- **Equal budget:** every ranking got 64, 96 and 128 anchors. There was no all-candidates stage.
- **Certificate:** the step 34 test. Every certificate was found with the strict-slack dual, packaged and checked with the standard-library checker.
- **Run:** 5 workers, nothing else ran.
- **Smoke test:** before the pre-registration it was made outside the sample, on line 1814 of step 34. This is recorded in the pre-registration and is not part of the results.

### Results

[Results](results/step40/lp_ordering_compare.json) · [Progress](results/step40/lp_ordering_compare_progress.log)

- **Sample:** of 40 boards, 10 were solved by conditioning and 30 went into the comparison. There were 0 errors.
- **Packages:** 269 packages were made, and each passed the standalone check during the run.
- **Stages without a certificate:** at every stage where the wrong weight was at most \(10^{-6}\), an exact certificate was found. All 12 integral stages without a certificate were models whose real wrong weight was 33–47.
- **Computation time:** 7.4 CPU hours in total.

| Ranking | P64 | P96 | P128 | Median time (s) | Jaccard with `var_low`, k = 64 / 96 / 128 |
| --- | ---: | ---: | ---: | ---: | --- |
| `var_low` | 13 | **30** | 30 | 61 | – |
| `max_low` | **20** | **30** | 30 | **30** | 0.61 / 0.62 / 0.61 |
| `lowvar_mid` | **20** | 29 | 30 | **30** | 0.34 / 0.50 / 0.60 |
| `mean_low` | 3 | **30** | 30 | 84 | 0.74 / 0.68 / 0.68 |
| `zero_frequency` | 3 | 28 | 30 | 93 | 0.66 / 0.61 / 0.63 |
| `fractional_single` | 2 | 16 | 30 | 122 | 0.08 / 0.19 / 0.34 |
| `random_0` / `1` / `2` | 3 / 2 / 3 | 20 / 23 / 21 | 30 / 29 / 30 | 80–89 | 0.17 / 0.27–0.28 / 0.40 |

- **Hypotheses:**
  - **H1 was rejected** (30 vs 30).
  - **H2 was rejected** (30 vs 28).
  - **H3 was confirmed** (30 vs 16).
  - **H4 was confirmed** (30 vs 23).
- **P96 hit the ceiling.** Three value-based rankings proved all 30 boards with 96 anchors. Step 34 pointed to this in advance: there `var_low` was sufficient on all 23 boards already with 96 anchors. I did not take this ceiling into account in the pre-registration.
- **The secondary measure P64 separates the rankings clearly.** Pairwise comparisons at 64 anchors:
  - `var_low` vs `mean_low`: 10 wins, 0 losses;
  - `var_low` vs `zero_frequency`: 10 wins, 0 losses;
  - `max_low` vs `var_low`: 8 wins, 1 loss;
  - `lowvar_mid` vs `var_low`: 8 wins, 1 loss;
  - `max_low` vs `lowvar_mid`: 3 wins, 3 losses.
- **Other measures:**
  - Tied scores at the median: `max_low` 172, `zero_frequency` 125, `fractional_single` 216, `var_low` 7, `mean_low` 4 (222 candidates on average).
  - Spearman correlation with \(C_{ii}\): \(\mu\) 0.77, max 0.74, zero frequency 0.67, single-point fractionality −0.26.
  - Computing the 128 points took a median of 0.9 s.

### Interpretation

- **The pre-registered decision rule fired formally, but I do not apply it.** H1 and H2 failed only because the main measure hit the ceiling. The premise of the rule, that a simpler signal works as well, holds only at 96 anchors, where every value-based ranking is sufficient anyway.
  - With a smaller budget it is the other way round: the mean and the zero frequency stay at the level of a random choice (3/30), the variance does not (13/30).
  - This conclusion is drawn from the secondary measure. Confirming it needs a new pre-registered experiment with P64 as the main measure.
- **Nearness to zero alone does not explain the result.** `mean_low` and `zero_frequency` also choose mainly candidates that are almost always zero (Jaccard with `var_low` 0.61–0.74). They are still not sufficient at 64 anchors. What matters is which near-zero candidates get into the first 64.
- **The maximum is better than the variance.** `max_low` and `lowvar_mid` proved 20/30 boards at 64 anchors, and their median time was half as long (30 s vs 61 s).
  - `max_low` prefers candidates that do not become large at any optimum.
  - There is only a hypothesis for an explanation, not checked: `zero_frequency` puts all candidates that are always zero in a random order. `var_low` and `max_low` also distinguish the candidates that are rarely and slightly non-zero. Since `max_low` had 172 tied scores, part of its ranking is random too.
- **Single-point fractionality is worse than a random choice** (P96 16 vs 20–23). According to step 31a, choosing the most uncertain was bad too. The classical choice of a partial RLT does not suit ranking anchors here.
- **Scope:** 30 boards from one collection, one tie-breaking permutation and one scouting seed.

### Decisions

- The paper will not say "near-zero candidates are enough". The secondary measure shows that a statistic over several points (variance or maximum) matters.
- The next step is a confirmatory experiment:
  - main measure P64;
  - a new sample;
  - `max_low`, `lowvar_mid` and `var_low` are compared;
  - several tie-breaking seeds;
  - in addition `max_low` without random tie-breaking (ties by `var_low`).

  The place of this experiment in the plan (before or after step 41) must be agreed with the user.

### Open questions

- Does the advantage of `max_low` hold on a new sample, with P64 as the main measure?
- What part of the `max_low` ranking comes from the random breaking of ties?
- Why does `zero_frequency` fall behind at 64 anchors, although it also chooses near-zero candidates? It should be checked whether the decisive factor is the size of the few non-zero values among the 128 points.

### Reproducibility

- **Commits:**
  - `33871d43164b62712cf474452c9a188547b84237`: pre-registration and code;
  - `547ffc725bb76d6ab44e341f19809ccc2a11b379`: results.
- **Packages:** the folder `certificates/forum_sample/step40/`, outside Git.
- **Environment:** Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, i7-13700K, 5 workers.
- **Seeds:**
  - sample `Random(40)`, leaving out the `Random(34)` lines of step 34;
  - base points `default_rng(0..127)`;
  - ties `default_rng(1000)`;
  - random rankings `default_rng(0..2)`;
  - scouting `Random(0)`.
- **Data:** the `data.zip` of step 16 (SHA-256 `9be0601c…`) is outside Git.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_ordering_compare.py --zip <path>\data.zip
```

## 2026-11-30 · 40b · Confirmatory experiment at 64 anchors: `max_low`, `lowvar_mid` and `var_low`

**Hypothesis.** The main measure of step 40 hit the ceiling. The secondary measure P64 suggested that `max_low` and `lowvar_mid` are better than `var_low`: both 20/30 vs 13/30, with 8 wins and 1 loss in pairs. The user chose as the next step a confirmatory experiment where P64 is the main measure. The pre-registration is in commit `371576c` ([code](experiments/lp_ordering_confirm.py)). We checked whether the result repeats on a new sample when compared pairwise with `var_low`, using an exact one-sided sign test (p < 0.05):

- **H1:** `max_low_t0` is better;
- **H2:** `lowvar_mid` is better;
- **H3:** `max_low` with all three tie-breakings (t0, t1, t2) is better;
- **H4:** `max_var` (maximum, ties by variance) is better.

Decision rule: if H1 and H3 hold, `max_low` becomes the default ranking. Otherwise `var_low` and `lowvar_mid` stay.

**Method.**

- **Sample:** 60 new `forum_hardest_1905_11+` boards.
  - The lines were chosen with `Random(41)`. Lines used by step 34 and step 40 were not used. The overlap with both is 0.
  - The preprocessing was the same as in step 34.
- **Base points:** the same 128 points as in steps 33–40.
- **Rankings:** `var_low`, `lowvar_mid`, `max_low_t0..t2` (ties `default_rng(1000..1002)`), `max_var` and `random_0`.
- **Certificate:** the `prove()` function of step 40 unchanged, sizes 64 and 96.
- **Run:** 5 workers.
- **Smoke test:** before the pre-registration it was made outside the sample, on line 3890 of step 40. It repeated the result of step 40. The packages were deleted.
- **Side load:** from about 20:20 until the end of the run (21:03) the user's game (Worms) ran on the machine. It affected only the times. Every LP stayed far below the 3600 s limit, and the certificates were checked exactly.

### Results

[Results](results/step40/lp_ordering_confirm.json) · [Progress](results/step40/lp_ordering_confirm_progress.log)

- **Sample:** of 60 boards, 12 were solved by preprocessing (conditioning) and 48 went into the comparison. There were 0 errors.
- **Packages:** 320 packages were made, each passed the check during the run.
- **Stages without a certificate:** in every stage where the wrong weight was at most \(10^{-6}\), an exact certificate was found.
- **Computation time:** 6.6 CPU hours.

| Ranking | P64 (of 48) | P96 | Pairs vs `var_low` (wins / losses) | p (one-sided) |
| --- | ---: | ---: | --- | ---: |
| `lowvar_mid` | **24** | 48 | **15 / 3** | **0.004** |
| `max_low_t2` | 19 | 48 | 9 / 2 | 0.033 |
| `max_low_t0` | 18 | 47 | 8 / 2 | 0.055 |
| `max_var` | 18 | 48 | 8 / 2 | 0.055 |
| `max_low_t1` | 17 | 48 | 7 / 2 | 0.090 |
| `var_low` | 12 | 48 | – | – |
| `random_0` | 2 | 33 | – | – |

- **Hypotheses:**
  - **H2 was confirmed** (p = 0.004).
  - **H1 was rejected** (p = 0.055).
  - **H3 was rejected**: for t1, p = 0.090.
  - **H4 was rejected** (p = 0.055).
- **Descriptive results:**
  - `max_low_t0` vs `lowvar_mid`: 4 wins, 10 losses.
  - Tie-breaking did not change the first 64 anchors of `max_low`: the median Jaccard of the anchor sets of t0 and t1 was 1.0.
  - No board had a candidate whose maximum was at most \(10^{-6}\). The tied maxima are at higher values.
  - Jaccard with `var_low` at 64 anchors: `max_low` 0.62, `lowvar_mid` 0.27, random 0.16.
- **Times:** the median time per ranking was 79–91 s, in step 40 it was 30–122 s. The times are not comparable, because part of the run was under side load and the sample was different.

### Interpretation

- **`lowvar_mid` is reliably better than `var_low`.** Three independent samples now show this:
  - step 33: better or equal on 5/5 boards at 64;
  - step 40: 20 vs 13;
  - step 40b: 24 vs 12, p = 0.004.

  `lowvar_mid` first chooses the low-variance candidates whose mean is between 0.1 and 0.9. Its anchor set overlaps little with `var_low` (Jaccard 0.27), but complements it. The user's original idea from step 33, that the stably fractional candidates are the most interesting, is thereby confirmed.
- **The advantage of `max_low` probably exists, but it is smaller than it looked in step 40.** All four `max` variants were better in direction (17–19 vs 12), but three of four stayed above the p = 0.05 limit. The result of step 40 was partly sample chance (regression to the mean). I do not change the preconditions after one hypothesis has been confirmed.
- **Tie-breaking does not explain `max_low`**, because the first 64 anchors did not depend on it.
- **Scope:** one collection (`forum_hardest_1905_11+`), one scouting seed and 9 × 9 boards.

### Decisions

- By the pre-registered rule `max_low` is not adopted as the default ranking.
- The default ranking of the pipeline becomes `lowvar_mid` (the confirmation of H2 together with steps 33 and 40). `var_low` stays as a comparison, because every earlier result was proved with it.
- From now on the README describes the selection rule as: "low variance, with stably fractional candidates first".

### Open questions

- Is a combination of `lowvar_mid` and `max_low` (stably fractional candidates first, then the smallest maximum) better still? This should be tested with a separate pre-registration.
- Why do stably fractional anchors help? By the division of roles of step 35, low-variance anchors are bounders. Fractional anchors may be the places where the certificate needs an extension (M2).

### Reproducibility

- **Commits:**
  - `371576c929fe5af780a3a8bc12cd39dba5858432`: pre-registration and code;
  - `8e052d1de7fd214b08e1d4a0c95fc92f5b65504c`: results.
- **Packages:** the folder `certificates/forum_sample/step40b/`, outside Git.
- **Environment:** the same as in step 40. From about 20:20 a game ran in parallel.
- **Seeds:**
  - sample `Random(41)`, leaving out the samples of steps 34 and 40;
  - base points `default_rng(0..127)`;
  - ties `default_rng(1000..1002)`;
  - random ranking `default_rng(0)`;
  - scouting `Random(0)`.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_ordering_confirm.py --zip <path>\data.zip
```

## 2026-11-30 · 40c · Tied candidate pairs and the anchor budget

**Hypothesis.** The user brought two ideas from a Kryptos K4 side study. First, it pays to look for relations between candidates that are determined although neither candidate is determined on its own. Second, some anchors may be derivable from others (the K2 "fourth anchor"). In our lift, anchor `a` adds only the rows "`x_a` × group equation". Therefore a relation `x_a + x_b = 1` does not make the rows of anchor `a` a linear combination of the rows of anchor `b`, and redundancy remains an empirical question ([code](sudoku_lp/lp_experiment_adaptive_9x9.py)). Such a relation does have a direct effect on the rankings, though: if `x_a ± x_b` is constant on the base polytope, then `C_aa = C_bb` exactly. Then `var_low` puts the pair side by side, while `max_low` takes one of a complementary pair. We checked whether the advantage of `max_low` in steps 40 and 40b comes partly from `var_low` spending its budget on tied pairs. The pre-registration is in commit `59a673c` ([code](experiments/lp_anchor_relations.py)).

- **Measure W64:** how many of the first 64 anchors of a ranking are constant or tied to some earlier anchor.
- **H1 (premise):** W64(`var_low`) > W64(`max_low`), sign test, p < 0.05.
- **H2 (mechanism):** on boards where `var_low` proves with 64 anchors, W64(`var_low`) is smaller than on the others (Mann–Whitney, one-sided, p < 0.05).

Decision rule:

- H1 and H2 hold → pre-register a ranking that skips tied anchors (40d);
- only H1 holds → the pairs exist but do not explain the result; continue with anchor ablation (40c (c));
- H1 does not hold → the pair explanation is rejected.

**Method.**

- **Data:** the 30 open boards of step 40 and the 48 of step 40b, 78 in total, with the stored certificate sizes. No new sample or new certificates were made.
- **Reconstruction:** the preprocessing, the 128 base points and the rankings of every board were recomputed with the code of those steps. The computed diagnostics had to equal the stored ones.
- **Relations, exactly:** the reduced row echelon form of the 0/1 matrix `A` of the group equations was computed in rational numbers, and from it a null-space basis `N`.
  - `x_a − x_b` is constant ⇔ `N[a] = N[b]`.
  - `x_a + x_b` is constant ⇔ `N[a] = −N[b]`.
  - `x_a` is constant ⇔ `N[a] = 0`.
  - A sum relation is "local" if `{a, b}` is itself a group (two candidates are left in the unit), otherwise "derived".
- **Smoke test:** before the pre-registration it was made outside the sample, on line 1814 of step 34.
  - The exact and the numerical rank were both 153.
  - All 22 relations are in the row space and constant on the 128 points.
  - 600 random untied pairs are not in the row space.

### Results

[Results](results/step40/lp_anchor_relations.json)

- **Reconstruction:** all 78 boards were reconstructed exactly. Two boards (40: line 48306, 40b: line 9838) had one candidate whose maximum was at most \(10^{-6}\). There may also be relations there that this method does not see.
- **Relations:**
  - there were 1089 local sum relations, on all 78 boards;
  - there were 40 derived sum relations, on 16 boards;
  - there were 443 difference relations `x_a = x_b`, on 76 boards;
  - there were no constant candidates.
  - The constants were always `sum = 1` or `diff = 0`.
- **Mean W64 by ranking:**

  | Ranking | W64 |
  | --- | ---: |
  | `fractional_single` | 5.3 |
  | `lowvar_mid` | 3.2 |
  | random | 1.6–1.7 |
  | `var_low` | 1.45 |
  | `max_low` (step 40) | 1.23 |
  | `mean_low`, `zero_frequency` | 0.7 |
  | `max_low_t0..t2`, `max_var` (step 40b) | 0.56–0.58 |

- **H1 was confirmed:** `var_low` spent more anchors on tied pairs than `max_low` on 32 boards and fewer on 8 boards, p = 9·10⁻⁵.
- **H2 was rejected, and in the opposite direction:**

  | Ranking | Board proved with 64 anchors | Not proved | p ("smaller") |
  | --- | --- | --- | ---: |
  | `var_low` | 2.44 (n = 25) | 0.98 (n = 53) | 0.99 |
  | `lowvar_mid` | 3.75 | 2.50 | 0.98 |
  | `max_low` | 1.16 | 0.50 | 0.99 |

- **Side analysis (not pre-registered, exploratory):**
  - Spearman of W64(`var_low`) with the number of candidates: −0.16.
  - On the boards that `var_low` proved there were on average 15.6 local sum relations, on the others 13.2 (Mann–Whitney "greater" p = 0.02).
  - For `lowvar_mid` there was no such difference (14.1 vs 13.8).
- **Computation time:** about 4 minutes, one process. The exact algebra took about 0.02 s per board.

### Interpretation

- **Tied pairs exist, and `var_low` takes more of them than `max_low`.** They are mainly units with two candidates and their chains. Derived, non-local sum relations are rare (40 relations over 78 boards).
- **The pairs do not explain the advantage of `max_low`.** If tied anchors were a wasted budget, the proved boards should have fewer of them. In all three rankings they have more. The best ranking, `lowvar_mid`, also spends the most on them (3.2). So "tied anchors are waste" is not true, at least not by this measure.
- **The opposite direction cannot be read as a cause either.** The side analysis points to a confounder: boards with more two-candidate units seem to be easier for `var_low`. Whether anchoring both members of a pair helps in itself, for example as a complete split of the two-candidate case, remains open.
- **Scope:** only pair relations of the form `x_a ± x_b = c` were considered. More general linear dependencies and the actual redundancy of the rows of anchors in the lifted model were not measured.

### Decisions

- By the pre-registered rule (H1 holds, H2 does not), step 40d is dropped, i.e. a ranking that skips pairs is not tested. The data suggest rather that it would make things worse.
- The user's idea 2 continues directly: anchor ablation (40c (c)). From the existing 64-anchor certificates, anchors are removed greedily to see what the minimal sufficient set is and which anchors turn out to be redundant. This is LP work, hence a separate pre-registration.

### Open questions

- Does anchoring both members of a tied pair help the certificate (a split of the pair), or is it only a feature of the board's structure? It can be checked with ablation.
- What part of the 64 anchors is actually needed for the certificate, and can it be explained algebraically?
- Does the number of local sum relations predict the number of anchors needed (the user's point 4)? The p = 0.02 of the side analysis is exploratory and needs confirmation on new boards.

### Reproducibility

- **Commits:**
  - `59a673cabb77705786364a5d815822877a4dfa04`: pre-registration and code;
  - `cc9ded44058f7b82db0c8ac3a628024e1a25cc6d`: results.
- **Environment:** the same as in step 40. Nothing else ran in parallel.
- **Seeds:** the seeds of steps 40 and 40b, base points `default_rng(0..127)`. There is no new randomness.
- **Side analysis:** made from the results JSON with a few lines of Python (`scipy.stats.mannwhitneyu`).

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_anchor_relations.py
```

## 2026-12-01 · 40c (c) · Anchor ablation: how many of the 64 anchors does the certificate actually need?

**Hypothesis.** The user's point 2 from the Kryptos K2 experiment: there, the fourth anchor was algebraically recoverable from the others. Can anchors be removed from the 64-anchor certificates of `lowvar_mid` without losing the certificate, and are the removable anchors exactly the members of the tied pairs of step 40c? The pre-registration is in commit `cb8fb05` ([code](experiments/lp_anchor_ablation.py)), with a bug fix in commit `39c2c11` (see below).

- **H1:** the median number of removed anchors is ≥ 8.
- **H1b** (added after a smoke test that removed 40, before the results of the sample): the median of the remaining set is ≤ 32.
- **H2:** the removal rates of tied and untied anchors differ (two-sided sign test, p < 0.05); the direction is reported.
- **H3:** every final set gets a checked exact certificate.

Decision rule: H1 → the anchor budget has slack, and the next steps look at what the remaining sets have in common. H2 in favour of tied anchors → the K2 picture holds, and a ranking that skips pairs deserves a separate pre-registered experiment. H2 the other way → tied anchors carry the certificate.

**Method.**

- **Data:** the boards of steps 40 and 40b that `lowvar_mid` proved with 64 anchors (20 + 24 = 44). The preprocessing, the base points and the ranking were recomputed, and the stored diagnostics had to be reproduced.
- **Ablation:** start with the first 64 anchors. The check is the uniqueness LP of steps 34–40: wrong weight ≤ \(10^{-6}\). Removing the anchors was tried in reverse order (the 64th anchor first), in one pass. If the check still held without an anchor, it was left out. The result is minimal only with respect to this order, not a true minimum.
- **Certificate:** the final set was proved exactly with `prove()` of step 40 and checked with the standard-library checker.
- **Tied anchor:** an anchor whose class in step 40c contains another anchor of the original set of 64.
- **Run:** 5 workers, nothing else ran.
- **Bug and fix:** in the first run, 15 boards of step 40 aborted at once because of the reconstruction check. The reason: `job()` changed the value of `step40.SIZES` for the final certificate, and the diagnostics of the same worker's next step-40 board were computed with the wrong sizes. The check worked correctly; no board passed wrongly. The fix (`39c2c11`) restores `SIZES = (64, 96, 128)` at the start of every job. The resume logic reran only these 15 boards. The analysis did not change.
- **Smoke test:** outside the sample, on line 1814 of step 34: of 64, 24 remained, all 4 tied pairs were removed, and the exact certificate was checked.

### Results

[Results](results/step40/lp_anchor_ablation.json) · [Progress](results/step40/lp_anchor_ablation_progress.log)

- **Sample:** 44/44 boards, 0 errors, 0 check-LP errors. The median check time was 2.6 s, 2–14 min per board.
- **H3 was confirmed:** the exact certificate of every final set was checked.
- **H1 was confirmed:** a median of 19.5 anchors was removed (range 6–51).
- **H1b was rejected:** a median of 44.5 anchors remained. The distribution is bimodal: on 11 boards 13–25 anchors sufficed, on 22 boards 45–58 remained.
- **H2 was confirmed, in favour of tied anchors:**
  - on average 65% of the tied anchors were removed, 37% of the untied anchors;
  - by board the rate of tied anchors was greater on 34 and smaller on 7 boards, p = 2.5·10⁻⁵;
  - over all anchors together: tied 69% (n = 292), untied 34% (n = 2524).
- **Check of the order effect** (descriptive): the reverse order favours removing from the end of the ranking. The mean position of tied anchors was 34.2, of untied anchors 31.2. The removal rate of tied anchors was higher in every quarter of the ranking:

  | Positions | Tied | Untied |
  | --- | ---: | ---: |
  | 0–15 | 0.63 | 0.17 |
  | 16–31 | 0.55 | 0.21 |
  | 32–47 | 0.74 | 0.32 |
  | 48–63 | 0.83 | 0.68 |

- **By pairs** (215 pairs whose two members were both in the original set): both were removed in 118 cases, one in 85, neither in 12.
- **Removed vs remaining** (descriptive): μ 0.24 vs 0.19, \(C_{ii}\) 0.048 vs 0.043. On every board all 64 anchors had μ in the range [0.1; 0.9].
- **Exploratory side view** (37 boards, before the rerun finished, not pre-registered): the number of remaining anchors fell with the number of local sum relations (Spearman −0.39, p = 0.02) and with the number of rankings that proved the board with 64 anchors (−0.48, p = 0.002). There was no relation with the board size. Step 40d checks this on new boards.

### Interpretation

- **The anchor budget has slack, but rarely a lot.** On half of the boards about 45 anchors of 64 suffice. A small share of boards manage with 13–25 anchors. These are the boards that almost every ranking proves.
- **Tied anchors are redundant more often.** This is the direction of the K2 picture: when the values of two candidates are linearly tied, the second anchor carries less new information. The picture is not clean "one of the pair is derivable", though: more often both members of a pair were removed (118 vs 85). So tied anchors are rather less needed in general, not only copies of each other.
- **The conflict with step 40c seems to resolve.** In step 40c the proved boards had more tied anchors. If tied anchors are mostly redundant and boards rich in two-candidate units are easy, both results fit together: tied anchors are a feature of an easy board, not the cause of the certificate.
- **Scope:** one reverse order, one ranking (`lowvar_mid`), one collection. The true minimal set may be smaller.

### Decisions

- By the pre-registered rule:
  - H1 → the next steps look at what the remaining sets have in common (relation to the group-anchor step 42);
  - H2 in favour of tied anchors → a ranking that skips pairs deserves a separate pre-registered experiment. This overrides the decision of step 40c to drop 40d. This experiment is now called 40e, because 40d is already the confirmation of the predictors.
- Removing tied anchors alone frees little: on average 3.2 anchors of 64 (step 40c). A larger gain would come from understanding the structure of the remaining set.

### Open questions

- What is the true minimal set? Does another removal order (for example random) give a smaller one?
- What do the sets sufficient with 13–25 anchors have in common (position on the board, units, roles in the sense of step 35)?
- Does `lowvar_mid` that skips pairs prove more boards with 64 anchors (40e)?

### Reproducibility

- **Commits:**
  - `cb8fb05636cd8db2b185fb777b64c7de11ed3172`: pre-registration and code;
  - `39c2c11c5474cccda81dbb80451103770fbba4ed`: bug fix (restoring `SIZES`);
  - `a08a548b813c6e2daa20b94962d364ae9efcdcf0`: results.
- **Packages:** the folder `certificates/forum_sample/step40c/`, outside Git.
- **Seeds:** the seeds of steps 40 and 40b, no new randomness.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_anchor_ablation.py
```

## 2026-12-01 · Night queue: pre-registrations and locking the hold-out sample

Three experiments (40d, 41a, 41b) were pre-registered before the run. The SHA-256 of the scripts and the time (2026-12-01T00:44:20+02:00) are in the file `docs/preregistration_hashes.txt`. The Git commit was made only in the morning, because no commits were made unattended at night. Before commit `43e131cb1f775f1d10591fd267e73d3d565ceb2e` the hashes were recomputed and all matched, so the scripts and the hold-out sample were not changed after the run.

**Hold-out sample:** the file `data/holdout_forum_hardest_1905.json`, 100 lines from the collection `puzzles4_forum_hardest_1905` (seed 2026). All `puzzles5` puzzles are excluded. The hold-out sample is not looked at before the final claims.

## 2026-12-01 · 40d · Do the predictors of step 40c (c) hold on new boards?

**Hypothesis.** The exploratory side view of step 40c (c) found that the number of remaining anchors is smaller on boards with more local sum relations (Spearman −0.39) and on boards that more rankings prove with 64 anchors (−0.48). These results were found after seeing the data, so we check them on new boards. Code: [lp_predictor_confirm.py](experiments/lp_predictor_confirm.py), pre-registration `43e131cb1f775f1d10591fd267e73d3d565ceb2e`.

- **H1:** Spearman(local sum relations, remaining) < 0.
- **H2:** Spearman(number of rankings that prove with 64 anchors, remaining) < 0.
- **H3:** on boards that `lowvar_mid` proves with 64 anchors there are more local sum relations (Mann–Whitney, one-sided).

**Method.**

- **Data:** 60 lines from the collection `forum_hardest_1905`, chosen with the seed `Random(42)`. The lines of steps 34, 40 and 40b are excluded.
- **On every board:**
  - a proof attempt of `var_low`, `lowvar_mid` and `max_low_t0` with 64 anchors;
  - the pair relations of step 40c;
  - if `lowvar_mid` proved, the ablation of step 40c (c) and an exact certificate of the final set.
- **Run:** 5 workers, 00:44–02:39.
- **Smoke test:** outside the sample, on line 1814 of step 34: 24 remained, certificate checked.

### Results

[Results](results/step40/lp_predictor_confirm.json)

- **Sample:** 60 boards, 0 errors. 13 boards were solved by conditional preprocessing; 47 were analysed.
- **Proved with 64 anchors** (of 47):

  | Ranking | Proved |
  | --- | ---: |
  | `var_low` | 15 |
  | `lowvar_mid` | 24 |
  | `max_low_t0` | 20 |

  Pairwise:
  - `lowvar_mid` vs `var_low`: 10 boards only by the first, 1 only by the second, p = 0.006;
  - `lowvar_mid` vs `max_low_t0`: 7 vs 3, p = 0.17.

  This is an independent replication of the choice of step 40b.
- **Ablation** (24 boards):
  - 10–57 anchors remained, median 38;
  - 22 final sets got an exact certificate;
  - 2 sets (lines 18078 and 27729, with 25 and 37 remaining) stayed without an exact certificate: the strict-slack dual gave the status `Unknown` and rationalisation failed.

  These two sets also passed the numerical check. Line 27729 needed 5572 s for the ablation.
- **H1 was rejected:** ρ = −0.02, p = 0.46 (n = 24).
- **H2 was confirmed:** ρ = −0.41, p = 0.022 (n = 24).
- **H3 was rejected:**
  - the boards proved by `lowvar_mid` had on average 13.75 local sum relations, the others 13.57, p = 0.60;
  - in the `var_low` split (descriptive) 13.8 vs 13.6.

### Interpretation

- **The number of local sum relations predicts nothing.** The relation of step 40c (c) (−0.39) and the `var_low` difference of step 40c (15.6 vs 13.2) did not repeat. They were probably chance or depended on the sample. So the interpretation of step 40c (c), "boards rich in two-candidate units are easy", must also be withdrawn.
- **Only the general "easiness" feature repeats:** boards that more rankings prove need fewer anchors. This is almost tautological (both measure the easiness of the board) and does not explain the cause.
- **The advantage of `lowvar_mid` over `var_low` repeated on new boards** (24 vs 15). The choice of the default ranking stands.
- **Two final sets stayed without an exact certificate.** The reason is certificate construction close to the limit, not a wrong result. Still, they must not be counted as proved.

### Decisions

- Pair relations as a simple predictor drop out. The rationale of step 40e (the ranking that skips pairs) remains on the basis of H2 of step 40c (c): tied anchors are more often redundant. The gain is small, though, 3.2 anchors on average.
- The two ablation sets without an exact certificate are marked separately. They go back into the certificate builder later with a larger box.

### Open questions

- What predicts the easiness of a board apart from tautological features?
- Why did the strict-slack dual give the status `Unknown` on lines 18078 and 27729?

### Reproducibility

- **Commits:** `43e131cb1f775f1d10591fd267e73d3d565ceb2e` (pre-registration, code), `e68228ec6e6c1362047ca30e42cadc514c50505f` (results).
- **Seed:** `Random(42)` for the sample, no other randomness.
- **Packages:** `certificates/forum_sample/step40d/`, outside Git.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_predictor_confirm.py
```

## 2026-12-01 · 41a · The three unfinished boards of step 39 with timing

**Hypothesis.** Three boards of step 39 remained unfinished because of a time or LP limit. Do a 5 h budget per board (certificates included) and an early stop at the first fractional sample point bring them to the end? Code: [lp_multi_solution_timed.py](experiments/lp_multi_solution_timed.py).

- **H1:** at least 2 boards of 3 reach the numerical form P = conv(S) and the reference count.
- **H2:** no proved count differs from the reference count.

**Method.** The method is the same as in step 39 (`var_low`, sizes 64, 96, 128, 192, all). Added:

- timing of every LP;
- an early stop;
- the vertex-duplicate fix;
- a 5 h budget;
- 3 workers; 41b ran at the same time with one process.

Duration 02:39–05:33.

### Results

[Results](results/step41/lp_multi_solution_timed.json) · [Progress](results/step41/lp_multi_solution_timed_progress.log)

| Board | Outcome | Time | 192 anchors: sample / check | Certificates |
| --- | --- | ---: | --- | --- |
| #339−62 | **COUNT(6) proved**, reference 6 | 10406 s | 1550 s / 2152 s (11 LPs, slowest 759 s) | 11/11, duals 6255 s |
| #257−68 | **COUNT(4) proved**, reference 4 | 7877 s | 2617 s / 2171 s (5 LPs, slowest 1454 s) | 5/5, duals 2690 s |
| #219−59 | error: the simplex fallback reached the 3600 s LP limit | 7549 s | – | – |

- **H1 was confirmed** (2/3).
- **H2 was confirmed:** there were no differing counts.
- **Board #219−59:** 64 anchors were fractional within 4 s. At the next size IPM failed and the simplex fallback broke off at the 3600 s limit. This is the same place where step 39 stopped.
- **Duplicate vertices** did not occur.
- **Distribution of time:**
  - 64–128 anchors took under 6 min in total;
  - at 192 anchors the time split roughly equally between the sample LPs, the check LPs and the strict-slack duals;
  - for #339−62 the certificates (6255 s) were the largest part.

### Interpretation

- **The counts of two boards left unfinished in step 39 are now exactly proved.** The limit of step 39 was the time limit, not the method.
- **The bottleneck at 192 anchors** is in two places: the slowest single check LPs (up to 24 min) and the strict-slack duals (9–10 min on average). The answer to the open question of the step 39 addendum: neither dominates on its own.
- **The numerical problem of #219−59 is reproducible.** A larger budget alone does not solve it.

### Decisions

- Exporting the COUNT certificates of the multi-solution boards and extending the checker becomes more urgent: there are now 2 more boards to export.
- For board #219−59, try the `lowvar_mid` ranking (pre-registered separately) or LP pre-scaling. Do not run the same thing with a longer limit.

### Open questions

- Why does IPM fail on board #219−59 already at 96 anchors?
- Would a "shrink first, then certify" variant shorten the 192-anchor check LPs?

### Reproducibility

- **Commits:** `43e131cb1f775f1d10591fd267e73d3d565ceb2e`, `e68228ec6e6c1362047ca30e42cadc514c50505f`.
- **Seeds:** sample seeds 0–15 as in step 39.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_multi_solution_timed.py
```

## 2026-12-01 · 41b · #284−45: the missing certificate is a problem of the lifted support

**Hypothesis.** In step 39 board #284−45 (8 solutions) reached the numerical form P = conv(S) with 128 anchors, but 11 checks of 15 got no strict-slack dual. My guess was that in the lifted space the variables of mixed pairs, i.e. pairs whose candidates come from different solutions, are also positive on the optimal face. In that case the real support is larger than T. The user's five-step plan: an interior point, the extra support, exact witnesses and a dual with extended support. Code: [lp_lifted_support.py](experiments/lp_lifted_support.py).

- **H1:** the interior-point support of every failing check is larger than T, and every exact witness tried passes the check.
- **H2:** with the extended support every check gets an exact certificate, so COUNT(8) is proved.

**Method.**

- The model of step 39, 128 anchors.
- HiGHS IPM without crossover.
- Up to 10 exact witnesses per check (a vertex that maximises z_j on the face, checked with rational numbers).
- A strict-slack dual with extended support and the `face_certificate` of step 39.
- Time limit 4 h; run 02:39–05:39.

### Results

[Results](results/step41/lp_lifted_support.json)

- **The form was reached again:** 897 s; 8 solutions, dim 7, 3 residual equations, 8 facets. There were 15 checks: support, 6 affine, 8 facets.
- **The certificate of step 39 held on 4 facets.** The other 11 checks had delta 0 as in step 39.
- **On all 11 failed checks:**
  - the interior-point support was larger than T, 4 extra columns (6 on one facet), all mixed pairs;
  - there were no extra candidates;
  - no column of T was zero at the interior point.
- **Witnesses:** 45 of 46 passed. The value was 1/4 in every case. One (facet 13, column 20414) remained unchecked, because the LP stopped at the iteration limit (status 1). Because of this H1 is formally rejected.
- **Dual with extended support:** the delta of every one of the 11 checks was ≈ 1, and every exact certificate held. In three cases the status of the interior point was `Unknown`. The validity of the certificate does not depend on whether the extended support is exactly right.
- **H2 was confirmed:** COUNT(8) is now exactly proved on board #284−45.
- **Time:** 100–650 s per check, facet 13 4045 s, 10768 s in total.

### Interpretation

- **The open question of step 39 is resolved.** The projection was exact. The lack of a strict dual was caused by the variables of mixed pairs, which are positive on the optimal face with the value 1/4. The rank-one lifted support underestimates the real support.
- **When certifying multi-solution boards, the support must be taken from an interior point,** not from the rank-one lifts of the solutions. Since the certificate is checked exactly, a support that is too large does not make the certificate wrong.
- **The formal rejection of H1 is technical** (one LP iteration limit). In substance 45 witnesses of 45 support it.

### Decisions

- The certification of step 39 is extended: if no dual is found on T, the interior-point support is tried. This change is pre-registered and checked on all boards of steps 39 and 41a before it is extended.
- The export of the COUNT certificates must include the extended support too.

### Open questions

- Is the value 1/4 structural (for example the mean of two pairs of solutions)?
- Does the interior-point support find faster the checks that step 39 did not prove?

### Reproducibility

- **Commits:** `43e131cb1f775f1d10591fd267e73d3d565ceb2e`, `e68228ec6e6c1362047ca30e42cadc514c50505f`.
- **Randomness:** none (sample seeds 0–15 as in step 39).

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_lifted_support.py
```

## 2026-12-01 · Demo · Checking the Sudoku lab on three archived boards

### Hypothesis

Switching between stages on the same board makes visible when the Sudoku rules suffice, when the base LP helps and when we need pair relations. The anchor rounds and the model sizes should be traceable even without running a solver.

### Method

In the [Sudoku lab](demo/index.html) the single candidates, locked candidates and complete matchings within units are computed in the browser. The candidate mask of the strong rules of an archived board is checked cell by cell against step 4 or the certificate. The LP and SA-2 results come from the experiment files. The data export runs the [independent exact checker](verifier/verify_adaptive_certificate.py) and recounts from the matrix the pair columns supported by the dual. The MRV backtracking search applies single candidates at every node, stops at the second solution and takes up to 5000 nodes.

### Results

- Board 12 of step 4 leaves 49 cells and 175 candidates after the strong rules. The archived base LP removes 94 candidates and fixes every cell.
- Board 1 of step 4 already reaches 81 candidates with the strong rules, i.e. one candidate in every cell.
- On Tdoku 1106 board 1, 58 cells remain open after the strong rules. The certificate of the conditional LP removes 28 candidates. The adaptive SA-2 fixes the rest of the board with an exact dual certificate. The full model has 21,318 pair variables, the adaptive model 4583 and the dual support 1742. The certificate has 1326 equations with a non-zero multiplier.
- The browser check covered switching stages, choosing anchor rounds and model measures, choosing a cell with the keyboard, and the behaviour with an invalid and an empty input board. Views 1440 and 390 pixels wide were checked.

### Interpretation

The demo shows the deductions of concrete experiments. The numerical origin of the base-LP results and the exact Tdoku certificate are marked in the user interface. On the user's own board the rules and MRV run immediately in the browser. The number of nodes measures the work of a particular search. For the LP stages we use the archived results.

### Decisions

We chose a local static page and three archived examples that give visibly different roles to the different methods. After every stage the demo shows the number of cells and candidates, the model size and the positions of the anchors.

### Open questions

If the user wants to see LP and SA-2 on their own board too, we need to choose how to run the existing solvers and pass their intermediate results and certificates to the browser.

### Reproducibility

Demo commit 29c7a32d83aaa64311584e82635213f6bd70c89e. To rebuild the data, run python -B demo/build_data.py at the repository root (Python 3.12.10, standard library). Then open demo/index.html in Chrome. The user interface was checked with Node 20.13.1 and Playwright. The demo computations use no random numbers. The seed of the archived adaptive run is 0.

## 2026-12-01 · Demo · Relation graph of an SA-2 product equation

### Hypothesis

Looking at one anchor and one Sudoku group together helps to see which relation SA-2 adds to the base LP.

### Method

The data export runs the exact checker just as in the first demo. The export reads from the checked matrix the pair columns of the equation of every anchor and adds the rational dual multiplier of the certificate. Every branch visible in the graph corresponds to one pair variable of that equation. The choice of equations is limited by the selected anchor round. The filter for the dual support can be switched on and off.

### Results

The graph shows 5472 product equations of 24 anchors. 1180 of them have a non-zero multiplier in the final dual certificate. The default view of the example is matrix row 2514. The anchor is candidate 3 of row 1, column 5. The four compatible candidates of row 1, column 2 are 2, 4, 5 and 7. The dual multiplier of the equation is −535994/3. In Chrome we checked the choice of anchor and group, the display of an equation with zero multiplier, switching anchor rounds, finding a candidate on the board, and the layout at widths of 1440 and 390 pixels.

### Interpretation

The branches show the conditional relation of a local equation. The sum of the pair variables equals the weight of the anchor. Deciding the value of each single branch needs the rest of the system. The multiplier shown comes from the final certificate even when an earlier anchor round is selected.

### Decisions

A view with one chosen equation keeps the relations readable. From the same page one can move to the candidate on the board after the conditional LP.

### Open questions

The relations of pair variables shared between several anchors are the topic of a possible next graph view.

### Reproducibility

Demo commit 09068eeb576ef3ba82505463c99354f4cbb251c0. Command python -B demo/build_data.py (Python 3.12.10, standard library). A rerun gave a byte-identical demo/data.js. Open demo/index.html and choose "Raske laud · SA-2 tõend" (the hard board with its certificate). Browser check with Chrome and Playwright (Node 20.13.1). No new random numbers were used.

## 2026-12-01 · Demo · Measured geometry of the LP relaxation

### Hypothesis

A candidate space projected onto the same axes shows the effect of the constraints even when the number of open cells does not change. The proved final shape is a point on one board and the convex hull of the solutions on the other.

### Method

We used the certificate of Tdoku board 1 from step 10 and the package of the COUNT(3) board forum1106_187_minus_64 from step 42. For both we started from the LP stage kept in the certificate. We kept the projection variables fixed and added prefixes of the anchors of the final certificate. At six intermediate stages we maximised 32 Gaussian objectives with fixed seeds and 64 evenly spaced directions. We repeated the objectives at every intermediate stage of the same board. The PCA of the board with one solution was fitted to the common set of LP points. The axes of the board with three solutions form an orthonormal basis in the affine plane of the solutions. In both cases we used the same axes, origin and screen scale in every round of the same board.

The inner polygon is the convex hull of the feasible points found. The outer boundary is obtained by cutting with the 64 optimised half-planes, adding a numerical margin of 10⁻⁷ to the direction supports. The equality residual, non-negativity and the shrinking of the projection directions of the LP points of the intermediate stages were checked with a tolerance of 10⁻⁷. Both exact final shapes came from separately checked certificates.

### Results

- On Tdoku board 1 the area ranges with 0, 8 and 16 anchors were 32.41–32.71, 32.11–32.45 and 30.30–30.56. With 24 anchors the projection of the candidate space is exactly one point.
- On the board with three solutions the measured projections with 0, 8 and 24 anchors coincided within numerical precision. The area range was 30.01–30.47 for all of them. With 96 anchors the certificate proves exactly the convex hull of the three solutions. In the projection it is a triangle with an area of about 25.41. The full direction scan with 64 anchors was left unfinished, and this stage was not added to the figure.
- An independent data check recomputed the projections from the candidate vectors, compared the polygon areas, looked at the nesting of the direction supports and checked the SHA-256 hashes of both source packages. In Chrome we checked the slider, the board choice and the redrawing of the figure at desktop and mobile widths.

### Interpretation

Early lifts can look almost the same in the chosen plane. Especially on the board with three solutions the axes are chosen in the plane of the exact solutions, so changes in other directions can be invisible. The numerical inner and outer boundaries describe this projection. The exact certificates hold for the whole projection onto the candidate variables.

### Decisions

The [geometry view](demo/index.html#geometry) shows the shapes computed from the data at four anchor levels on each board. The outlines of single levels can be switched on together. The [candidate vectors and axes](demo/geometry-points.npz) are in a separate file. The [checked certificate](demo/triangle-proof.zip) of the board with three solutions is archived together with the matrices, so that the demo can be rebuilt from a clean repository too.

### Open questions

Does an extra projection direction outside the affine plane of the solutions distinguish the intermediate stages of the board with three solutions?

### Reproducibility

Experiment commit db3c336a16101c2b2ded5affa934eecf7b9126b5. Install requirements-incremental.txt and run python -B demo/build_geometry.py. When using the local .deps, add it to PYTHONPATH. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seed 26012026. 576 objective optimisations at the intermediate stages. Open demo/index.html and choose a board in the geometry view.

## 2026-12-01 · Demo · One-anchor steps and the exact transition from 19 to 20

### Hypothesis

Measuring with four anchor rounds can hide sharp changes. We look at the projection after every anchor added on both demonstration boards, and check the collapse to a point of the board with one solution in the whole candidate space.

### Method

We kept the axis definition of the previous geometry view, the 64 angles and the anchor orders of the final certificates. On the board with one solution we optimised 64 projection directions at all 24 non-terminal levels. For the PCA basis we used 32 random objectives in the rounds with 0, 8 and 16 anchors, and the same eight objectives in the new rounds. On the board with three solutions we kept the base measurements with 0, 8, 24 and 96 anchors. In a range with equal direction bounds we carried over the feasible point of the tighter round and the direction bound of the looser round. For changing bounds we optimised the direction in the middle round and repeated the count in both halves. The visible inner convex hull also contains the points of tighter rounds, because they stay feasible with fewer anchors. The play button switches between finished measurement frames; the shapes are not interpolated.

At 19 and 20 anchors we separately maximised the total weight of the candidates that differ from the known solution. The 19-anchor point was rationalised and checked exactly against every LP equation. For the zero bound at 20 anchors a rational dual certificate was recovered and checked with the standard-library verifier.

### Results

- The [geometry view](demo/index.html#geometry) now has 25 frames for the board with one solution and 97 for the board with three solutions. Every move adds one anchor.
- On the first board the area of the inner hull fell at the 17th anchor from about 30.30 to 17.69. With 19 anchors there was an exactly feasible fractional point with a wrong-candidate mass of 1636/35. The [20-anchor certificate](certificates/geometry_20_certificate.json) proves zero mass in the whole candidate space. The nesting of the anchors rules out an earlier collapse with the same order.
- On the board with three solutions, 193 more direction optimisations were made. In the end every direction needed was either measured or came from a range with equal bounds. The largest change of the area of the displayed inner hull was about 0.71 square units, at the 78th anchor. The 96-anchor triangle is still exactly proved.
- An independent data check compared every frame with the [candidate vectors](demo/geometry-points.npz), and checked the residuals of the base equations and the inner and outer boundaries. In Chrome the slider, keyboard, playback and mobile layout were checked on both boards.

### Interpretation

20 anchors is the first sufficient prefix of this particular ranking. The smallest possible size of a different anchor set remains open. The coincidence of the measured bounds over some ranges on the board with three solutions concerns 64 directions and the chosen plane.

### Decisions

The same one-anchor-step control is used on both boards. At an intermediate stage the original, the previous and the active shape can be seen at once. The exact 20-anchor certificate can be opened through the demo.

### Open questions

How often does the last narrowing of uniquely solvable boards happen with the addition of one anchor, and how much does the threshold depend on the anchor order?

### Reproducibility

Experiment commit b4210ab85f2f45ec91e33efc56063be3c2f4b99f. Commands python -B demo/build_geometry.py and python -B demo/certify_geometry_jump.py --verify-only. The measurements of the board with three solutions can be repeated from the existing base data with the flag --densify-triangle. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1 and HiGHS 1.16.0. Random seed 26012026.

## 2026-12-01 · 42a · Solution-count certificates for the standard-library checker (format 2)

### Hypothesis

The pre-registration is in commit `ba0d726`. The certificate \(P=\mathrm{conv}(S)\) of the 16 multi-solution boards proved in steps 39 and 41 is exported as a standalone package. The extended standard-library checker concludes from the package itself that there are exactly \(k\) solutions.

- **H1.** All 16 boards get a package, and the checker confirms the reference count for each.
- **H2.** The tamper controls reject every changed copy, and the format 1 packages still pass the check.
- Scope limit of the pre-registration: the checker supports only simplex hulls, i.e. affinely independent solutions.

### Method

- **Export.** [`export_count_certificates.py`](experiments/export_count_certificates.py) rebuilds the model of every board: preprocessing, the `var_low` ranking and the same number of anchors as in the proof. Then it computes the checks `hull_checks` of step 39: the support, the min and max of the affine residual equations, and the facets. The dual of every check is recovered exactly, first on the lifted support and, if needed, on the interior-point support (step 41b). Five workers, harder boards first, no board time limit.
- **Check.** `python -I -S verifier/verify_adaptive_certificate.py <package>` on every package. The argument of the checker is described in the file [ADAPTIVE_CERTIFICATE.md](docs/ADAPTIVE_CERTIFICATE.md):
  - (a) support;
  - (b) the rank \(|U|-(k-1)\) of the group rows and the two-sided equalities;
  - (c) a separating facet for every solution.
- **Tampers.** `check_verifier_tamper.py` on every format 2 package and, without an argument, on all format 1 packages.
- During the export a Codex demo measurement (`b4210ab`) ran briefly in parallel. It may have lengthened the wall-clock times slightly, not the results.

### Results

**Export: 16/16 packages, the number of solutions equals the reference count on every board** ([summary](results/step42/count_certificates.json), [progress log](results/step42/count_certificates_progress.log)). The total size of the packages is about 162 MB, and they are outside Git in the folder `certificates/forum_sample/count/`.

| Board | Anchors | \(k\) | \(\lvert U\rvert\) | Residual equations | Checks | Interior-point support | Export | Check |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 343−42 | 192 | 3 | 87 | 0 | 4 | 0 | 4,927 s | confirmed, 2.9 s |
| 257−68 | 192 | 4 | 112 | 0 | 5 | 0 | 5,497 s | confirmed, 3.6 s |
| 101−20 | 128 | 2 | 95 | 0 | 3 | 0 | 491 s | confirmed, 1.7 s |
| 371−28 | 192 | 5 | 88 | 0 | 6 | 0 | 6,971 s | confirmed, 4.1 s |
| 343−68 | 192 | 5 | 115 | 0 | 6 | 0 | 7,000 s | confirmed, 4.0 s |
| 97−37 | 128 | 4 | 91 | 0 | 5 | 0 | 1,017 s | confirmed, 2.2 s |
| 318−34 | 128 | 3 | 99 | 0 | 4 | 0 | 461 s | confirmed, 2.0 s |
| 187−64 | 96 | 3 | 111 | 0 | 4 | 0 | 151 s | confirmed, 1.6 s |
| Nasty − 7 | 96 | 5 | 98 | 0 | 6 | 0 | 249 s | confirmed, 2.0 s |
| 218−41 | 96 | 4 | 123 | 0 | 5 | 0 | 284 s | confirmed, 1.9 s |
| 318−54 | 128 | 5 | 133 | 1 | 8 | 0 | 1,236 s | confirmed, 3.4 s |
| 284−4 | 96 | 4 | 94 | 0 | 5 | 0 | 196 s | confirmed, 1.7 s |
| 311−56 | 96 | 2 | 63 | 0 | 3 | 0 | 90 s | confirmed, 1.2 s |
| **197−0** | 192 | 8 | 128 | 0 | 9 | 0 | 12,606 s | **rejected** |
| 284−45 | 128 | 8 | 135 | 3 | 15 | 11 | 5,855 s | confirmed, 5.4 s |
| 339−62 | 192 | 6 | 95 | 2 | 11 | 0 | 9,738 s | confirmed, 6.5 s |

- **Check** ([output](results/step42/verify_count.txt)): 15/16 packages were confirmed with the reference count. On three boards (318−54, 339−62, 284−45) branch (b) with residual equations was used for the first time. The package of #284−45, where the dual of 11 checks is on the interior-point support, was confirmed too.
- **#197−0 was rejected** with the error "Solutions are not affinely independent (only simplex hulls are supported)". The affine hull of the 8 solutions of this board is 6-dimensional, not 7-dimensional. \(\mathrm{conv}(S)\) is a 6-dimensional polytope with 8 vertices and 8 facets, not a simplex. The table of step 39 showed the same: dimension 6, 8 facets.
- **Tampers** ([format 2](results/step42/tamper_count.txt), [format 1](results/step42/tamper_format1.txt)): on the 15 confirmed packages every one of the 142 applicable changed copies was rejected. Removing one side of an inequality (`drop_affine_side`) was applicable only on the three boards with residual equations and was rejected on each of them. The format 1 packages (including the demo `geometry_20`) passed the check, and all 35 of their tampers were rejected.

**H1 was formally rejected (15/16). H2 was confirmed.**

**Correction to the log of step 39.** In the results of step 39 I claimed that every proved board had \(\dim\mathrm{aff}(S)=|S|-1\) and that \(\mathrm{conv}(S)\) was a simplex. That was wrong: in the table of the same step #197−0 has dimension 6 and \(|S|=8\). The later summaries saying "all are simplices" are also wrong for this board. The COUNT(8) proof of step 39 itself stays valid, because it used the list of facets, not a simplex assumption. The completeness of that list came from floating-point computation, however, and has not been checked independently.

### Interpretation

The number of solutions of multi-solution boards is now checkable with only the Python standard library on 15 boards. The checker trusts no label and no LP solver. The exact duals are checked with fractions, and the hull argument is derived from the solutions themselves. The check takes 1–7 seconds, the export up to 3.5 hours.

The rejection of #197−0 is a correct application of the pre-registered scope limit, not a wrong certificate. The package contains all 8 facets. What is missing is a checker argument proving that these facets, together with the affine hull, determine exactly \(\mathrm{conv}(S)\) when it is not a simplex.

### Decisions

- The results were committed; the packages are not added to Git.
- The simplex scope limit is not changed after the fact within this experiment. The non-simplex case is a separate step.
- The claim "all proved boards are simplices" is no longer used.

### Open questions

- **Planned step 42b (not started).** The checker finds all facets of \(\mathrm{conv}(S)\) exactly itself: the hyperplane in the affine hull of every affinely independent subset of \(\dim\) solutions is a facet if all solutions lie on one side of it. For every such facet the checker requires an inequality that is an equality on the solutions of the facet and strict on the others. The simplex case is a special case of this. For #197−0 there are \(\binom{8}{6}=28\) subsets.
- #219−59 is still unproved.

### Reproducibility

- Results commit `0249e7723d4d4e500bf88110e54c4389d9fe4d92`, pre-registration and code `ba0d726`.
- Export from the folder `experiments` (`PYTHONPATH="../.deps;.."`): `python export_count_certificates.py`.
- Check and tampers from the repository root: `sh results/step42/run_verify_tamper.sh`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. No random seeds were used.

## 2026-12-01 · Demo · A reading guide for beginners

### Hypothesis

A simple example of a candidate helps to understand what the base LP allows, what SA-2 restricts and what the dual certificate confirms.

### Method

We described weight split between 2 and 7, the product equation of an anchor and the upper bound of the total weight of wrong candidates. The guide refers to the previously checked transition from 19 to 20 anchors and explains the dots of the chart, the inner hull and the numerical outer boundary.

### Results

The [new reading guide](demo/guide.html) is reachable from the header of the lab, next to the chart and from the certificate panel. The Chrome check covered direct links, going back and a 390-pixel-wide view. No new solving experiment was made.

### Interpretation

The guide puts side by side the projection visible in a view and the certificate valid in the whole candidate space. Understandability was not tested with readers separately.

### Decisions

The longer explanation is on its own page. From the experiment one can go straight to the corresponding concept.

### Open questions

Which concept still needs an example, based on the feedback of beginning readers?

### Reproducibility

Guide commit 4d27b03ce3c78eaf45b97060332fcfeafbf0d950. Open demo/guide.html in a browser. The links were checked in Chrome with Playwright and Node 20.13.1. No random numbers were used.

## 2026-12-01 · 42b · The checker finds the facets of a non-simplex itself

Continues step 42a, where the checker rejected #197−0 because the convex hull of its solutions is not a simplex.

### Hypothesis

The pre-registration is in commit `37d9226` (hashes in the file `docs/preregistration_hashes.txt`).

- **H1.** If the checker finds the facets of \(\mathrm{conv}(S)\) exactly itself, it confirms exactly 8 solutions and 8 facets for #197−0. The package and the export are not changed.
- **H2.** The other 15 packages and all format 1 packages still pass the check. Every applicable tamper is rejected on all 16 packages, including the removal of a facet for #197−0.

### Method

- **Change of the checker** ([code](verifier/verify_adaptive_certificate.py), description in the file [ADAPTIVE_CERTIFICATE.md](docs/ADAPTIVE_CERTIFICATE.md)). The simplex condition was replaced by a general step:
  - \(\mathrm{aff}(S)\) is mapped affinely onto \(\mathbb R^d\) using the pivot columns of the direction vectors;
  - every affinely independent subset of \(d\) solutions is examined;
  - the hyperplane of a subset is a facet if all solutions lie on one side of it.
  
  For every facet a checked inequality is required that is an equality on the solutions of the facet and strict on the others. The affine-hull condition became the rank \(|U|-d\), previously \(|U|-(k-1)\). For a simplex this is the same condition as in step 42a.
- **Smoke test before the pre-registration.**
  - The facet enumeration was given test shapes embedded in a higher-dimensional space: a point, a segment, a triangle, a square, a square with its centre, a cube, an octahedron, three collinear points and a 4-simplex. All gave the right dimension and number of facets (for example the cube 6 facets with 4 vertices each, and the octahedron 8 facets).
  - Four packages outside the sample from the smoke test of step 42a were confirmed again.
  - The tampers of one of them were rejected.
  - #197−0 and the other experiment packages were not run before the pre-registration.
- **Run.** The same script as in step 42a, with output files carrying the suffix `_42b`.

### Results

- **H1 was confirmed.** #197−0: "exactly 8 solutions (6-dimensional polytope with 8 facets)", the check took 5.7 s ([output](results/step42/verify_count_42b.txt)). The facets found by the checker:
  - 4 facets with 6 vertices: solutions {1–6}, {1,3,4,5,6,8}, {2–7} and {3–8};
  - 4 facets with 7 vertices: solutions {1,2,3,4,5,7,8}, {1,2,3,4,6,7,8}, {1,2,3,5,6,7,8} and {1,2,4,5,6,7,8}.
  
  For each of them the package contained an exported facet inequality.
- **H2 was confirmed.**
  - The other 15 packages were confirmed as simplices with the same count, 1.2–7.9 s.
  - The format 1 packages passed the check, and all 35 of their tampers were rejected ([output](results/step42/tamper_format1_42b.txt)).
  - On the COUNT packages all 151 applicable tampers were rejected ([output](results/step42/tamper_count_42b.txt)).
  - #197−0 had 9 applicable tampers. After removing a facet the checker reported "No inequality certifies the facet through solutions [1, 2, 3, 4, 5, 6]". After removing a solution a new facet appeared that no inequality confirmed.
- **All 16 solution-count proofs of the multi-solution boards are now checkable with only the Python standard library.**

### Interpretation

#197−0 shows that the partial SA-2 projection can be exactly \(\mathrm{conv}(S)\) even when the hull is not a simplex. On this board 4 facets are not even simplicial (7 vertices in 6-dimensional space). The completeness of the facet list of the COUNT(8) proof of step 39 came from floating-point computation. Now it is checked exactly and independently.

Limit of the method: the number of subsets \(\binom{k}{d}\) grows quickly. Currently it is at most 28, but on boards with many solutions it may limit the checker's suitability. In addition the LP projection must be exactly \(\mathrm{conv}(S)\).

### Decisions

- The general facet step of the checker stays part of format 2.
- Board #219−59 and the unproved multi-solution boards remain the subject of further steps.
- The work on the export of solution-count certificates and on the checker is considered finished.

### Open questions

- How often are the solutions affinely independent in a larger sample of multi-solution boards? So far this holds for 15 boards of 16.
- The interior-point support fallback of the certifier by default, and the diagnosis of #219−59, are still planned, not started.

### Reproducibility

- Results commit `d6331bc58a296e3047fc12333d92efe7ade16bf2`, pre-registration and checker code `37d9226`. The packages are the same as in step 42a (`ba0d726` exporter, in the folder `certificates/forum_sample/count/`, outside Git).
- From the repository root: `sh results/step42/run_verify_tamper_42b.sh`.
- Python 3.12.10, standard library only (`python -I -S`). No random seeds were used.

## 2026-12-01 · Repo · Rewriting the commit e-mail before publication

This is an infrastructure step, not an experiment. Before publishing the repository on GitHub the user asked to replace the personal e-mail of the author and committer of every commit with the GitHub `noreply` address.

- **Done.** `git filter-branch --env-filter` changed only the e-mail of the author and committer in all 174 commits. File contents, dates and messages stayed the same. The tree hash of every old and new commit was checked, and they are all equal. No files were changed, so all pre-registration SHA-256 hashes in the file `docs/preregistration_hashes.txt` remain valid.
- **Effect on references.** The commit hashes changed. The commits referred to in this log, in script docstrings and in documents before this entry are old hashes. They were not changed afterwards. The old → new mapping is in the file [docs/commit_hash_map.tsv](docs/commit_hash_map.tsv).
- **Backup.** Before the rewrite a bundle of the whole repository was made outside the repository. In addition the references `refs/original/` remained in the local repository.
- **From now on.** The `user.email` of this repository is now the `noreply` address. From this entry on the log refers to the new hashes.

## 2026-12-01 · 41d · #219−59: the failure did not repeat, `lowvar_mid` proves COUNT(7)

### Hypothesis

The pre-registration is in commit `c4adbc6`, `cde9279` before the e-mail rewrite. Board #219−59 (7 solutions) was the only one of the 17 multi-solution boards whose number of solutions was not proved. In steps 39 and 41a (`var_low`) the 64-anchor model was fractional. At 96 anchors one LP ended with a HiGHS IPM error, and the dual simplex fallback reached the 3600 s limit. Which LP it was had not been stored.

- **H1.** The failure is reproducible: some 96-anchor sample LP ends again with a solver error or a time limit.
- **H2.** At least one solver setting solves this LP within 1800 s.
- **H3.** With the `lowvar_mid` ranking the pipeline reaches the hull \(|S|=7\) within 5 h, and the standard-library checker confirms the package.

### Method

[`lp_219_diagnosis.py`](experiments/lp_219_diagnosis.py), step 41d.

- **A.** `var_low`, 96 anchors. The sample LPs of step 39 with seeds 0–15 (scipy `highs-ipm` with crossover, limit 3600 s). Stop at the first failure. If there is no failure, part B uses the slowest LP.
- **B.** Six HiGHS settings on this LP, limit 1800 s:
  - IPM with and without crossover;
  - IPM without presolve;
  - dual and primal simplex;
  - PDLP.
- **C.** The full counting pipeline with the `lowvar_mid` ranking:
  - sizes 64, 96, 128, 192 and all anchors;
  - 16 sample LPs;
  - hull checks with the duplicate rule of step 41a;
  - export with the exporter of step 42a (with the interior-point support if needed);
  - check with the standard-library checker of step 42b.
- A and C ran in parallel, B after A. The smoke test was made on board #284−4 (recorded in the docstring).

### Results

- **H1 was rejected.** All 16 sample LPs were solved optimally and integrally in 17–22 seconds. The failure of steps 39 and 41a in the 96-anchor sample LPs did not repeat.
- **H2 was not applicable,** because no failing LP was found. The slowest LP (seed 1) was solved by five settings of six:

  | Setting | Time |
  | --- | ---: |
  | IPM without crossover | 15 s |
  | PDLP | 16 s |
  | IPM with crossover | 28 s |
  | IPM without presolve | 39 s |
  | dual simplex | 132 s |
  | primal simplex | time limit 1800 s |

- **H3 was confirmed.** `lowvar_mid` reached the convex hull already with **64 anchors**:
  - 29 LPs in total: 16 sample and 13 check LPs;
  - time 233 s;
  - the sample gave 6 solutions, the checks added the seventh.
  
  The export took 108 s, and the duals of all 7 checks came from the lifted support. The checker confirmed: "exactly 7 solutions (4-dimensional polytope with 6 facets)" in 1.7 seconds. The total time of the board was **343 s**. Earlier the same board failed twice, and once took 2.1 h.
- **A second non-simplex.** The 7 solutions lie in a 4-dimensional affine space and the hull has 6 facets. The checker extension of step 42b was needed here at once.
- **All 17 multi-solution boards are now proved.** All 17 packages are confirmed with the standard-library checker; the #219−59 package is in the folder `certificates/forum_sample/count/` (outside Git).

### Interpretation

With the `var_low` ranking it remains unclear where and why the failure of step 41a happened. The 96-anchor sample LPs are fine, so the failure was either in the hull checks at 96 anchors or in a larger model. The record of 41a was lost because of the failure.

The `lowvar_mid` ranking makes this question practically irrelevant, because the board was solved with 64 anchors in under 6 minutes. In the smoke test #284−4 also needed 64 anchors instead of the 96 of `var_low`. But two boards are too few to claim that `lowvar_mid` is generally better on multi-solution boards.

### Decisions

- The default ranking on multi-solution boards could be `lowvar_mid`. This must first be checked with a pre-registered comparison on all 17 boards.
- The interior-point support fallback of the certification is already in use by default through the exporter: the pipeline tries it when the lifted support is not enough. It was not needed here.
- The same `var_low` run is not repeated with a longer limit.

### Open questions

- **Planned (not done): `lowvar_mid` vs `var_low` on all 17 multi-solution boards.** The measures would be the certificate size, the time and the dimension. The `var_low` results already exist from steps 39 and 41.
- Where exactly did the `var_low` run of step 41a fail? That would need storing every LP before solving it. No rerun is planned just for this.

### Reproducibility

- Results commit `a8fcab012b2d68d6b57c619903f194044962fb59`, pre-registration and code `c4adbc6`.
- From the folder `experiments` (`PYTHONPATH="../.deps;.."`): `python lp_219_diagnosis.py`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0 (highspy). Seeds 0–15 for the sample objectives and 0–127 for the base points.

## 2026-12-01 · 41e · `lowvar_mid` vs `var_low` on the 17 multi-solution boards: H1 confirmed, H2 rejected

### Hypothesis

The pre-registration is in commit `559cdee`. The hypotheses and the baseline are in the docstring of the script [`lp_multi_solution_lowvar_mid.py`](experiments/lp_multi_solution_lowvar_mid.py) and in the file `docs/preregistration_hashes.txt`. In step 41d `lowvar_mid` proved board #219−59 with 64 anchors, and in the smoke test board #284−4 with 64 anchors (`var_low` needed 96). We check whether this advantage holds on all 17 boards.

- **H1 (primary).** `lowvar_mid` reaches the hull with a smaller number of anchors more often than the reverse. We use a one-sided sign test on the 17 boards, ties excluded, requirement \(p<0.05\). In addition we report the result on the 15 boards not seen before.
- **H2.** Every board gets, within the budget, a count equal to the reference count, confirmed by the standard-library checker.
- **H3.** No checked count differs from the reference count. No difference was expected, but it was checked.
- By the pre-registration, the number of anchors counts only for a **checked** result. Otherwise the result of the board is \(\infty\) and goes in favour of `var_low`.

### Method

- The pipeline of step 41d (`lp_219_diagnosis.part_c`) on every board:
  - preprocessing, `lowvar_mid` ranking from 128 base points;
  - sizes 64, 96, 128, 192 and all anchors;
  - 16 integer Gaussian sample LPs per size;
  - hull checks;
  - export (exporter of 42a, lifted support and interior-point fallback);
  - the checker of 42b.
- Board budget 5 h, 5 workers, the boards with the largest `var_low` size first.
- The baseline (`var_low`, steps 39 and 41a) is fixed in the script: five boards at 96, five at 128 and six at 192 anchors. #219−59 never reached the hull.
- Times are only indicative. The last about 30 minutes of the last board (#197−0) ran at the same time as other load from the user.

### Results

**Analysis bug and fix.** The original report counted as checked every result whose `outcome` ended with the word "verified". That included "hull reached, **not** verified", so the original report showed 17/17 and \(p=0.00049\). That report is kept in the file `results/step41/lp_multi_solution_lowvar_mid_as_run.json`. The fixed predicate is `outcome.startswith("COUNT(")`. The report was recomputed from the unchanged JSONL (`6e093b9`). The fixed numbers are below.

| Board | `var_low` | `lowvar_mid` | Result | Dim / facets | Time |
| --- | ---: | ---: | --- | --- | ---: |
| #219−59 | — | **64** | COUNT(7) ✔ | 4 / 6 | 392 s |
| #197−0 | 192 | 192 | COUNT(8) ✔ | 6 / 8 | 14,669 s |
| #257−68 | 192 | **96** | COUNT(4) ✔ | 3 / 4 | 878 s |
| #339−62 | 192 | **128** | COUNT(6) ✔ | 5 / 6 | 3,276 s |
| #343−42 | 192 | **96** | COUNT(3) ✔ | 2 / 3 | 683 s |
| #343−68 | 192 | **96** | COUNT(5) ✔ | 4 / 5 | 789 s |
| #371−28 | 192 | **96** | COUNT(5) ✔ | 4 / 5 | 748 s |
| #101−20 | 128 | 128 | COUNT(2) ✔ | 1 / 2 | 918 s |
| #284−45 | 128 | (96) | hull, **not checked** | 7 / 8 | 1,583 s |
| #318−34 | 128 | **64** | COUNT(3) ✔ | 2 / 3 | 222 s |
| #318−54 | 128 | 128 | COUNT(5) ✔ | 4 / 5 | 2,985 s |
| #97−37 | 128 | 128 | COUNT(4) ✔ | 3 / 4 | 2,189 s |
| #187−64 | 96 | **64** | COUNT(3) ✔ | 2 / 3 | 229 s |
| #218−41 | 96 | 96 | COUNT(4) ✔ | 3 / 4 | 704 s |
| #284−4 | 96 | **64** | COUNT(4) ✔ | 3 / 4 | 199 s |
| #311−56 | 96 | **64** | COUNT(2) ✔ | 1 / 2 | 173 s |
| nasty−7 | 96 | (96) | hull, **not checked** | 4 / 5 | 943 s |

- **H1 was confirmed.** On all 17 boards, 10 went in favour of `lowvar_mid`, 2 in favour of `var_low`, and there were 5 ties, one-sided \(p=0.0193\). On the 15 boards not seen before the score was 8 : 2 with 5 ties, \(p=0.055\). This subset is not significant on its own, but it was reported only as an addition.
- **H2 was rejected.** A checked count came on 15 boards of 17. On boards #284−45 and nasty−7 `lowvar_mid` reached the hull numerically with 96 anchors, but the export broke off with the error `No exact dual for a facet check`. The pipeline stops when the hull is found and does not try a larger model, so these boards got no certificate. On both boards `var_low` proved the same count earlier (42a packages).
- **H3 holds.** All 15 checked counts equal the reference count, and there is no wrong count.
- Of the two "wins" of `var_low`, #284−45 is in fact numerically smaller (96 vs 128). By the pre-registered rule it still counts as a loss, because there is no certificate.
- The dimensions and facet counts of the hulls are the same as with `var_low`, as expected from the properties of S. No checked board needed the interior-point support.
- #197−0 stayed at 192 anchors. The board took 4.1 h, of which the export took 9,706 s. `var_low` needed 5.1 h for this board in step 39 (under other load).

### Interpretation

- `lowvar_mid` is clearly the better ranking by the number of anchors on multi-solution boards. On no board did it need more anchors numerically. A smaller model usually also means a several times shorter time (192 → 96: about 11–13 min vs hours).
- A new weak point is the exact dual. On two boards the numerical hull exists, but the strict-slack dual of one facet check could not be turned into exact rational numbers. This is a problem of the export and the dual, not of the count: the counts are right and the `var_low` packages prove them.
- The export did not store the check records on failure (`check_records` is written only after the loop). It is therefore unknown whether the lifted support, the interior-point support or both failed.

### Decisions

- The default ranking of multi-solution boards becomes `lowvar_mid`. If no exact dual is found, the pipeline moves on to the next size instead of stopping.
- The 42a/42b `var_low` packages remain the official certificates of boards #284−45 and nasty−7.
- The exporter must store the check records on failure too. This fix is made together with the audit fixes.

### Open questions

- **Planned (not done):** diagnosis of the exact dual of #284−45 and nasty−7 at 96 anchors. Is the failure in the lifted support, the interior-point support or the rational repair? Would 128 anchors help?
- Does the advantage of `lowvar_mid` also hold on larger samples (the other multi-solution boards of the data set)?

### Reproducibility

- Results commit `6e093b9`, pre-registration `559cdee`.
- The analysis fix is in the same commit: the predicate on lines 77 and 120 of `lp_multi_solution_lowvar_mid.py` was changed, and the original report is `_as_run.json`. The pre-registered hash refers to the unfixed version.
- From the folder `experiments` (`PYTHONPATH="../.deps;.."`): `python lp_multi_solution_lowvar_mid.py`. With a finished JSONL the same command only recomputes the report.
- The packages `certificates/forum_sample/count/<board>_lowvar_mid_count_*` are outside Git.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds 0–15 for the sample objectives and 0–127 for the base points.

## 2026-12-01 · 42c · Conditional eliminations inside the lifted LP: rounding is no longer needed

### Hypothesis

The pre-registration is in commit `f827656`. The hypotheses are in the docstring of the script [`lifted_conditioning.py`](experiments/lifted_conditioning.py) and the hashes in the file `docs/preregistration_hashes.txt`.

**Background: external audit (2026-12-01).** A conditional pass proves \(x_t\le u<1\) in the base LP and removes candidate \(t\), because \(x_t\in\{0,1\}\). This is an integer rounding (a Chvátal–Gomory step). The matrix \(M\) is then built on the reduced domains. So the checker checked the chain "base LP + rounding + lifted LP ⇒ count", not that the lifted LP decides on its own.

**Conditioning lemma (on paper).** Let \(z\) be a point of full SA-2 with \(x_t>0\).
- The vector \(w=y_{t,\cdot}/x_t\) satisfies every group equation, because the anchor row of \(t\) gives \(\sum_{i\in g}y_{t,i}=x_t\).
- \(w\ge 0\), \(w_t=1\), and \(w\) is zero on the candidates eliminated earlier.
- So \(w\) is a point of the base LP of the round whose coordinate \(t\) is 1. This contradicts the bound \(u<1\).
- Directly through the dual \(y\): \((1+\sum y)\,x_t\le 0\), i.e. \(x_t=0\).

The lemma holds in every lifted LP that contains the anchor rows of \(t\) over all groups.

- **H1 (primary).** All 9 boards with conditional eliminations get a lifted package that the checker accepts with the reference count. The lifted package has the strong domains, empty conditional passes, and extra anchors for every target.
- **H2.** Every applicable tamper on every lifted package is rejected.
- **Descriptive, no direction registered:** the control variant without the target rows. Were the target rows needed?

### Method

- **Boards.** All exported packages that contain conditional eliminations (measured from the packages before the pre-registration):
  - 5 format 1 packages: adaptive, geometry_20 and three lookahead packages;
  - 4 COUNT boards from the 41e `lowvar_mid` packages: #187−64, #218−41, #343−68, #97−37.
- The other 13 COUNT boards have **no** conditional eliminations. Their packages already certify without rounding.
- **Lifted model.**
  - Domains: those of strong propagation. The strong dual stays the same, because it is a pure LP argument.
  - Anchors: the anchors of the package plus every conditional target.
  - Checks: `hull_checks` (on unique boards COUNT(1), i.e. one support check).
  - Exact duals as in the 42a exporter.
  - Format 2, `"conditional_passes": []`.
- **The checker** is that of 42b, unchanged. With empty passes it builds \(M\) on the strong domains, so there is no rounding anywhere in the chain.
- **Control variant:** the same anchors without the targets. Tampers were made with `check_verifier_tamper.py`.
- 5 workers. Smoke test: Nasty COUNT(1) with 96 anchors and 3 targets, in a folder outside the experiment. The lifted and the control variant both passed.

### Results

| Board | Targets | Anchors | Rows × columns | Control variant |
| --- | ---: | ---: | --- | --- |
| adaptive (Tdoku 1106 no. 1) | 28 | 24 → 52 | 12,088 × 10,785 | ✗ |
| geometry_20 (same board) | 28 | 20 → 48 | 11,176 × 10,062 | ✗ |
| Norvig `hardest` no. 2 | 5 | 16 → 21 | 4,844 × 4,039 | ✗ |
| Norvig `hardest` no. 6 | 8 | 15 → 23 | 5,380 × 4,656 | ✗ |
| Tdoku 1106 no. 2 | 6 | 13 → 19 | 4,564 × 4,446 | ✗ |
| #187−64, COUNT(3) | 1 | 64 → 65 | 15,316 × 13,333 | ✔ |
| #218−41, COUNT(4) | 2 | 96 → 98 | 22,972 × 17,451 | ✔ |
| #343−68, COUNT(5) | 1 | 96 → 97 | 22,740 × 19,521 | ✔ |
| #97−37, COUNT(4) | 2 | 128 → 130 | 30,396 × 22,217 | ✔ |

- **H1 was confirmed.** The checker accepted all 9 lifted packages with the reference count, output "0 conditional eliminations". Every dual came from the lifted support, and no interior-point support was needed. The check took 0.2–2.6 s.
- **H2 was confirmed.** Every applicable tamper was rejected and the unchanged copies passed.
- **Control variant:**
  - on 4 COUNT boards (64–128 anchors) it succeeded without the target rows too. There, the rounding did no real work.
  - On all 5 format 1 packages the control variant failed: the dual LP was `Infeasible`.
  - A post-hoc analysis, not pre-registered ([`lifted_conditioning_control_bound.py`](experiments/lifted_conditioning_control_bound.py)): without the target rows the control LP allows a total weight of **43.6–52.5** on wrong candidates. The largest weight of the targets at the optimum is 0.05–0.57. These models were far from tight. The rounding did real work in them, and the anchor rows of the targets replace it completely.
- The five format 2 packages lifted from format 1 sources total 4.3 MB and are in `certificates/lifted/` (in Git). The four multi-solution COUNT packages are in `certificates/forum_sample/count/*_lifted_*` (outside Git).

### Interpretation

- Point 1 of the audit is now resolved **by machine check**, not only by wording. All 21 exported boards (22 packages, since adaptive and geometry_20 are the same board) have a package whose chain contains only LP duals:
  - 13 COUNT boards without conditional eliminations;
  - 9 lifted packages.
  The chain is: strong propagation (a base-LP dual) and one sparse SA-2 lift on the strong domains.
- The claim is exactly this. **The sparse SA-2 relaxation with the anchor set \(A\cup T\) on the domains of strong propagation** is consistent with the solutions and proves the count. Its rows are true SA-2 rows, applied to every solution.
- Full SA-2 on the original domains follows from this by a paper argument. For a candidate \(e\) eliminated by strong propagation, the anchor row of \(e\) over the cell group of \(a\) gives \(y_{a,e}\le x_e=0\). This step is not machine-checked separately.
- For the remaining unique boards with exact post-conditioning proofs, the lemma transfers the conclusion to the original model on paper. About 220 is the total number of uniquely solvable boards tested.
- The control variant shows that the "price" of the target rows is small. 1–28 anchors are added, up to 2.2 times as many rows, and these are still small LPs. It is worth using in the default export.

### Decisions

- The lifted packages are the published main certificates of the format 1 boards. The old packages are kept for history and comparison.
- The README claim is worded exactly as in the interpretation: machine-checked is sparse SA-2 on the strong domains; on paper are the lifting of the strong eliminations and the boards not exported.
- The conditioning lemma is added to the document `docs/ADAPTIVE_CERTIFICATE.md`.

### Open questions

- **Planned (not done):** a full machine check on the original domains. The pair columns of the candidates eliminated by strong propagation must then be forced to zero. One row per pair \((e, \text{anchor cell})\), up to hundreds of rows in total.
- Should the exporter's default variant anchor the targets at once (as in 42c)?

### Reproducibility

- Results commit `fd9bc56`, pre-registration and code `f827656`.
- From the folder `experiments` (`PYTHONPATH="../.deps;.."`):
  - `python lifted_conditioning.py`;
  - post-hoc analysis `python lifted_conditioning_control_bound.py`.
- Check: `python -I -S verifier/verify_adaptive_certificate.py certificates/lifted/adaptive_lifted_certificate.json`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. No randomness: the model is deterministic given the anchors.

## 2026-12-01 · Audit · Fixes from the external audit: checker errors, scope of the claim and code quality

### Hypothesis

Two external audits (the web version of Claude, 2026-12-01) found that the logic of the checker is correct: an accepted package proves uniqueness or the exact number of solutions. In addition the audits pointed out weak spots.

- The conditional step is a rounding. This was resolved in step 42c.
- Malformed input could crash the checker instead of ending with a `ValueError`. The tamper harness caught only `ValueError`.
- The docstring of `export_count_certificates.py` was out of date, and `highspy` was missing from the dependencies.
- Time limits are in wall-clock time, and "fractional vertex" is a numerical claim.
- `exact_zero_dual` depends on a denominator heuristic.
- `run_size` did not check rounded points against the group equations.

The goal was to fix these without invalidating any existing certificate.

### Method

- **Checker.** `check_schema` checks the type of every field before any arithmetic:
  - integers, but not `bool`;
  - rationals of the form `p` or `p/q` with \(q>0\);
  - pairs `[a, b]` with \(a<b\);
  - file names without a folder;
  - missing fields and a missing matrix file.
  
  The exit code is 0 VALID, 1 INVALID (every `ValueError`) and 2 ERROR (any other exception, i.e. a checker bug; the package then stays undecided).
- **Tamper harness.** The harness has three states, and only INVALID counts as a rejection. New tampers: `unsorted_pair`, `zero_denominator_dual`, `float_anchor`, `missing_field` and `missing_matrix_file`. We also tried the harness with the old checker.
- **Strong dual.** The new function `zero_dual_certificate` (`sudoku_lp/lp_strict_dual.py`) first tries the rationalised marginals. If they do not fit, it uses the strict-slack dual on the zero-cost columns. The solution is rounded to a dyadic grid and repaired exactly on independent columns, as in the 42a exporter. Both exporters use the function. To try the fallback we passed in zero marginals.
- **Rounded points.** `rounded_point` is in `lp_multi_solution.py`, and the `_timed` variant uses it too. A rounded LP point must satisfy every group equation, otherwise a `RuntimeError` is raised.
- **Other fixes.**
  - On a failed dual the exporter stores `check_records`.
  - The docstring now describes the checker of 42b.
  - `requirements.txt` includes `highspy==1.16.0`.
  - In `lp_219_diagnosis` the budget is passed as a parameter; the monkeypatch was removed.
- **Code quality.**
  - We removed 63 unused imports and 2 unused variables. The `ROOT` re-export disappeared, so `lp_lowvar_pipeline` now takes `ROOT` from the module `sudoku_lp.paths`.
  - We added `.gitattributes` (LF), `pyproject.toml` (`pip install -e .`) and the GitHub Actions workflow `verify.yml`. It contains the checker and the tampers on the tracked packages, pyflakes, and a smoke test exporting Nasty COUNT(1).
  - The README got cross-platform run instructions and the section "What is exact and what is measured".
- **Rerun of the checks.** All 898 local packages were checked with the new checker. Tampers were made on 16 packages: the 10 tracked ones, the 4 lifted COUNT packages, #197−0 and #219−59.

### Results

- All **898/898** packages were VALID.
- The tamper check passed on all **16/16** packages: 194 applicable tampers were rejected as INVALID and there were 0 ERRORs.
- The old checker gave ERROR on the five new tampers (`KeyError`, `ZeroDivisionError`, `TypeError`, `KeyError`, `FileNotFoundError`). The new one rejects all of them as INVALID.
- The strict-slack fallback, forced on, gave a strong dual with 324 multipliers, which the checker accepted. The first attempt failed because the tight columns of the base LP are dependent (`choose_rows`). This was fixed by choosing independent columns.
- `rounded_point` gave 2 solutions on board #311−56 at 64 anchors in both pipelines, as before.
- pyflakes was clean on every tracked Python file. Every module imports. Three scripts do work already at import time, as before.
- Audit observations checked in the code:
  - the `solve` of lookahead raises an exception on an LP failure, adaptive does a `break` and stores the status;
  - the time limit is 15 s per LP;
  - the results contain 17 LP statuses 1 (time limit) in steps 8, 11 and 24;
  - the final pipeline (step 34 and later) already used the strict-slack fallback before the audit.

### Interpretation

None of the fixes changed the validity of any certificate. What changed is how malformed input is handled, and that the rounding-free packages (42c) are now the published main certificates. The historical rates (certified percentages, anchor counts) remain measurements that depend on the machine, the load and the denominator heuristic of earlier steps. The README now says so directly. CI and `pip install -e .` could not be run locally; they run after the first push to GitHub.

### Decisions

- From now on new experiments put shared code into `sudoku_lp/`. Existing files are not moved, because the log's commands and the pre-registration hashes refer to the current paths.
- The pre-registration hashes apply to the versions before the cleanup: commits up to `4a3c440`; cleanup `8ed09ae`.

### Open questions

- Does CI pass on GitHub the first time (Linux, `pip install -e .`, HiGHS version)?
- Should the multi-solution pipeline store exact fractional witnesses (`exact_witness`) for the claims "fractional vertex at k anchors"?

### Reproducibility

- Commits:
  - `4cd8b6b` (checker, harness, exporters, fallback, `rounded_point`, README);
  - `8ed09ae` (imports and the budget parameter);
  - `e9ac4f4` (CI, `.gitattributes`);
  - `13ffc60` (`pyproject.toml`, instructions);
  - `f73bf23` (output of the rerun).
- Rerun from the repository root: `sh results/step42/run_audit_reverify.sh`. The output is in the files `results/step42/audit_verify_all.txt` and `audit_tamper.txt`.
- Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, pyflakes 4.0.3. No randomness.

## 2026-12-01 · Repo · The English log and its consistency check

This is an infrastructure step, not an experiment. At the user's request the log now exists in English too, because the repository is going public.

- **Done.** The file `RESEARCH_LOG.en.md` translates all 71 entries. Headings, tables, numbers, links, code blocks and commit hashes are the same; numbers are in English form (`1,419` and `32.5`). The Estonian log remains canonical.
- **Check.** [`check_log_translation.py`](docs/check_log_translation.py) compares the files entry by entry: dates, the number of subheadings and table rows, hashes, links, code blocks and the multiset of numbers. On its first run it found 20 differences. They were gaps in the checker's formatting rules (LaTeX comma, sets, thousands separator) and four places where the translation added a number (for example "degree-2" instead of the words "teise astme"). These were fixed, and now there are 0 differences. The check also runs in CI.
- **Rule.** AGENTS.md now requires every new entry to go into both files in the same commit, with the check giving 0 differences.
- **Reproducibility.** Commit `98c0c9f`. From the repository root: `python docs/check_log_translation.py` (standard library only).

## 2026-12-01 · Pre-push review and regression checks

### Hypothesis

Malformed proof packages should return INVALID and valid packages should pass. The exact dual helper must check the right-hand-side coefficients in general. Step 42c should use the verified proofs from the previous model.

### Method

We reconstructed the required pair columns and added a check for missing columns. Tests covered a malformed filename, a missing package and fully given boards in both formats. We forced the dual fallback on synthetic LPs and on the archived adaptive board's preprocessing problem. We compared the wording of the step 42c claims in both logs. We ran a new COUNT export and a lifted export in separate temporary directories.

### Results

All 898 local packages passed exact verification. Across the 10 tracked packages, 130 altered copies were rejected and 0 returned ERROR. Both fully given controls passed. Three dual regression tests passed. The forced strict-slack fallback on the archived board produced 324 rational multipliers. The Nasty COUNT(1) smoke test passed, as did verification and tamper checks on the rebuilt lifted Norvig #2 package. The CI certificate command for the ten packages ran in local Git Bash. Pyflakes, YAML validation and an editable install from an isolated Windows checkout passed.

### Interpretation

A missing pair column previously produced ERROR. The fast dual path treated nonzero right-hand-side entries as ones and could thus certify a false bound for a right-hand side other than 0/1. The strong-dual support heuristic can remain incomplete when the zero-cost columns do not describe the support of the optimal face. On a test model an exact dual was found with the correct support supplied. Rounding-free in 42c describes eliminating the integer inference step. Rational reconstruction of trial multipliers is allowed because the package is checked exactly.

### Decisions

The 42c exporter uses the verified source package's preprocessing proof and targets. We clarified the lemma's induction over earlier passes and the format terminology in both logs. CI finds packages through the Git index and exercises both exporters.

### Open questions

The hosted GitHub Actions run still needs confirmation on the first push. The remaining English entries have yet to receive a semantic audit.

### Reproducibility

Experiment commit e3b60b0e5df6d1b8fd09e6cfd8f97c529796548c. Run python -m unittest discover -s tests, python -I -S verifier/check_verifier_tamper.py and python docs/check_log_translation.py. Export commands are in .github/workflows/verify.yml. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, Pyflakes 4.0.3 and setuptools 77.0.3. No new random seeds were added.

## 2026-12-01 · Repo · First CI run: `verifier` was missing from the installed packages

- **Failure.** In the first GitHub Actions run the `export-smoke` job failed with `ModuleNotFoundError: No module named 'verifier'`. `pip install -e .` installed only the package `sudoku_lp`, but `lp_full_sa2_check.py` imports the checker. Locally the error was hidden by a `PYTHONPATH` that contains the repository root.
- **Fix.** `pyproject.toml` now installs the packages `sudoku_lp` and `verifier`. Checked in a clean venv (`pip install -e . --no-deps --no-build-isolation`) with only `.deps` on `PYTHONPATH`: the unit tests, the Nasty COUNT(1) export with its check and the Norvig #2 lifted export passed.
- Certificates and results are not affected. The repeated run on GitHub must be checked after the push.

## 2026-12-01 · Repo · Fresh-clone check: quickstart bug, README inconsistencies and a gap in the lemma

An external check (the web version of Claude) cloned the public repository. All 10 tracked packages were VALID and the tampers PASS. Problems found and fixes:

- **Bug: the README quickstart did not work in a fresh clone.** `python experiments/lp_user_puzzle.py nasty` proved the board, but writing the package failed, because the git-ignored folder `certificates/forum_sample/` does not exist in a clone. The error was recorded as the outcome `pipeline_open`, which looks like "the method did not prove it". Fix: `export()` creates the folder itself, and an exception inside `pipeline()` gives the outcome `pipeline_error`. CI did not see it, because the smoke test wrote to `$RUNNER_TEMP`; CI now also runs the README quickstart. In a fresh clone: both orderings `pipeline_proof` (96 and 64 anchors), checker VALID.
- **README: rounding.** The sentence "no integer rounding step is used" held only for the folder `certificates/lifted/` and the multi-solution packages. The other packages, including those the pipeline writes, contain conditional eliminations. The wording was fixed.
- **README: boards.** "~220, of which 55" did not match the results table (71 boards needed SA-2). The 100 new boards of steps 40–40b were added to the table (22 by preprocessing, 78 by SA-2); in total about 320 boards, of which 149 needed SA-2.
- **README: 898 packages.** The claim could not be checked from the public repository. The new file `docs/package_manifest.tsv` gives the SHA-256 of all 898 checked packages (the JSON and both matrices). The README says that CI checks the tracked packages and that the others must be regenerated.
- **Gap in the lemma.** The sum runs over all 324 groups, but the groups of fixed cells are left out of \(M\). Added to the proof: for a fixed candidate \(f\), \(w_f=x_t\), because \(y_{t,f}=x_t x_f=x_t\); the checker checks the dual on the columns of fixed candidates too.
- **The demo** is now in English.

Results and certificates do not change.

## 2026-12-01 · Repo · Correction: multi-solution packages and rounding in the README

The README fix of the previous entry was imprecise. The sentence "the multi-solution packages are chains of exact LP duals only" does not hold at the package level. `export_count_certificates.py` still writes `conditional_passes`, and the COUNT packages of four boards (#187−64, #218−41, #343−68, #97−37; both the `var_low` and the `lowvar_mid` package) contain 1–2 conditional eliminations. Only the `*_lifted_*` packages of these boards are rounding-free (step 42c). The README now says: every package whose `conditional_passes` is empty is rounding-free; that holds for the folder `certificates/lifted/`, the four `*_lifted_*` packages and the multi-solution packages of 13 boards. Found by an external check.

## 2026-12-02 · Step 43 · Model, pipeline and checker for n × n boards

### Hypothesis

The model hardcodes the 9 × 9 board (81 cells, 324 groups, symbols 1–9). If the geometry comes from the board size, the same pipeline and the same checker work on 16 × 16 boards, and the 9 × 9 results do not change.

### Method

- **Geometry.** The new module [`board.py`](sudoku_lp/board.py) gives the units, peers, base-matrix rows, labels, symbols `1-9A-P` and a bit-mask completion search of an n × n board. `BOARD9` repeats the constants of the module `lp_experiment_9x9`.
- **Pipeline and export.** `collection_job` picks the board from the number of givens. The uniqueness pre-check stays for the 9 × 9 board only, because on the 16 × 16 board plain search did not finish within 100 seconds. For other sizes the first integral scout point is the reference and the certificate proves uniqueness. `export()` writes the field `size` only when the board is not 9 × 9.
- **Checker.** [`verify_adaptive_certificate.py`](verifier/verify_adaptive_certificate.py) reads the field `size` (default 9; allowed 4, 9, 16 and 25) and derives the group layout, the symbols and the matrix dimensions from it. The checker still uses only the standard library.
- **Controls.** All 898 local packages were checked with the new checker, and the tampers were run on the same 16 packages as in the audit. The Nasty board was rerun with both orderings. The new test [`test_board.py`](tests/test_board.py) compares the 9 × 9 geometry with the old constants and the checker's groups with the matrix rows for sizes 4, 9 and 16.
- **16 × 16 board.** The board `scaled_16x16_000001` of the Scaled Sudoku Instances dataset (94 givens) ran through the pipeline unchanged.

### Results

| Check | Result |
|---|---|
| Local packages | 898 / 898 VALID |
| Tampers (16 packages) | exit code 0, 226 INVALID |
| Nasty `var_low` | 96 anchors, 132 LPs, package identical byte for byte |
| Nasty `lowvar_mid` | 64 anchors, 131 LPs, package identical byte for byte |
| `scaled_16x16_000001` | 148 open cells → 0 after conditional LPs, 26 s |

There are 32 more tampers than in the audit (194), because the harness now has two new cases per package: `missing_pair_column` and `unsafe_matrix_name`. No line of the audit output disappeared. The artifacts are in the folder [`results/step43`](results/step43).

### Interpretation

The generalization did not change the 9 × 9 results. The 16 × 16 board was already decided by conditional LPs, so the 16 × 16 SA-2 export and checker have not yet been tried on a real board. For now only the unit test checks them.

### Decisions

- 9 × 9 packages stay the same; packages of other sizes carry the field `size`.
- Harder 16 × 16 boards are made from the existing board by removing givens, without downloading new data.

### Open questions

- **Running:** [`harder_16x16.py`](experiments/harder_16x16.py) removes givens in a random order (seed 43). A removal is kept when propagation and conditional LPs still decide the board uniquely. The result is a board that no further removal leaves decided by conditional LPs.
- **Planned:** the variants of that board with one given fewer go into the SA-2 pipeline. If a certificate appears, it is the first 16 × 16 SA-2 proof; if not, it stays open whether the board has several solutions.

### Reproducibility

Experiment commit 0de52be. Run from the repository root `sh results/step43/run_regression.sh`, `python experiments/lp_user_puzzle.py --out results/step43/nasty_regression.json nasty`, `python experiments/lp_user_puzzle.py --out results/step43/scaled16.json scaled16` and `python -m unittest discover -s tests`. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Random seed 43 (`harder_16x16.py`).

## 2026-12-02 · Step 43b · 16 × 16: clue removal and the first SA-2 run

Continuation of step 43 (there "running" and "planned").

### Hypothesis

Removing givens from the board `scaled_16x16_000001` gives a board with one solution that conditional LPs do not decide. On such a board the SA-2 pipeline should give an exact proof.

### Method

- **Removal.** [`harder_16x16.py`](experiments/harder_16x16.py) tried all 94 givens in a random order (seed 43). A removal is kept when propagation and conditional LPs decide the board.
- **SA-2.** The variant with the fewest open cells after conditional LPs (r7c15=E removed) went into the pipeline `lp_user_puzzle.py` with both orderings.
- **Independent check.** The new script [`count_solutions_milp.py`](experiments/count_solutions_milp.py) counts solutions by integer programming (HiGHS MIP and no-good cuts), independently of SA-2. We checked the original board, the SA-2 variant (up to 10 solutions) and all 94 variants with one given fewer (up to 2 solutions).

### Results

| Check | Result |
|---|---|
| Removal, 94 tries | 0 kept; open cells 116–155, 67 min |
| r7c15=E removed, `var_low` | 128 anchors: integral scout point, wrong-candidate mass 86; all 413 candidates (190,444 rows): fractional, 41 min |
| r7c15=E removed, `lowvar_mid` | full lift: LP time limit 3600 s |
| MILP, original board | 1 solution, 2 s |
| MILP, r7c15=E removed | ≥ 10 solutions, 10 s |
| MILP, all 94 variants | each has ≥ 2 solutions, 87 s |

The artifacts are in the folder [`results/step43`](results/step43). The file `harder16_seed43_minimal.sdk.txt` is the original board, because no given was removed.

### Interpretation

The hypothesis did not hold. The original board is minimal: removing any given creates several solutions. So removal cannot turn this board into a harder board with one solution. The fractional point of the SA-2 run was on a board with several solutions and is not a counterexample to the claim about boards with one solution. The run also showed the scale: the full 16 × 16 lift took 41 minutes, and with the second ordering it exceeded the time limit.

### Decisions

- Harder 16 × 16 boards with one solution must come from elsewhere: either generated or taken from other boards of the dataset.
- MILP checks the number of solutions first, and only then do boards go into the SA-2 pipeline.

### Open questions

- **Planned:** boards with one solution that conditional LPs do not decide. The options are removing givens from a solution grid with a MILP uniqueness check, or other Scaled Sudoku Instances boards (downloading needs permission).
- Does the full 16 × 16 lift fit within the one-hour LP limit when there are 400 or more open candidates?

### Reproducibility

Experiment commit 06d809f. From the repository root: `python experiments/harder_16x16.py --seed 43`, `python experiments/lp_user_puzzle.py --out results/step43/scaled16_minus_r7c15.json results/step43/scaled16_minus_r7c15.sdk.txt`, `python experiments/count_solutions_milp.py results/step43/scaled16_minus_r7c15.sdk.txt --limit 10` and `python experiments/count_solutions_milp.py data/scaled_16x16_000001.sdk.txt --children`. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Random seed 43; scout point seed 0.

## 2026-12-02 · Step 43c · 16 × 16: is the fractional scout point in the convex hull of the solutions?

Corrects the interpretation of step 43b. The question was raised by the co-author: a fractional point on a board with several solutions may be a convex combination of the solutions. Only a point outside the convex hull of the solutions would be a counterexample.

### Hypothesis

The fractional scout point of the full lift in step 43b (var_low, all 413 anchors) belongs to the convex hull of the solution set S. If the LP value for the objective c is smaller than the minimum of c·x over S, the point is outside the hull and SA-2 is not exact on this board.

### Method

- **Board and preprocessing:** the same as in step 43b (`scaled16_minus_r7c15`; 116 open cells, 413 candidates).
- **All solutions:** MILP with no-good cuts, without an upper limit. This only classifies the experiment and is not part of a proof.
- **Scout LP:** the var_low ordering from 128 base points, the full lift (190,444 × 83,301) and the same scout cost c (seed 0) as in the pipeline, HiGHS IPM with crossover.
- **Comparison:** the LP value vs the exact minimum of c·x over S. When S is complete, the L1 distance of the point from the convex hull is also computed (an LP over the weights). The script [`hull_check_16x16.py`](experiments/hull_check_16x16.py) was committed before the run.

### Results

| Quantity | Value |
|---|---|
| Solutions (complete list) | 548, 6 min |
| Scout LP value | −1381.9999995 |
| Minimum of c·x over S | −1382 (attained by one solution) |
| Gap | \(4.7\cdot10^{-7}\) |
| L1 distance from the hull | 0 (\(-1.2\cdot10^{-7}\)) |
| Largest deviation from an integer | \(1.007\cdot10^{-8}\) |
| Scout LP time | 1710 s |

Artifacts: [`hull_check.jsonl`](results/step43/hull_check.jsonl) and the point `hull_check_point.npy`.

### Interpretation

The point is not outside the hull: the LP value equals the minimum over S within numerical precision, and the point is the one solution that attains the minimum. The largest deviation of this point from an integer is \(1.007\cdot10^{-8}\), but the pipeline's integrality threshold is \(10^{-8}\). So the "fractional" point of step 43b was probably a rounding error around a large LP, not truly fractional. The point of step 43b was not saved, so it cannot be checked directly. No counterexample was found on this board. This does not prove that the SA-2 projection is the convex hull of S; it only shows that the optimum for this objective lies in the hull.

### Decisions

- The word "fractional" in step 43b should be read as: the \(10^{-8}\) threshold was exceeded, and the point may be integral within numerical error.
- From now on, 16 × 16 runs save the largest deviation of the scout point from an integer. The threshold is changed only by a pre-registered decision, because it is part of the pipeline.

### Open questions

- Does the numerical precision of a larger lift need a different threshold (for example \(10^{-6}\) with an exact check), so that 16 × 16 boards with one solution are not wrongly left "open"?
- The exactness of SA-2 on 16 × 16 boards with several solutions (COUNT): a board with 548 solutions is too large for that; boards with 2–3 solutions are needed.

### Reproducibility

Experiment commit 48b2c6e (script before the run), results f868ad4. From the repository root: `python experiments/hull_check_16x16.py`. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Scout point seed 0, base point seeds 0–127.

## 2026-12-02 · Step 44 · Pre-registration: the hardest Scaled Sudoku 16 × 16 boards

Written before any result was seen. Continues the decision of step 43b to look for 16 × 16 boards with one solution elsewhere.

### Hypothesis

- **H1.** On every chosen board the published solution is correct and MILP finds exactly one solution.
- **H2.** At least one chosen board stays open after propagation and conditional LPs.
- The numbers of open cells and the times are descriptive.

### Method

- **Data.** [Scaled Sudoku Instances](https://github.com/zayenz/scaled-sudoku-instances/tree/a8596ccaa29587c821c1ccf29225a66a7b4d5a13) commit a8596cc (MIT), folder `base/16x16`: 10,000 minimal boards with one solution. Hardness classes of the dataset: DomBS 6579, DomDS 1885, UNSOLVED 1514, BndDS 12, BndBS 6, Dom 4. The board used so far, `puzzle-000001`, is in the class DomBS.
- **Selection.** The first 30 boards of the class UNSOLVED (no propagation of the dataset solves them without search) in file path order. No selection is made with our method.
- **Screening.** [`scaled16_screen.py`](experiments/scaled16_screen.py): check of the published solution, the MILP number of solutions (up to 2, classification only), open cells after propagation and conditional LPs.
- **Next (step 44b).** Boards that stay open go into the SA-2 pipeline unchanged: orderings var_low and lowvar_mid, anchor steps 64, 96, 128 and all, integrality threshold \(10^{-8}\). In addition the largest deviation of the scout point from an integer is saved. The threshold is not changed.

### Results

None yet.

### Interpretation

None yet.

### Decisions

- The data is outside the repository (`C:\stuff\scaled-sudoku-instances`, a sparse clone of the folder `base/16x16`); the repository refers to the commit.

### Open questions

- **Planned:** screening (30 boards), then SA-2 on the open boards.

### Reproducibility

The script is committed before the run; the hash goes into the results entry. Data: `git clone --filter=blob:none --sparse https://github.com/zayenz/scaled-sudoku-instances.git`, `git sparse-checkout set base/16x16`, `git checkout a8596ccaa29587c821c1ccf29225a66a7b4d5a13`. Run: `python experiments/scaled16_screen.py PATH --count 30`. No random seeds are used.

## 2026-12-02 · Step 44 · Results: screening and the start of the SA-2 run

Results of the step 44 pre-registration (commit 396590f).

### Hypothesis

The same as in the pre-registration: H1 (the published solution is correct and there is one solution) and H2 (at least one board stays open after conditional LPs).

### Method

As in the pre-registration. 30 boards of the class UNSOLVED, `chunk-0001` files `puzzle-000004` … `puzzle-000172`. The boards that stayed open went into the SA-2 pipeline in increasing order of the number of candidates ([`sa2_order.txt`](results/step44/sa2_order.txt)). The pipeline now saves, for every stage, the largest deviation of the scout point from an integer (`max_deviation`); it is not used in decisions.

### Results

| Measure | Result |
|---|---|
| Published solution correct | 30 / 30 |
| MILP: exactly one solution | 30 / 30 |
| Open cells after propagation | 118–153 |
| Decided by conditional LPs | 20 / 30 |
| Left open | 10 / 30 |
| Open cells on the open boards | 116–149 |
| Candidates on the open boards | 450–647 |
| Conditional LP time per board | 13–66 s |

Open boards: `puzzle-000146` (450 candidates), `000158` (479), `000063` (491), `000004` (567), `000100` (574), `000087` (599), `000085` (617), `000143` (617), `000141` (634), `000079` (647). Data: [`scaled16_screen.jsonl`](results/step44/scaled16_screen.jsonl).

### Interpretation

H1 and H2 hold. Two thirds of the hardest class of the dataset are already decided by conditional LPs; the other ten are the first 16 × 16 boards with one solution that need the SA-2 lift. All of them have more candidates than the board of step 43c (413), where the full lift took 29–41 minutes.

### Decisions

- The SA-2 pipeline runs on all ten boards in sequence, in one process (step 44b).

### Open questions

- **Running:** step 44b. On how many boards do proofs come at the anchor stages 64–128, and does the full lift fit within the one-hour LP limit?

### Reproducibility

Screening commit 396590f. Run: `python experiments/scaled16_screen.py C:\stuff\scaled-sudoku-instances --count 30`. SA-2 run: `python experiments/lp_user_puzzle.py --out results/step44/sa2.json` and the boards in the file `sa2_order.txt`. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. No random seeds were added.

## 2026-12-02 · Planned research direction · Finding the smallest sufficient anchor set

This is a planned direction, not a finished experiment. The user proposed it during the step 44b run: after the 16 × 16 experiments, go back to anchor choice and develop a method that finds the smallest anchor set a proof needs. Step 44b runs to the end unchanged.

### Goal

Find an anchor set \(S\) for which the uniqueness LP of the sparse lift has zero wrong mass, with \(|S|\) as small as possible. The end result is a rule that picks such a set without solving the full lift. The smallest sets found with expensive methods are the data for evaluating that rule.

### What earlier steps say

- **The row ℓ1 dual is not sparse in anchors (step 27a).** On board no. 196 the ℓ1-minimal dual used 228 anchors of 232.
- **Reweighting anchor groups shrinks the set (steps 30a and 31b).** On board no. 196 the set shrank in five rounds from 220 to 83, and the 83-anchor proof was verified. The shrinking slowed down, and every round was a full-model LP (1,138–2,019 s under load). 83 is an upper bound, not the minimum.
- **Ablation (step 40c (c)).** On the 44 boards that `lowvar_mid` proved with 64 anchors, removal in reverse order left a median of 44.5 anchors. The distribution was bimodal: 13–25 and 45–58. Other orders were not tried.
- **No board has a lower bound.** All numbers so far are upper bounds.

### Planned parts

1. **Upper bounds.** On one set of boards, compare anchor-group reweighting, ablation in several orders, and their combination (reweighting, then ablation of the remaining set).
2. **Lower bounds.** An essential anchor is one without which even all the other anchors do not suffice. Every sufficient set contains all essential anchors, so their number is a lower bound. The exact minimum could come from a mixed-integer model with binary anchor variables on the dual. This must first be agreed with the collaborator, because MILP has so far been allowed only for classification. Here it would choose anchors; the proof would still be the LP dual of the chosen set.
3. **Predictive rule.** Can the structure of the smallest sets (position, units, roles in the sense of step 35, the linked pairs of step 40c) be predicted without the full lift? The rule is pre-registered and evaluated on new boards.
4. **GPU as an accelerator.** The reweighting rounds are full-lift LPs, over an hour on 16 × 16 boards (step 44b). A first-order method (PDLP) on the GPU could solve them approximately. An approximate dual is enough to choose anchors, because the proof is made exactly on the CPU for the chosen set and the verifier stays the same. The GPU result is not part of the chain of proof.

### Planned order

1. A light check with no new LPs: how many of the 96 anchors the dual of the exact proof of board `puzzle-000146` uses (step 44b).
2. A 9 × 9 comparison on the 44 boards of step 40c (c): reweighting, random ablation orders and the lower bound from essential anchors.
3. GPU feasibility: solve one 9 × 9 full-lift LP with GPU PDLP and compare accuracy and time with HiGHS. Permission for the download is asked separately.
4. The 16 × 16 boards that step 44b did not prove: anchors chosen with the GPU and an exact proof on the CPU.

### Limitations

- Every experiment is pre-registered. The heuristic is not tuned per board.
- Adding anchors should only strengthen the lift. This monotonicity must be checked before the lower bounds are used.
- The dual is not unique, so one dual gives one sufficient set, not necessarily the smallest.
- PDLP accuracy is about \(10^{-4}\)–\(10^{-8}\). The threshold for the dual support affects the choice and must be fixed before the experiment.

## 2026-12-03 · Step 44b · SA-2 on ten open 16 × 16 boards: one proof, the rest at the time limit

The second part of the step 44 pre-registration (commit 396590f) and a continuation of the step 44 results entry. The run was stopped at the user's request after about 20 hours; three boards were not run.

### Hypothesis

In the pre-registration this part was descriptive: does the SA-2 pipeline prove the boards that stayed open, and at which anchor stage. In addition, `max_deviation` was saved for every stage.

### Method

- **Boards:** the ten open boards of step 44 in increasing order of the number of candidates ([`sa2_order.txt`](results/step44/sa2_order.txt)).
- **Pipeline:** unchanged, commit 4326544. Orderings var_low and lowvar_mid, stages 64, 96, 128 and all candidates, scout LP with seed 0, integrality threshold \(10^{-8}\), time limit of 3,600 s per LP. One process, no other heavy jobs at the same time.
- **Check:** the proof packages were checked with the standard-library verifier (`python -I -S`) and the solution was compared with the dataset `solution_grid`.
- **Deviation from the pre-registration:** the run was stopped on 2026-12-03 at 08:44 at the user's request. lowvar_mid of board `000085` was left unfinished (the full lift had run for about 2 hours), and boards `000143`, `000141` and `000079` were not run. The file `sa2.json` was not written, because it is written at the end of the run; the results are in the files [`sa2_stdout.txt`](results/step44/sa2_stdout.txt) and [`sa2.progress.jsonl`](results/step44/sa2.progress.jsonl).

### Results

| Board | Candidates | var_low | lowvar_mid |
|---|---:|---|---|
| `000146` | 450 | proof with 128 anchors, 371 s | proof with 96 anchors, 305 s |
| `000158` | 479 | 128-anchor LP at the time limit, 3,777 s | 96-anchor LP: HiGHS "Solve error", 479 s |
| `000063` | 491 | full lift at the time limit, 3,737 s | full lift at the time limit, 3,726 s |
| `000004` | 567 | full lift at the time limit, 3,819 s | full lift at the time limit, 3,806 s |
| `000100` | 574 | full lift at the time limit, 3,793 s | full lift at the time limit, 10,600 s |
| `000087` | 599 | full lift at the time limit, 3,898 s | full lift at the time limit, 21,096 s |
| `000085` | 617 | full lift at the time limit, 3,817 s | stopped |
| `000143`, `000141`, `000079` | 617–647 | not run | not run |

- **`000146`:** both packages are valid (VALID): 59,344 × 48,321 (var_low) and 44,624 × 37,963 (lowvar_mid), each with 1,997 propagation and 39 conditional eliminations. The solution of both matches the published solution.
- **Fractional stages:** all 64–128-anchor stages that finished, apart from the `000146` proofs, were fractional. `max_deviation` was 0.486–0.500; the only exception was `000146` var_low with 96 anchors (0.333).
- **LP times of the sparse stages:** 11–223 s.
- **Full lift:** no full-lift LP finished, so for no board is it known whether the full lift gives an integral point.
- **Time limit exceeded:** in two lowvar_mid runs (`000100` and `000087`) HiGHS reported the time limit only after 2.9 and 5.9 hours. Meanwhile the process used one core and 11.5 GB of memory.

### Interpretation

- Of the ten open boards the pipeline proved one. On the six other boards where the run started, no finished 64–128-anchor stage gave an integral point, and the full lift (491–617 candidates) does not fit within one hour with the interior-point method of CPU HiGHS.
- This is not a counterexample to the method: no fractional full-lift point was seen. The result shows a computational limit, not a weakness of the relaxation.
- The reason for exceeding the time limit is unconfirmed. Hypothesis: the time limit is not checked in some phase of HiGHS (for example crossover). The full lift is the same model in both orderings with a different row order, so the difference probably comes from numerics, not from the model.
- Scope: one dataset, one solver, one seed.

### Decisions

- The run was stopped; it is not continued in the same form.
- The next direction is the planned anchor choice (planned entry "Finding the smallest sufficient anchor set", 2026-12-02) and the GPU as an accelerator.
- The `000146` packages stay in the git-ignored folder `certificates/forum_sample/`.

### Open questions

- Does the full lift prove boards `000063`–`000085` if the LP can run to the end (without a time limit or with the GPU)? A separate pre-registered experiment.
- Why did HiGHS exceed the time limit, and why did `000158` lowvar_mid give "Solve error" at 96 anchors? Check with the HiGHS log.
- Does the `000146` package go among the tracked packages and the CI check?

### Reproducibility

Code commit 4326544ab549f0ad92479a4e0398f1735dbfd19a. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0, Intel i7-13700K. Scout seed 0, no other random seeds were used. Data: Scaled Sudoku Instances commit a8596cc.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/lp_user_puzzle.py --out results/step44/sa2.json (Get-Content results/step44/sa2_order.txt)
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/user_puzzle-000146.sdk_pipeline_lowvar_mid_96_certificate.json
```

## 2026-12-03 · Step 45a · Does the dual of the `000146` proof show the needed anchors?

The first step of the planned direction "Finding the smallest sufficient anchor set" (2026-12-02). No new LPs were solved.

### Hypothesis

If the dual of the exact proof of step 44b has anchors whose rows all have a zero multiplier, those anchors are not needed for the proof. Their number would be the first upper bound on the smallest sufficient set.

### Method

The two packages of board `puzzle-000146` (lowvar_mid with 96 and var_low with 128 anchors) were read, and the nonzero dual multipliers were counted, as well as the anchors with at least one nonzero multiplier.

### Results

| Package | Rows | Nonzero dual | Anchors | Anchors used in the dual |
|---|---:|---:|---:|---:|
| lowvar_mid 96 | 44,624 | 44,624 | 96 | 96 |
| var_low 128 | 59,344 | 59,344 | 128 | 128 |

### Interpretation

In the dual of both packages all multipliers are nonzero. This follows from the method: the strict-slack dual (step 29) looks for an interior point, not a sparse dual. Therefore the existing proof says nothing about which anchors are needed. The hypothesis was left untested, not rejected.

### Decisions

- Finding the needed anchors requires a sparse dual (the anchor-group reweighting of step 30a, [`lp_group_sparse_dual.py`](experiments/lp_group_sparse_dual.py)) or ablation (step 40c (c), [`lp_anchor_ablation.py`](experiments/lp_anchor_ablation.py)). Both need new LPs and a pre-registration.

### Open questions

- **Planned:** reweighting and ablation on the 96-anchor model of board `000146` and on the 44 boards of step 40c (c).

### Reproducibility

The packages come from the code in commit 4326544ab549f0ad92479a4e0398f1735dbfd19a (step 44b). Count: [`count_dual_anchors.py`](experiments/count_dual_anchors.py), commit deda5f726737fdd5725d29b3e707119bd531370d, Python 3.12.10, standard library only. No random seeds were used.

```powershell
python experiments/count_dual_anchors.py certificates/forum_sample/user_puzzle-000146.sdk_pipeline_lowvar_mid_96_certificate.json certificates/forum_sample/user_puzzle-000146.sdk_pipeline_var_low_128_certificate.json
```

## 2026-12-03 · Step 45b · Anchor-group reweighting and ablation on board `000146`: the method does not scale to 16 × 16, at least for now

Continues the decision of step 45a. The experiment only reached the smoke test; the pre-registration was not committed and no full run was made. This entry records what the smoke test and the diagnostic after it showed.

### Hypothesis

The anchor-group reweighting of step 30a (`group_sparse_dual`) and the ablation of step 40c (c) find a smaller set among the 96 lowvar_mid anchors of board `puzzle-000146` whose wrong mass is still zero. Planned hypotheses: H1 fewer than 96 anchors, H1b at most 64 anchors, H2 ablation removes more anchors after reweighting, H3 the proof of the final set passes the verifier.

### Method

- **Model:** the preprocessing, the 128 base points and the lowvar_mid order were computed again as in the pipeline; the labels of the 96 anchors had to match those of step 44b.
- **Smoke test:** one reweighting round (weights 1) and two ablation steps, without a proof. HiGHS IPM as in the pipeline.
- **Diagnostic after the smoke test:** the strict-slack dual of step 44b was computed again and checked against the constraints of the sparse dual; then `group_sparse_dual` was solved again with IPM without presolve and with simplex (time limit 3600 s).

### Results

| Step | Result | Time |
|---|---|---:|
| Rebuild, wrong mass with 96 anchors | labels match, wrong mass \(-1.3 \cdot 10^{-12}\) | 57 s |
| Part A round 0, IPM | "Infeasible", 0 anchors chosen | 91 s |
| Ablation step 1 (95 anchors), IPM | did not finish, stopped | over 2 h |
| Strict-slack dual | Optimal, \(\delta = 1\); equality residual \(3.3 \cdot 10^{-8}\), inequalities satisfied | 149 s |
| `group_sparse_dual`, IPM without presolve | "Infeasible" | 97 s |
| `group_sparse_dual`, simplex | time limit | 3600 s |

Model: 44,624 rows, 37,963 columns, 2,130 tight columns. Outputs: [`anchor_minimal_000146_smoke.jsonl`](results/step45/anchor_minimal_000146_smoke.jsonl), [`group_sparse_diag_000146.txt`](results/step45/group_sparse_diag_000146.txt).

### Interpretation

- The sparse dual problem is feasible, because the strict-slack dual satisfies its constraints (\(t_a\) is unbounded). The "Infeasible" from HiGHS is therefore a numerical failure, not a property of the problem.
- Ablation with single LPs is too slow on a 16 × 16 board in its current form: the first 95-anchor LP did not finish in two hours, although the 96-anchor LP was solved in 57 seconds. 96 steps would take days.
- The conclusion covers only this board and these HiGHS settings. H1–H3 were left untested, not rejected.

### Decisions

- Minimizing anchors on 16 × 16 is put on hold. Work continues on 9 × 9 boards (the 44 boards of step 40c (c)), where the LPs are fast and the method can be developed further.

### Open questions

- Does `group_sparse_dual` solve if \(y\) gets a bound as in the strict-slack method (\(|y| \le 10^4\)), the equalities are relaxed slightly, or the strict-slack dual is given as a starting point?
- Why is the 95-anchor LP so much slower than the 96-anchor one? Probably the wrong mass there is nonzero and IPM converges badly, but this is untested.
- A per-LP time limit for ablation, where an anchor stays in the set if the limit is exceeded (conservative).

### Reproducibility

Code and outputs: commit 9565844c103e364b83a0706f1b8c0037b4a9f9a6 ([`anchor_minimal_000146.py`](experiments/anchor_minimal_000146.py), [`group_sparse_diag_000146.py`](experiments/group_sparse_diag_000146.py)). Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Data: Scaled Sudoku Instances commit a8596cc. Base point seeds 0–127 as in the pipeline, no new random seeds. The corpus path is hard-coded in the diagnostic script.

```powershell
$env:PYTHONPATH = ".deps;."
python experiments/anchor_minimal_000146.py C:\stuff\scaled-sudoku-instances --smoke
python experiments/group_sparse_diag_000146.py
```

## 2026-12-03 · Step 46 · Pre-registration: the smallest sufficient anchor set on 9 × 9 boards with an upper and a lower bound

Written before the run. Continues the decision of step 45b (16 × 16 is too slow) and the open questions of step 40c (c). Code: [`lp_anchor_minimal_9x9.py`](experiments/lp_anchor_minimal_9x9.py).

### Hypothesis

- **H1.** Reweighting followed by ablation gives a smaller set than the ablation of step 40c (c) alone: \(U < K_{40}\) on more boards than \(U > K_{40}\) (exact two-sided sign test on the boards that differ, p < 0.05). The direction is reported.
- **H2** (descriptive). The lower bound \(L\), the gap \(U - L\), the number of boards with \(U = L\) (minimum within the 64 anchors proved), the set sizes of part A by round.
- **H3.** Every final set gets a checked exact certificate.

Decision rule: H1 → reweighting and ablation replace plain ablation on 9 × 9 boards; H1 does not hold → plain ablation stays. If \(U = L\) on many boards, the next step studies what the essential anchors have in common; if the gap is large, better lower bounds are sought.

### Method

- **Data:** the 44 boards of step 40c (c) (steps 40 and 40b, lowvar_mid proved with 64 anchors). The preprocessing, the base points and the ordering are computed again as in step 40c (c), and the stored diagnostics must match. The pool \(P\) is the first 64 lowvar_mid anchors.
- **Check:** the uniqueness LP of the model of set \(S\) (HiGHS IPM); \(S\) suffices if the wrong mass is \(\le 10^{-6}\).
- **Part A, reweighting:** the method of step 30a unchanged on the model of \(P\), time limit 3600 s. In round 0 the weights are 1, then \(w_a = 1/(t_a + 10^{-3})\). 6 rounds; it stops earlier only if the LP gives no solution. (In the first smoke test part A stopped already in round 0 because of the rule "the set does not shrink", since round 0 kept all 64 anchors; this rule was removed before the commit.) The set \(S_r\) is the anchors with \(t_a > 10^{-6}\); every \(S_r\) is checked. A is the smallest \(S_r\) that passed (\(P\) if none passed).
- **Part B, ablation:** anchors are removed one by one from A in reverse lowvar_mid order as in step 40c (c). An LP error means "not removed". \(U = \lvert B\rvert\) is the upper bound.
- **Part C, essential anchors:** for every \(a \in P\), \(P \setminus \{a\}\) is checked. If the wrong mass is \(> 10^{-6}\), \(a\) is essential: it is in every sufficient subset of \(P\), because a relaxation with fewer anchors is weaker. An LP error means "unknown", not essential. \(L\) = the number of essential anchors is a lower bound for the smallest sufficient subset of \(P\) (not of all candidates). It is checked that every essential anchor is in set B.
- **End:** B is proved exactly with the function `prove()` of step 40 at size \(\lvert B\rvert\) and checked with the standard-library verifier.
- **Comparison:** \(K_{40}\) is the size of the remaining set of the same board in the file `results/step40/lp_anchor_ablation.json`.
- **Run:** 5 workers, no other heavy jobs at the same time.
- **Smoke test before the commit, outside the sample:** line 1814 of step 34. Part A 6 rounds: 64 → 62 → 44 → 35 → 30 → 27 anchors, all passed the check; ablation reached 11 anchors; 0 essential anchors; the exact proof of the 11-anchor set (rationalization) passed the verifier; 445 s. In the first version (without reweighting) the ablation went from 64 to 24 anchors. The packages were deleted. Output: [`lp_anchor_minimal_9x9_smoke.json`](results/step46/lp_anchor_minimal_9x9_smoke.json).

### Results

None yet.

### Interpretation

None yet. \(L\) is a lower bound only within the pool of 64 anchors.

### Decisions

None yet.

### Open questions

- **Planned:** ablation with random orders; the same method on 16 × 16 boards after the numerical problems of step 45b are solved.

### Reproducibility

Code: commit ceeb7dcf97abed0fba1598304d73f4a3b28fadd9. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds as in steps 40 and 40b, no new randomness. The smoke test uses the file `data.zip` of step 16 (Tdoku, SHA-256 `9be0601c…`).

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_minimal_9x9.py
python experiments/lp_anchor_minimal_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Step 46 · Results: reweighting and ablation give a smaller set, the single-anchor lower bound is mostly zero

Pre-registration: the entry "Step 46 · Pre-registration" of the same day, code in commit ceeb7dc.

### Hypothesis

H1: \(U < K_{40}\) on more boards than \(U > K_{40}\). H2 descriptive: \(L\), \(U - L\), the rounds of part A. H3: every final set gets a checked exact certificate.

### Method

As in the pre-registration. **Deviation and fix:** in the first run 15 boards of step 40 aborted at once because of the reconstruction check ("Stored diagnostics not reproduced"). The reason was the same as in step 40c (c): `prove()` changes the value of `step40.SIZES` in the worker, and the diagnostics of the same worker's next step-40 board were computed with the wrong sizes. The check worked correctly; no board passed wrongly. The fix (commit 9d96b32) restores `SIZES = (64, 96, 128)` at the start of every job; the resume logic reran only these 15 boards. The 29 results of the first run were left unchanged. 5 workers, no other heavy jobs at the same time.

### Results

[Results](results/step46/lp_anchor_minimal_9x9.json) · [Progress](results/step46/lp_anchor_minimal_9x9_progress.log)

- **Sample:** 44/44 boards, 0 errors, 0 check-LP errors.
- **H1 was confirmed:** \(U < K_{40}\) on 31 boards, \(U > K_{40}\) on 1 board (line 42055: 21 vs 20), equal on 12 boards; p = \(1.5 \cdot 10^{-8}\). Median \(U\) = 38.5 (range 8–56), median \(K_{40}\) 44.5. Median difference \(K_{40} - U\) 4.5, largest 29 (line 36300: 14 vs 43).
- **H3 was confirmed:** all 44 final sets got an exact certificate (13 by rationalization, 31 by the strict-slack method), and all 44 packages passed the standard-library verifier run separately (`python -I -S`).
- **Part A:**

  | Round | 0 | 1 | 2 | 3 | 4 | 5 |
  |---|---:|---:|---:|---:|---:|---:|
  | Boards | 39 | 39 | 39 | 38 | 38 | 38 |
  | Median set | 64 | 61 | 55 | 50.5 | 45 | 44.5 |

  All sets found passed the check. On five boards HiGHS gave the status "Infeasible" already in round 0 (lines 21807, 26719, 28545, 30212, 47461), and A stayed 64 there; on line 39918 this happened in round 3. Median of part A 46.5. No \(t_a\) outside the 64 anchors was nonzero.
- **H2, lower bound:** \(L > 0\) on 20 boards, \(L = 0\) on 24 boards; median 0, largest 35 (line 26719, \(U\) = 54). Median gap \(U - L\) 26.5, smallest 8 (line 3890: \(U = 8\), \(L = 0\)). \(U = L\) on no board. All essential anchors were in set B (0 contradictions).
- **Times:** median per board 692 s, 11.3 worker hours in total; medians of parts A, B and C 109 s, 109 s and 447 s. Median reweighting LP 14 s, longest 950 s.

### Interpretation

- **Reweighting before ablation clearly helps.** The result of ablation depends on the starting set: from a smaller and "sparser" starting set the same reverse-order ablation reaches a smaller final set. The largest gain is on easy boards (14 vs 43, 20 vs 42, 8 vs 23); on harder boards, where A stays close to 64, the result is mostly the same.
- **The lower bound from removing single anchors is weak.** On half of the boards every anchor of the 64 can be replaced by some other one, so \(L = 0\). This does not mean that few anchors suffice, but that replaceability comes in groups: for example two anchors that replace each other, one of which must be present (the user's example A, B, C). A stronger lower bound needs group information.
- **The HiGHS "Infeasible" in the sparse dual problem** also occurred on 9 × 9 boards, and exactly on the harder boards (large \(L\)). Step 45b showed that such a problem is feasible, so this is a numerical failure.
- **Scope:** one ordering (lowvar_mid), the pool of 64 anchors, one ablation order. \(U\) is still an upper bound and \(L\) holds only within the pool of 64 anchors.

### Decisions

- By the pre-registered rule: H1 → reweighting and ablation replace plain ablation as the anchor-minimizing method on 9 × 9 boards.
- The gap is large (median 26.5), so better lower bounds are sought. The user's proposal: study groups of anchors and replaceability.

### Open questions

- **Planned:** a lower bound from LPs already solved. Because of monotonicity every failed check (set F does not suffice) gives the rule "a sufficient set contains at least one anchor outside F"; the covering problem of these rules gives a lower bound without new LPs. Solving it exactly as an integer problem needs prior agreement with the collaborator.
- **Planned:** replacement groups: for every \(a \in B\) and every \(x \notin B\), a check of \(B - \{a\} + \{x\}\), starting with the boards with a short B (lines 3890, 17497, 20541).
- Why does HiGHS give "Infeasible" in the sparse dual problem, and does a bound on \(\lvert y\rvert\) or a strict-slack starting point help?

### Reproducibility

Code: commit ceeb7dcf97abed0fba1598304d73f4a3b28fadd9 (pre-registration), fix 9d96b32ba177891b409e62353dca1ce78ab3044d, results 86e2bf7db1eacac89b72035ed84585e7b0ccd0a0. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds as in steps 40 and 40b. Packages: `certificates/forum_sample/step46/`, outside Git.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_minimal_9x9.py
python -I -S verifier/verify_adaptive_certificate.py certificates/forum_sample/step46/<pakett>_certificate.json
```

## 2026-12-03 · Step 47 · Pre-registration: a lower bound from disjoint replacement groups

Written before the run. Continues the open question of step 46 and the user's proposal to study groups of anchors. Code: [`lp_anchor_groups_9x9.py`](experiments/lp_anchor_groups_9x9.py).

### Hypothesis

**Pre-analysis without new LPs.** The covering rules obtained from the failed checks of step 46 give a lower bound of exactly \(L + 1\) on all 44 boards. A small failed set F only says that a sufficient set has some anchor outside F, and almost every anchor is outside F. A strong rule comes from a large failed set \(P \setminus G\) with a small group G: then every sufficient set must contain at least one anchor of G (the user's example: A and B replace each other, neither is essential, but one of them is needed). Disjoint such groups give a lower bound without an integer problem: \(\lvert S\rvert \ge\) the number of groups.

- **H1.** The median of \(LB - L\) is at least 5.
- **H2.** The median gap \(U - LB\) is at most 13 (half of the step 46 median 26.5).
- **H3.** On every board every group meets the set B of step 46 (0 contradictions).
- Descriptive: \(LB\), \(U - LB\), the boards with \(LB = U\) (minimum within the pool \(P\) shown numerically), the group sizes, whether the anchors of a group are in the same cell, row, column or box, the number of LPs and the times, the checks in the unclear band \((10^{-6}, 10^{-4}]\).

Decision rule: H1 and H2 → group removal is the lower-bound method of the anchor minimization and the next step studies the structure of the groups; H1 without H2 → the lower bound needs another idea; H1 does not hold → replacement groups are not the reason for the weak lower bound.

### Method

- **Data:** the 44 boards of step 46; the pool \(P\) (64 lowvar_mid anchors) is built again as in step 46 and the stored diagnostics must match. The set B of step 46 must be within \(P\).
- **Check:** as in step 46. Monotonicity: if \(S \subseteq T\) and \(S\) suffices, then \(T\) suffices too. A set **fails** only if the wrong mass is \(> 10^{-4}\) (a margin against numerical noise); a wrong mass in \((10^{-6}, 10^{-4}]\) or an LP error means "failure not shown" and is recorded. A group is recorded only on the basis of a shown failure.
- **Groups:** first the essential anchors of step 46 as single groups (if the wrong mass there was \(\le 10^{-4}\), it is checked again). R is the remaining anchors in reverse lowvar_mid order. Repeatedly: (1) if \(P \setminus R\) does not fail, stop; (2) by binary search the shortest prefix \(\{r_1, \dots, r_k\}\) whose removal fails; (3) shrinking: every member of the prefix except \(r_k\) is left out if the removal still fails without it; (4) group G is recorded, \(R \leftarrow R \setminus G\). \(LB\) = the number of groups.
- **Numerical and certified lower bound** (the collaborator's clarification): \(LB\) is numerical, because it rests on the result of the LP solver and a conservative threshold. A certified lower bound needs an exact witness for every group: a rational point of the model of \(P \setminus G\) with \(Ax = b\), \(x \ge 0\) and positive wrong mass. This is done afterwards from the stored groups in step 47b. Every removal is made from the whole pool \(P\), not from an already reduced set; necessity with respect to all candidates is not checked.
- **Run:** 5 workers, no other heavy jobs at the same time.
- **Smoke test before the commit, outside the sample:** line 1814 of step 34 (the smoke-test board of step 46). 4 groups of size 5, 6, 10 and 12 anchors, \(LB = 4\) (\(L = 0\), \(U = 11\)); no group stayed within one cell, row, column or box; wrong mass of the failures 37–40; 141 LPs, 605 s. A second smoke test tried an exact witness by rationalizing the LP point (denominators up to 100,000): it succeeded for no group, because the vertex that maximizes the wrong mass is complex (about 3,900 distinct nonzero values). This part was removed before the commit and moved to step 47b.

### Results

None yet.

### Interpretation

None yet. \(LB\) holds only within the pool \(P\), and the failures are numerical (there is no exact proof of insufficiency).

### Decisions

None yet.

### Open questions

- **Planned (47b):** a certified lower bound. For every stored group a point further inside (for example a convex combination of the vertex and random vertices), rationalization and an exact repair of the residual as for the dual in the function `exact_certificate`.
- **Planned (the collaborator's question):** does the covariance of random optima of the base LP predict groups of replaceable anchors, if the groups do not stay within the same cell, row, column or box?

### Reproducibility

Code: commit 630731d38a6db0926691c0681518ddde54eedca4. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds as in steps 40 and 40b, no new randomness.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_groups_9x9.py
python experiments/lp_anchor_groups_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Step 47 · Results: replacement groups raise the lower bound, but the gap stays large

Pre-registration: the same day's entry "Step 47 · Pre-registration", code in commit 630731d.

### Hypothesis

H1: the median of \(LB - L\) is at least 5. H2: the median of \(U - LB\) is at most 13. H3: every group meets the step 46 set B.

### Method

As pre-registered, no deviations. 5 workers, no other heavy jobs at the same time.

### Results

[Results](results/step47/lp_anchor_groups_9x9.json) · [Progress](results/step47/lp_anchor_groups_9x9_progress.log)

- **Sample:** 44/44 boards, 0 errors, 0 check-LP errors, 0 checks in the unclear band. The smallest wrong mass of a failed removal was 11.5, so all failures are far from the threshold \(10^{-4}\).
- **H1 confirmed:** median \(LB - L\) 8 (range 2–19), at least 5 on 34 boards. Median \(LB\) 10 (range 2–44), step 46 median \(L\) 0.
- **H2 not confirmed:** median \(U - LB\) 19 (range 5–40; in step 46 median \(U - L\) 26.5), at most 13 on 15 boards. \(LB = U\) on no board; smallest gap 5 (lines 3890: 3 vs 8, 1216: 20 vs 25, 17497: 4 vs 9). Median \(LB / U\) 0.31.
- **H3 confirmed:** 0 contradictions, every group meets B.
- **Groups:** 566 in total, of which 186 single groups (the step 46 essential anchors) and 380 groups with several members. Median size of the multi-member groups 4:

  | Size | 2 | 3 | 4 | 5 | 6 | 7 | 8–10 | 11–22 |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | Groups | 99 | 71 | 45 | 43 | 37 | 18 | 28 | 39 |

  Only 36 of the 380 multi-member groups are all in the same cell (3), row (18), column (15) or box (15) (a group can be in several counts).
- **Cost:** LPs per board median 151.5 (range 69–249); board time median 1306 s, longest 3746 s, 17.1 worker-hours in total.

### Interpretation

- **Replacement groups are the main reason for the weak lower bound.** Removing single anchors does not see groups whose members replace each other; removing groups raises the median lower bound from 0 to 10.
- **The gap stays large.** Disjoint groups give a third of \(U\) at the median. It is not known whether the gap comes from a weak lower bound (the disjointness requirement, one search order) or from a too large upper bound (the ablation is not minimal). Both need to be checked separately.
- **The groups are mostly not geometric.** Over 90 % of the multi-member groups are not in the same cell, row, column or box, so a simple rule "one anchor from each row/box" does not describe the replaceability.
- **Scope:** \(LB\) holds only within the 64-anchor pool \(P\) and is numerical (there is no exact proof of insufficiency).

### Decisions

- By the pre-registered rule: H1 without H2 → the lower bound needs another idea. Group removal stays part of the lower bound, but counting disjoint groups alone does not close the gap.
- The choice of the next step is discussed with the user and the collaborator; no new experiment has been started.

### Open questions

- **Planned:** overlapping groups from several search orders, combined with a fractional covering LP (\(\min \sum x_a\), \(\sum_{a \in G} x_a \ge 1\), \(0 \le x \le 1\)); this is a valid lower bound and an ordinary LP. An exact integer covering needs prior agreement with the collaborator.
- **Planned (47b):** an exact proof of the failures: an exact fractional point in the model of \(P \setminus G\) with positive wrong mass (rationalizing a more interior point and repairing the residual exactly).
- Can the upper bound be reduced, for example with ablation in another order or using the groups?
- Does the covariance of random base-LP optima predict replacement groups (the collaborator's proposal)?

### Reproducibility

Code: commit 630731d38a6db0926691c0681518ddde54eedca4 (pre-registration), results 3de496a05a9e54b8a9e2b7869908e3fa4fa4f0a3. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds as in steps 40 and 40b, no new randomness.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_anchor_groups_9x9.py
```

## 2026-12-03 · Step 48 · Pre-registration: what do the replacement groups have in common (exploratory analysis)

Written before the run. The collaborator's proposal after step 47: finding the groups took a median of 152 SA-2 LPs and 22 minutes per board, so it is not a selection method. The results of steps 46 and 47 are treated as training data: do the members of a group share properties that can be read from cheap base-model data? Code: [`lp_group_structure_9x9.py`](experiments/lp_group_structure_9x9.py).

### Hypothesis

Exploratory analysis, no confirmatory hypotheses. Questions (the collaborator's table):

| Property | Question | Features |
|---|---|---|
| Covariance | Are the members of a group more strongly related than random candidates? | `cov_mean`, `abs_corr_mean` |
| Sign of the correlation | Does replaceability go with positive or negative correlation? | `corr_mean`, `neg_corr_share` |
| Variance | Do the members of a group have similar stability? | `var_spread`, `var_mean` |
| LP maximum | Do the members of a group have similar maximum values? | `lpmax_spread`, `lpmax_mean` |
| Relation graph | Are the members of a group related indirectly, through other candidates? | `graph_distance`, `adjacent_share`, `relation_share` |
| Control sample | Do the properties distinguish real groups from random groups of the same size on the same board? | N1, N2 |

Also location: `mu_mean`. **Candidate signal:** a feature with p < 0.05/24 under both N1 and N2 and in the same direction. Candidate signals are hypotheses for a new pre-registered step on fresh boards; no signal → these groups are not described by cheap base-model features.

### Method

- **Data:** the 44 boards and the groups of step 47 (380 multi-member groups, 186 single groups). On each board the step 40 preprocessing, the 128 base-model points (Gaussian objectives, seeds 0–127) and the orderings are rebuilt; the stored diagnostics must match and every stored group label must match its rank in the rebuilt pool \(P\). No SA-2 LPs are solved.
- **Anchor data in \(P\):** mean \(\mu_a\), variance \(C_{aa}\) over the 128 points, base-model LP maximum \(\max x_a\) (one HiGHS IPM LP per anchor).
- **Pair data:** covariance \(C_{ab}\) and correlation \(R_{ab}\) over the 128 points; distance in the candidate graph (all open candidates, two candidates are neighbours if they are together in one base-model group equation: the same cell or the same digit in the same row, column or box); exact affine relation (\(x_a - x_b\) or \(x_a + x_b\) is constant on the base equations, the classes of step 40c).
- **Group features** (over the pairs or members within the group): `cov_mean`, `corr_mean`, `abs_corr_mean`, `neg_corr_share`; `var_spread` = standard deviation of \(\log_{10}(C_{aa} + 10^{-12})\); `lpmax_spread`; `graph_distance` (mean distance), `adjacent_share`, `relation_share`; `var_mean`, `lpmax_mean`, `mu_mean`.
- **Control samples** (for each real group the same board, the same size, 1000 random sets, seed `default_rng([48, line])`): N1 – random subsets of \(P\); N2 – random subsets between the smallest and the largest rank of the group. The step 47 search takes groups from prefixes of the reverse order, so the members of a group are close in the lowvar_mid order, i.e. in variance; N2 removes this artefact. Groups whose rank window has no other subsets are left out of N2 and counted.
- **Statistic:** for each group and feature the mid-rank percentile of the real value among the null sample; per board the mean of the percentiles; over the 44 boards a two-sided Wilcoxon signed-rank test (board mean − 0.5). 12 features × 2 null samples = 24 tests. Descriptively also the median of the group percentiles, the share below 0.05 and above 0.95, the distribution of pairwise graph distances in real groups and in N1, and the percentile of \(C_{aa}\), the LP maximum and \(\mu_a\) of the single groups (the essential anchors of step 46) among the 64 anchors.
- **Run:** 5 workers, a light job (about 5 s per board).
- **Smoke test before the commit, outside the sample:** line 1814 of step 34 with the 4 groups of the step 47 smoke test (sizes 5, 12, 10, 6), 5.3 s. Two things appeared. (1) The `var_spread` percentile was 0.015 under N1 but 0.68 under N2: the similar variance comes from the search order, not from the group; this is why a signal must hold under both null samples. (2) The base-model LP maximum of all 64 anchors was 1 (range 1.0–1.0), so the LP maximum features distinguish nothing there. The features stay in as registered; if this repeats, the answer to the question "LP maximum" is negative at the base-model level.

### Results

None yet.

### Interpretation

None yet. Exploratory analysis: no result is confirmatory and candidate signals must be checked on fresh boards.

### Decisions

None yet.

### Open questions

- **Planned (47b):** an exact proof of the failures.
- **Planned:** overlapping groups from several search orders and the fractional covering LP.

### Reproducibility

Code: commit f47c67db1eefa30e453c32de0201ce261adb45d7. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Base point seeds as in step 40 (0–127, tie seed 1000); control sample seed `default_rng([48, line])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_structure_9x9.py
python experiments/lp_group_structure_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Step 48 · Results: weak but consistent signals – higher absolute correlation and shorter graph distance

Pre-registration: the same day's entry "Step 48 · Pre-registration", code in commit f47c67d.

### Hypothesis

Exploratory analysis; a candidate signal is a feature with p < 0.05/24 under both N1 and N2 and in the same direction.

### Method

As pre-registered, no deviations. 44 boards, 5 workers, 313 s in total (board median 7.1 s).

### Results

[Results](results/step48/lp_group_structure_9x9.json)

- **Sample:** 44/44 boards, 0 errors; 380 multi-member groups (306 in N2, 74 groups had no other subsets in their rank window), 186 single groups.
- **Candidate signals:** `abs_corr_mean` and `graph_distance`.

  | Feature | Null sample | Median of board means | Boards > 0.5 | p | Groups < 0.05 / > 0.95 |
  |---|---|---:|---:|---:|---|
  | `abs_corr_mean` | N1 | 0.618 | 38 | \(3.6 \cdot 10^{-9}\) | 3.9 % / 19.2 % |
  | `abs_corr_mean` | N2 | 0.576 | 33 | \(4.3 \cdot 10^{-5}\) | 5.2 % / 7.8 % |
  | `graph_distance` | N1 | 0.411 | 10 | \(6.8 \cdot 10^{-6}\) | 6.8 % / 2.6 % |
  | `graph_distance` | N2 | 0.422 | 8 | \(5.9 \cdot 10^{-6}\) | 8.2 % / 1.6 % |

  The median `abs_corr_mean` of the real groups is 0.13 and the median `graph_distance` 2.82. Distribution of pairwise graph distances (1/2/3/4/5): in real groups 6.3 %/26.5 %/48.1 %/19.1 %/0.1 %, in N1 5.7 %/24.2 %/49.2 %/20.7 %/0.2 %.
- **Under one null sample only:** `relation_share` N1 p = \(1.8 \cdot 10^{-7}\), N2 p = 0.0033; `corr_mean` N2 p = 0.00094, N1 p = 0.021; `cov_mean` N2 p = 0.0012, N1 p = 0.026. Sign: `neg_corr_share` p = 0.49 (N1) and 0.37 (N2).
- **Opposite directions under N1 and N2 (order artefact):** `var_spread` median of board means 0.055 under N1, 0.79 under N2; `var_mean` 0.61 and 0.30; `mu_mean` 0.55 (p = 0.0016) and 0.47 (p = 0.0091).
- **LP maximum:** the base-model LP maximum of all 64 anchors on all 44 boards is 1 (smallest \(1 - 9 \cdot 10^{-16}\)); the `lpmax_spread` and `lpmax_mean` percentile is 0.5, the N2 p = 0.021 comes from rounding noise.
- **Single groups:** percentile of the essential anchors among the 64 anchors: \(C_{aa}\) median 0.43, \(\mu_a\) 0.51, LP maximum 0.5.
- **Exact relations:** within \(P\) there is a median of 4 pairs with an exact affine relation per board.

### Interpretation

- **The members of a group are slightly more strongly related and slightly closer in the graph than random anchors.** Both signals also hold under the order-matched null sample N2. The effect is small, however: the median absolute correlation of the real groups is 0.13 and the distribution of graph distances differs from random by a few percentage points. These features alone do not recognize the groups.
- **The sign of the correlation does not differ.** Replaceability does not go systematically with positive or negative correlation; the signal is in the absolute value.
- **Variance and mean are search artefacts.** Under N1 the groups look like they have similar stability, under N2 they are actually more spread within the window. This confirms that N2 was needed.
- **The LP maximum is not informative in the base model:** every anchor of the lowvar_mid pool reaches the value 1 in the base model. A meaningful maximum would only be in the SA-2 model.
- **Scope:** an exploratory analysis on 44 boards where the groups were found with one search order. The candidate signals are hypotheses, not results.

### Decisions

- By the pre-registration: `abs_corr_mean` and `graph_distance` are hypotheses for a new step on fresh boards. The effect size is small, so they are probably not suitable as a selection method on their own.
- The base-model LP maximum is set aside.

### Open questions

- **User's proposal:** the Mahalanobis distance. Pairwise correlation does not account for two anchors being related through third ones; a partial correlation or Mahalanobis distance based on the precision matrix (the inverse of the covariance) would measure the direct relation. Problem: the base points lie in the affine subspace \(A x = 1\) and there are 128 points, so the covariance is singular; a pseudo-inverse within the subspace or shrinkage (e.g. Ledoit–Wolf) is needed.
- **Planned (47b):** an exact proof of the failures.
- **Planned:** overlapping groups from several search orders and the fractional covering LP.
- Do the dual or primal data of the SA-2 model (not the base model) distinguish the groups better?

### Reproducibility

Code: commit f47c67db1eefa30e453c32de0201ce261adb45d7 (pre-registration), results c3cd2a3d4dc127d8e49fcf0147c8cbab9de4c2b3. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds: base points 0–127, tie seed 1000, control sample `default_rng([48, line])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_structure_9x9.py
```

## 2026-12-03 · Step 48b · Pre-registration: partial correlation, Mahalanobis distance and the joint structure of a group (exploratory analysis)

Written before the run. Continues step 48 (reference: "Step 48 · Results") at the proposal of the user and the collaborator. Code: [`lp_group_joint_9x9.py`](experiments/lp_group_joint_9x9.py).

### Hypothesis

Exploratory analysis, no confirmatory hypotheses. Questions:

| Method | What we study | Feature |
|---|---|---|
| Absolute Pearson correlation | the general pairwise dependence of candidates (the step 48 reference) | `abs_corr_mean` |
| Regularized partial correlation | the linear relation after accounting for the influence of the other candidates | `partial_pool_abs_mean`, `partial_all_abs_mean` |
| Mahalanobis distance | the similarity of candidates in a multivariate feature space | `mahalanobis_mean` |
| The group as a whole | eigenvalues, effective dimension, variance of the sum, an (almost) constant linear combination | `eig_min_ratio`, `exact_dim`, `near_min_ratio`, `eff_dim_ratio`, `sum_var_ratio` |

The Mahalanobis distance and the partial correlation both use the inverse covariance, but they are not the same thing; the partial correlation is not read as a causal relation. The collaborator's specific question: after regularization, is the signal of the group members stronger than that of the absolute correlation of step 48 (median 0.13)? Partial correlations are generally smaller, so percentiles relative to the null sample are compared, not the raw values. **Candidate signal:** p < 0.05/18 under both N1 and N2 and in the same direction.

### Method

- **Data, pool, groups, base points, null samples N1 and N2 and the statistic** as in step 48 (the stored diagnostics and group labels must match); 1000 random sets per group, seed `default_rng([4802, line])`. 380 multi-member groups; single groups are not analysed.
- **Partial correlation:** Ledoit–Wolf shrinkage of the correlation matrix of the standardized base points (target the identity matrix), inverse, \(-P_{ab}/\sqrt{P_{aa}P_{bb}}\). Two variants: the 64 anchors of the pool \(P\) and all open candidates of the board. The base points lie in the subspace \(A x = 1\) and there are 128 of them, so the sample covariance is singular; the shrinkage makes it invertible. Own implementation (sklearn is not a project dependency); checked against sklearn 1.9.0 `ledoit_wolf` on random data: largest difference \(5 \cdot 10^{-16}\).
- **Mahalanobis distance** between pairs of members in a feature space (\(\mu_a\), \(\log_{10}\) variance, share of points \(\le 10^{-6}\), maximum over the points, degree in the candidate graph, number of open candidates in its cell); covariance of the features over all open candidates, pseudo-inverse.
- **The group as a whole** (the group's 128 × s block of points): `eig_min_ratio` = smallest eigenvalue / trace; `exact_dim` = the number of linear combinations of the members that are exactly constant on the base equations (s minus the rank of the members' exact null-space rows, the step 40c algebra); `near_min_ratio` = the smallest eigenvalue after the exact ones (the (`exact_dim` + 1)-th smallest) / trace, i.e. an almost but not structurally constant combination; `eff_dim_ratio` = participation ratio \((\sum\lambda)^2/\sum\lambda^2\) divided by s; `sum_var_ratio` = variance of the sum of the members / sum of the variances (< 1: the members compensate each other).
- **Descriptive:** medians of the real values, the share of groups with `exact_dim` > 0 (and the mean share of the N1 sets), the medians of the shrinkage factors, the weights of the most stable non-structural combination of some groups.
- **Run:** 5 workers, a light job.
- **Smoke test before the commit, outside the sample:** line 1814 of step 34 with the 4 groups of the step 47 smoke test, 4.4 s. Shrinkage factor 0.29 (\(P\)) and 0.31 (all candidates). One group (12 members) had `exact_dim` = 1 and its smallest eigenvalue was \(3 \cdot 10^{-17}\) relative to the trace, so the exact algebra agrees with the points; the other groups had `exact_dim` = 0.

### Results

None yet.

### Interpretation

None yet. Exploratory analysis; candidate signals must be checked on fresh boards.

### Decisions

None yet.

### Open questions

- **Planned (47b):** an exact proof of the failures.
- **Planned:** overlapping groups from several search orders and the fractional covering LP.

### Reproducibility

Code: commit f1257c16940bb06b8c78b9c9e5c4328345ead69a. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds: base points 0–127, tie seed 1000, control sample `default_rng([4802, line])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_joint_9x9.py
python experiments/lp_group_joint_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Step 48b · Results: partial correlation gives a slightly stronger signal, the stable combination is, when present, exact

Pre-registration: the same day's entry "Step 48b · Pre-registration", code in commit f1257c1.

### Hypothesis

Exploratory analysis; a candidate signal is a feature with p < 0.05/18 under both N1 and N2 and in the same direction.

### Method

As pre-registered, no deviations. 44 boards, 5 workers, 55 s in total (board median 5.6 s).

### Results

[Results](results/step48/lp_group_joint_9x9.json)

- **Sample:** 44/44 boards, 0 errors, 380 multi-member groups (306 in N2). Median shrinkage factor 0.29 (\(P\)) and 0.28 (all candidates).
- **Candidate signals:** `abs_corr_mean`, `partial_pool_abs_mean`, `partial_all_abs_mean`, `eig_min_ratio`.

  | Feature | Real median | N1: median of board means / p | N2: median of board means / p | Groups > 0.95 (N1 / N2) |
  |---|---:|---|---|---|
  | `abs_corr_mean` | 0.130 | 0.622 / \(2.5 \cdot 10^{-9}\) | 0.579 / \(2.6 \cdot 10^{-5}\) | 18.9 % / 7.2 % |
  | `partial_pool_abs_mean` | 0.055 | 0.640 / \(2.5 \cdot 10^{-8}\) | 0.594 / \(3.6 \cdot 10^{-7}\) | 18.4 % / 15.4 % |
  | `partial_all_abs_mean` | 0.024 | 0.612 / \(3.7 \cdot 10^{-8}\) | 0.610 / \(1.7 \cdot 10^{-9}\) | 12.9 % / 13.1 % |
  | `eig_min_ratio` | 0.143 | 0.439 / 0.0025 | 0.436 / 0.0001 | 10.0 % / 3.9 % |

- **Under one null sample only:** `exact_dim` N1 p = \(5.1 \cdot 10^{-7}\), N2 p = 0.0041; `mahalanobis_mean` N1 0.425, p = \(6.4 \cdot 10^{-6}\), N2 p = 0.053; `eff_dim_ratio` N2 0.402, p = \(1.2 \cdot 10^{-6}\), N1 p = 0.0079; `sum_var_ratio` N2 p = 0.00092, N1 p = 0.019. No difference: `near_min_ratio` (N1 p = 0.68, N2 p = 0.016).
- **Exactly constant combinations:** `exact_dim` > 0 in 14.0 % of the real groups (53 groups, median size 8), in the N1 sets 4.3 % on average. In groups with `exact_dim` = 0 the median N1 percentile of `eig_min_ratio` is 0.569.
- **Medians of the real values:** `mahalanobis_mean` 3.04, `eff_dim_ratio` 0.91, `sum_var_ratio` 1.005, `near_min_ratio` 0.158.

### Interpretation

- **The regularized partial correlation gives a slightly stronger and less order-dependent signal than the Pearson correlation.** The raw values are smaller (median 0.055 and 0.024 vs 0.13), but relative to random groups the partial correlation is more clearly higher under N2: median group percentile 0.66 and 0.63 vs 0.58, above 0.95 in 13–15 % vs 7 % of the groups. The difference is moderate, not qualitative.
- **The collaborator's question about a stable linear combination:** yes, but it is exact, not approximate. An exactly constant combination following from the base equations occurs about three times more often in real groups than in random ones (14 % vs 4.3 %), and this is what gives the `eig_min_ratio` signal; in groups without an exact combination the smallest eigenvalue is not smaller than random, and no approximate, non-structural stable combination (`near_min_ratio`) was found. Under N2 `exact_dim` stays narrowly above the threshold (p = 0.0041), so it is not a candidate signal in the pre-registered sense.
- **The Mahalanobis distance in the feature space** distinguishes only under N1, so it is largely a search-order artefact (the features include the variance).
- **The joint structure of a group:** under N2 the groups have a smaller effective dimension and a larger variance of the sum than random sets within the window, but not sufficiently under N1; the members tend to move together, not to compensate each other.
- **Scope:** exploratory analysis, 44 boards, groups from one search order; all signals are hypotheses.

### Decisions

- New hypotheses for fresh boards: the partial correlation (especially from the shrunk precision matrix of all candidates) and the presence of exactly constant combinations in a group.
- All signals are weak to moderate: none of them identifies the groups alone. If the goal is to choose a whole group at once, the features probably need to be combined, or the SA-2 model's own (for example dual) information used.

### Open questions

- Are the exactly constant combinations (row vectors of the base equations supported on the group) the cause of the replaceability? Check: whether the groups with `exact_dim` > 0 are those whose members lie in the same group equation or near it.
- Does a combination of features (partial correlation + graph distance + exact combination) predict the groups better than each feature separately? This needs a pre-registered model and fresh boards.
- **Planned (47b):** an exact proof of the failures.
- **Planned:** overlapping groups from several search orders and the fractional covering LP.

### Reproducibility

Code: commit f1257c16940bb06b8c78b9c9e5c4328345ead69a (pre-registration), results d203078dedf4eb4f0ae59c09c401c437626386bd. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds: base points 0–127, tie seed 1000, control sample `default_rng([4802, line])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_joint_9x9.py
```

## 2026-12-03 · Step 48c · Pre-registration: where do the exactly constant combinations of the groups come from (exploratory analysis)

Written before the run. Continues step 48b (reference: "Step 48b · Results"): 14 % of the groups contain a combination that is exactly constant on the base equations, 4.3 % of random sets. The user's consent: "Jah, kontrolli". Code: [`lp_group_exact_9x9.py`](experiments/lp_group_exact_9x9.py).

### Hypothesis

Exploratory analysis. Question: are these combinations local – a whole base-model group equation (all open candidates of one cell or of one digit in a row, column or box) inside the group, or an exact pair relation \(x_a \pm x_b\) = const (step 40c) – or derived from several equations? A clear answer "mostly explained" would give a mechanism to check on fresh boards.

### Method

- **Data, pool, groups and base model** as in steps 48 and 48b (the diagnostics and group labels must match); 380 multi-member groups.
- **Per group:** `exact_dim` as in step 48b; `full` = base equations whose open candidates are all in the group; `pairs` = exact pair relations in the group (the same step 40c class, sum or difference); `local_dim` = the rank of the indicator vectors of the full equations and the pair vectors (\(e_a + e_b\) or \(e_a - e_b\)) in the group's coordinates. These are exactly constant combinations, so `local_dim` ≤ `exact_dim` (checked; a violation is an error).
- **Class** for groups with `exact_dim` > 0: "explained" (`local_dim` = `exact_dim`), "partly" (0 < `local_dim` < `exact_dim`), "derived" (`local_dim` = 0).
- **Comparison:** N1 and N2 as in step 48, 1000 random sets per group, seed `default_rng([4803, line])`; shares: `exact_dim` > 0, contains a full equation, contains an exact pair relation. Per board the real share minus the mean null share, a two-sided Wilcoxon test over the boards (descriptive). Also the sizes and kinds (cell or unit digit) of the full equations and how many groups are exactly one full equation.
- **Run:** 5 workers, a light job.
- **Smoke test before the commit, outside the sample:** line 1814 of step 34 with the 4 groups of the step 47 smoke test, 2.9 s. The only group with an exact combination (12 members, `exact_dim` = 1) is "explained" by one exact pair relation; there were no full equations in the groups.

### Results

None yet.

### Interpretation

None yet.

### Decisions

None yet.

### Open questions

- **Planned (47b):** an exact proof of the failures.
- **Planned:** overlapping groups from several search orders and the fractional covering LP.

### Reproducibility

Code: commit e91474e50cd2a26824a49b56b3475401e547684c. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds: base points 0–127, tie seed 1000, control sample `default_rng([4803, line])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_exact_9x9.py
python experiments/lp_group_exact_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Step 48c · Results: the exact combinations are almost always exact pair relations and their frequency comes largely from the ordering

Pre-registration: the same day's entry "Step 48c · Pre-registration", code in commit e91474e.

### Hypothesis

Exploratory analysis: are the exactly constant combinations of the groups local (a full equation or an exact pair relation) or derived?

### Method

As pre-registered, no deviations. 44 boards, 5 workers, 44 s in total (board median 4.5 s).

### Results

[Results](results/step48/lp_group_exact_9x9.json)

- **Sample:** 44/44 boards, 0 errors, 380 multi-member groups; 53 of them with `exact_dim` > 0 (`exact_dim` 1: 35, 2: 13, 3: 3, 4: 1, 5: 1). The check `local_dim` ≤ `exact_dim` gave no violations.
- **Classes:** "explained" 52, "partly" 1, "derived" 0. 40 groups contain only exact pair relations (median 1 pair per group), 13 groups also a full equation.
- **Full equations:** 23, of which 22 unit-digit equations with two candidates (these are also sum relations \(x_a + x_b = 1\)) and 1 cell equation with three candidates. No group is exactly one full equation.
- **Comparison with the null samples:**

  | Share | Real | N1 | p (N1) | Real (N2 groups) | N2 | p (N2) |
  |---|---:|---:|---:|---:|---:|---:|
  | `exact_dim` > 0 | 13.9 % | 4.3 % | \(4.8 \cdot 10^{-7}\) | 16.0 % | 13.2 % | 0.012 |
  | exact pair relation | 13.9 % | 3.8 % | \(1.8 \cdot 10^{-7}\) | 16.0 % | 13.0 % | 0.0099 |
  | full equation | 3.4 % | 2.4 % | 0.36 | 4.2 % | 8.1 % | 0.00097 |

  Boards where the real share is higher / lower: `exact_dim` N1 34/9, N2 26/15; pair relation N1 34/7, N2 26/14; full equation N1 11/31, N2 8/30.

### Interpretation

- **The exact combinations are local:** almost all are explained by exact pair relations \(x_a \pm x_b\) = const; no combinations derived through several equations were found. Full equations are rare and almost all of them are pair relations themselves.
- **The frequency comes largely from the ordering.** A pair with an exact relation has the same variance (\(C_{aa} = C_{bb}\), step 40c), so lowvar_mid places them next to each other and the reverse-order search of step 47 takes them into the same prefix. Under the order-matched N2 the excess of pair relations stays small (16.0 % vs 13.0 %, p = 0.0099), and full equations are even rarer in the groups than in random sets within the window.
- **So the exact combinations are probably not the main reason for the replaceability.** They explain 14 % of the groups, and a large part of even that is a side effect of the search. The remaining 86 % of the groups contain no exact relation at the base-model level; their replaceability comes from the structure of the SA-2 model itself.
- **Scope:** exploratory analysis, 44 boards, groups from one search order.

### Decisions

- The step 48b hypothesis "exact combinations in a group" is set aside from the fresh-board check, because it is largely an ordering artefact. The partial correlation (step 48b) and the graph distance (step 48) remain hypotheses.
- Summary of steps 48–48c: cheap base-model features distinguish replacement groups from random ones consistently but weakly. A group selection method probably needs the SA-2 model's own information.

### Open questions

- Does the information of the SA-2 model (e.g. the dual variables on the anchor rows in the uniqueness LP of the pool \(P\)) distinguish the groups more strongly than the base-model features?
- Are the groups stable if the search is done in another order (step 47 used one)? This is also a prerequisite for overlapping groups.
- **Planned (47b):** an exact proof of the failures.
- **Planned:** overlapping groups from several search orders and the fractional covering LP.

### Reproducibility

Code: commit e91474e50cd2a26824a49b56b3475401e547684c (pre-registration), results db974f3f1d2ecfb7cc4d349b599083c7bc12d468. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds: base points 0–127, tie seed 1000, control sample `default_rng([4803, line])`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_exact_9x9.py
```

## 2026-12-03 · Step 49 · Search-order smoke test and ending the anchor-minimum direction

Contains the step 49 smoke test (the main run was not done), a correction to the interpretation of step 48c and a summary of steps 46–48c with the decision to end this direction. Code: [`lp_group_orders_9x9.py`](experiments/lp_group_orders_9x9.py).

### Hypothesis

The collaborator's question after step 48c: are the step 47 groups a property of the board or a result of the search algorithm? If the groups change strongly with the order but the lower bound stays similar, there are no clearly bounded replacement groups. Then the necessary groups form a hypergraph: the vertices are anchors, the hyperedges necessary groups, and a sufficient set must meet every hyperedge.

### Method

- **Planned main run (not done):** the 44 boards of step 47 sorted by LB, the boards at the quantiles 0.1/0.3/0.5/0.7/0.9 (step 40b line 9838, step 40 lines 8520, 40633, 18523, step 40b line 28545). Orders: the reverse order of step 47 (stored groups), lowvar_mid forward and three random permutations (`default_rng(4900 + s)`, s = 0, 1, 2). The search as in step 47. Descriptive measures: LB per order, the best Jaccard between groups, pairs occurring together, the union of hyperedges and its fractional covering lower bound (an ordinary LP). Reading rule: groups "stable" if the mean best Jaccard is at least 0.8; LB "similar" if (max − min)/median is at most 0.2.
- **Smoke test, outside the sample:** line 1814 of step 34, order lowvar_mid forward, compared with the groups of the step 47 smoke test (reverse order).

### Results

[Smoke test](results/step49/lp_group_orders_9x9_smoke.json)

- 96 LPs, 818 s, 0 errors, 0 checks in the unclear band.
- LB 4 in both orders; group sizes 5, 12, 10, 6 (reverse order) and 7, 7, 10, 11 (forward).
- No group repeats; mean best Jaccard 0.33. 8 hyperedges in total, 25 anchors are in several hyperedges. The fractional covering over the 8 hyperedges gives 4.0, i.e. the same as either order separately. All hyperedges meet the step 46 set B. By the reading rule: the groups are not stable, the LB is similar.
- **Correction to the interpretation of step 48c (the collaborator's remark):** that 86 % of the groups contain no exact linear relation in the base model does not imply that their replaceability comes only from the structure of the SA-2 model. The base model may contain more complex dependencies, for example ones expressed by inequalities, which we did not measure. The correct wording: exact linear relations do not explain the replaceability.

### Interpretation

- **The smoke test suggests that the groups are not a stable object.** The same lower bound comes from completely different groups. This fits the hypergraph view, but it is one board outside the sample and not a result.
- **Summary of steps 46–48c:**
  - Step 46 is a practical result: smaller anchor sets (median 38.5 vs 44.5) with an exact certificate.
  - Step 47 raised the lower bound from a median of 0 to 10 (numerically, within the pool \(P\)). The gap to the upper bound stayed large (median 19).
  - In steps 48–48c we tried about 20 cheap base-model features. The signals are weak (percentile 0.58–0.66) and some of them turned out to be search-order artefacts. No selection method comes from them.
- **The fundamental reason:** finding the smallest sufficient anchor set is a covering problem where every check is an SA-2 LP. If cheap features hardly see the structure, the exact minimum stays expensive. The original goal was the computational load on 16 × 16, where the bottleneck is the time to solve one LP (step 45b), not the number of anchors. On 9 × 9 boards the gain is about 15 % fewer anchors.
- Steps 48–48c began to resemble a pattern where a weak signal gives rise to one explanation after another while the practical goal does not move. The N2 control sample prevented a false theory about the role of exact linear relations; that was methodologically valuable.

### Decisions

- **The direction of anchor minimization and replacement groups is ended.** The main run of step 49 is not done; 47b (certification), the covering LP of overlapping groups and the check of the step 48–48c candidate signals on fresh boards stay undone.
- The practical result is the step 46 method (reweighting and ablation) on 9 × 9 boards.
- **Rule from now on:** every new experiment must state before it is started which result makes us stop, and its outcome must be practical (for example "heuristic X proves more boards than lowvar_mid at the same budget on fresh boards, otherwise stop"). Purely descriptive study does not meet this condition.

### Open questions

- We return to 16 × 16 boards only with a concrete hypothesis about the time to solve one LP.
- The hypergraph view stays an unchecked hypothesis (one smoke-test board).

### Reproducibility

Code and smoke test: commit ec2e092d3bbec0fbe51dd2fa0a0bbfd200734244. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds: base points 0–127, tie seed 1000, random orders `default_rng(4900 + s)`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_group_orders_9x9.py --smoke --zip <path>\data.zip
```

## 2026-12-03 · Final claims before opening the hold-out sample

The project is being ended (see "Step 49 · Search-order smoke test and ending the anchor-minimum direction"). Before that, one confirmatory run is done on the locked hold-out sample (`data/holdout_forum_hardest_1905.json`, locked on 2026-12-01 in commit 76116d2). The claims are in the file [`docs/FINAL_CLAIMS.md`](docs/FINAL_CLAIMS.md).

### Hypothesis

The final pipeline (README section 4, ordering lowvar_mid) gives the following results on the open hold-out boards:

- **V1:** an exact, verifier-accepted certificate for every open board, 0 failures;
- **V2:** at least 90 % of the open boards get a certificate with at most 96 anchors;
- **V3:** at least 35 % get a certificate with 64 anchors;
- **V4:** the median board time is at most 120 s.

If there are fewer than 20 open boards, V2–V4 are not counted as confirmed or refuted.

### Method

The claims and thresholds were chosen from the development samples (steps 40, 40b, 40d) before the content of the hold-out file was ever looked at; only the SHA-256 of the file was looked at (it matches the locked value). The pipeline and the thresholds do not change after the opening. The run script is committed separately before the run and its SHA-256 is added to the file `docs/preregistration_hashes.txt`.

### Results

None yet; the run has not been done.

### Interpretation

None yet.

### Decisions

The claims were agreed with the user ("Sobivad, commit'i"). Next step: the hold-out run script, its commit and then the run.

### Open questions

- The difficulty of the hold-out boards is unknown: they come from the collection `puzzles4`, from which the `puzzles5` (11+) boards are excluded, so a large share of the boards may be solved by preprocessing already.

### Reproducibility

Claims: commit 49679f745f8c8ea9c32da3eeeaa2e4c8f6cae3be; SHA-256 in the file `docs/preregistration_hashes.txt`.

## 2026-12-04 · Final test: the locked hold-out sample confirms all four final claims

Claims: the entry "Final claims before opening the hold-out sample" and the file [`docs/FINAL_CLAIMS.md`](docs/FINAL_CLAIMS.md) (commit 49679f7). Code: [`lp_holdout_final.py`](experiments/lp_holdout_final.py).

### Hypothesis

An open board has exactly one solution and is not solved by propagation or conditioning. The final lowvar_mid pipeline gives on the open hold-out boards:

- **V1:** an exact certificate accepted by the standalone verifier for every open board (0 failures);
- **V2:** at least 90 % proved with at most 96 anchors;
- **V3:** at least 35 % proved with 64 anchors;
- **V4:** a median board time of at most 120 s.

V2–V4 count only if there are at least 20 open boards.

### Method

- **Checks before the run:** the SHA-256 of the hold-out file matches the locked value `aa307d35…`. The hashes of data.zip and of the member `data/puzzles4_forum_hardest_1905` match too, as does the hash of the selected puzzles stored in the hold-out file (recipe: the puzzles joined with newlines). The content of the file (its fields) was looked at only after the claims were committed.
- **Pipeline:** the pipeline of README section 4 unchanged (`lp_lowvar_pipeline.collection_job` and `pipeline`): sizes 64, 96, 128, then all candidates. One clarification: `lp_lowvar_pipeline.make_order` breaks ties by index, whereas the claims and the development numbers (steps 40, 40b) used the step 40 lowvar_mid ordering with tie seed 1000. The script therefore uses the step 40 ordering function. This is stated in the script's docstring, which was committed and hashed before the run.
- **Verifier:** every package was checked again after the run in a separate process: `python -I -S verifier/verify_adaptive_certificate.py`, exit code 0 = VALID.
- **Run:** 5 workers, no other heavy jobs at the same time; i7-13700K; 2026-12-04, about 45 minutes.
- **Smoke test before the commit, outside the sample:** line 1814 of step 34 from the collection `puzzles5` (it cannot belong to the hold-out). Proved with 64 anchors, standalone verifier VALID, 22 s.

### Results

[Results](results/final/lp_holdout_final.json) · [Progress](results/final/lp_holdout_final_progress.log)

- **Sample:** 100 boards, 0 errors, all with exactly one solution. Propagation solved 0 boards, conditioning 17 boards (median 4.4 s). 83 open boards remained (median 217 candidates).

  | Claim | Threshold | Result | Decision |
  |---|---|---|---|
  | V1 | 0 failures | 83/83 certificates, all VALID by the standalone verifier | **confirmed** |
  | V2 | ≥ 90 % with at most 96 anchors | 83/83 = 100 % | **confirmed** |
  | V3 | ≥ 35 % with 64 anchors | 70/83 = 84 % | **confirmed** |
  | V4 | median ≤ 120 s | 25.8 s | **confirmed** |

- **Proof sizes:** 64 anchors on 70 boards, 96 anchors on 13 boards; 128 anchors or all candidates were not needed on any board.
- **Certificate method:** strict slack on 82 boards, rationalization on 1 board.
- **Cost:** median 131 LPs; board time 5.7–93 s, 90th percentile 61.5 s; 0.75 worker-hours in total.
- **Packages:** `certificates/forum_sample/holdout/`, outside Git.

### Interpretation

- The final pipeline worked on a sample never seen during development exactly as predicted. No board was left without a certificate and all certificates are checked in exact arithmetic.
- The hold-out boards were easier than the development samples: 84 % were proved with 64 anchors, in development 54 %. The reason is probably that the `puzzles5` (11+) boards are excluded from the hold-out. The V3 threshold was chosen conservatively, so this result does not depend on that difference.
- **Scope:** 9 × 9 boards from one collection, one machine. Times are measurements and the proof size is an upper bound.

### Decisions

- The final claims V1–V4 are confirmed; README section 5 got a hold-out row and a short paragraph.
- With this the confirmatory part of the project is finished.

### Open questions

No confirmatory questions remain. Possible further work (without promises) is in README section 8.

### Reproducibility

Claims: commit 49679f745f8c8ea9c32da3eeeaa2e4c8f6cae3be. Script and smoke test: b50d293b601d5d180a73654fd5e4619545a31a53 (SHA-256 `40782c55…` in the file `docs/preregistration_hashes.txt`). Results: bf122130c48d281cdefaf4fff6dd0666499df562. Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, HiGHS 1.16.0. Seeds: base points 0–127, tie seed 1000, hold-out `Random(2026)`.

```powershell
$env:PYTHONPATH = ".deps;.;experiments"
python experiments/lp_holdout_final.py --zip <path>\data.zip
```
