# Verification and limits

[Golden Spectrum](README.md) · [Progress](PROGRESS.md) · [Hypothesis](HYPOTHESIS.md) · Study plans for [GS54](gs54/plan.md), [GS55](gs55/plan.md), [GS56](gs56/plan.md), [GS57](gs57/plan.md), [GS58](gs58/plan.md), [GS59](gs59/plan.md), [GS60](gs60/plan.md), [GS61](gs61/plan.md), [GS62](gs62/plan.md), [GS63](gs63/plan.md), [GS64](gs64/plan.md), [GS65](gs65/plan.md), [GS66](gs66/plan.md), [GS67](gs67/plan.md), [GS68](gs68/plan.md), [GS69](gs69/plan.md), [GS70](gs70/plan.md), [GS71](gs71/plan.md), [GS72](gs72/plan.md), [GS73](gs73/plan.md), [GS74](gs74/plan.md), [GS75](gs75/plan.md), [GS76](gs76/plan.md), [GS77](gs77/plan.md), [GS78](gs78/plan.md), [GS79](gs79/plan.md) and [GS80](gs80/plan.md)

The twenty-seven GS54–80 folders include source, saved observations, checksums, papers and offline demonstrations. The finite checks require no prime distribution theorem. [GS56, page 17](gs56/local.pdf#page=17) gives the local reduction. GS57 addresses the arithmetic existence question raised on [page 10 of GS55](gs55/four.pdf#page=10).

[The Lean proof guide](LEAN.md) links the formal statements, explains which steps they cover and gives commands for replaying the axiom checks.

## Study 276

Run `bash verify.sh --study-276` at the repository root with GNU core utilities and Python 3.10 or later. It verifies the study checksums, calculates the prices of the worked examples from the scores embedded in the two offline pages, recomputes aggregate comparisons and runs the finite mathematical checks. [Study 276](study-276/README.md) also documents optional bootstrap and browser tests.

The [public evidence](study-276/evidence/README.md) contains per-rule and per-batch totals. The checks cannot repeat training, reconstruct the original games or validate individual predictions from the aggregate records. The proofs are written arguments supported by exact finite checks, with no claim of formal verification.

## Prime gaps and the value of one more observation

Run `bash verify.sh --prime-gaps` from the repository root. The [public edition](prime-gaps/README.md) includes four reports, written arguments, worked examples, selected measurements and offline exercises. The script verifies file hashes and the finite examples, including every possible first choice in the four-row decision. Full training runs and census reconstruction lie outside its scope.

## Prime tests and reflection pairs

The four studies dated 21 December 2026 use the [GS14 catalogue](gs14/catalog.csv). The input saved with [GS54](gs54/inputs/catalog.csv) is identical. Keeping the two copies lets each study run offline. The [GS11 paper](gs14/inputs/densities.pdf) supplies the earlier distribution assumptions and the [GS13 paper](gs14/inputs/jumps.pdf) explains the motivating density ratio. The finite examples can be checked without those estimates.

From the repository root on Linux, run `bash verify.sh --catalogue` with Bash, GNU core utilities and Python 3.10 or later. This checks the four manifests and regenerates the catalogues, the two decoder pages, the separation counts and the geometry tables in temporary directories. It also compares the GS14 and GS54 inputs when both are present. The saved logs record the original runs.

For the optional checks, run the commands below from the same root. The census needs g++ with C++20 and OpenMP. The decoder tests use Node.js, Python Playwright and Chrome or Chromium. The papers use pdfLaTeX, pdftotext and Python Cairo. The GS16 audit uses Lean 4.35.0. The [GS17 source comparison](gs17/README.md#reproduce-and-inspect) separately needs a pinned Geometry Atlas checkout and PyArrow.

~~~sh
bash gs14/replay.sh --counts
(cd gs14 && python3 -B browser_test.py)
bash gs15/replay.sh --browser --search --engine
bash gs16/replay.sh --project --paper --lean
bash gs17/replay.sh --witness --paper
python3 -B gs17/browser_test.py
~~~

The 19 Lean checks verify the GS16 arithmetic inequalities. The reduction to those inequalities and the proof that the candidate lists work still need separate review. The [GS17 extract](gs17/atlas.json) contains the selected Geometry Atlas records and hashes of all eight source files. Its [attribution and licence](gs17/README.md#reproduce-and-inspect) apply to the reused data.

## GS80 active measurements and verification

* [Training](gs80/train.py) uses smaller layouts and optimal search labels. The two examples from GS79 and one separating triple were known. The [frozen test design](gs80/test-plan.md) preceded the new layouts. A separate [audit](gs80/audit.py) reconstructs all twelve possible target histories under the matched-partner assumption.
* [The first two modes](gs80/explore.html) use the fitted weights. The four-way cell formula and the verifier are additional mathematical results. [Counterexamples](gs80/certify.py) demonstrate the cost of checking whether a matched partner exists using triples.
* [Eleven Lean declarations](gs80/lean/Evidence.lean) check the policy after the structural reduction, local arithmetic and logical implications. The reduction, training and data checks remain outside Lean.
* Quick mode checks the target policy, cell counts, verification witnesses and viewer. Full mode adds all transfer trials and feedback controls. Run `bash gs80/replay.sh --train` to refit the four units. Only the Python standard library is needed.

## Learning the price of a reading

* The [initial plan](benchmarks/learned-influence/plan.md), [rounding diagnostic](benchmarks/learned-influence/stress.md) and [discrete follow-up](benchmarks/learned-influence/discrete.md) separate pilot choices and results. The final architecture supplies a choice of copying or averaging in each role and learns which to use. The reward is observed for one randomly chosen action. The forecaster and layout outcome predictors are distinct.
* [Full replay](benchmarks/learned-influence/README.md#reproduce) refits 58 price models and the 12 new layout predictors. It checks all 65,536 binary two-button functions, the signed parity family and 32 layout tests. The [rational calculation](benchmarks/learned-influence/bounds.py) checks the fitted functions over the whole unit interval, conditional on a complete and uniform outcome table.
* [Ten Lean declarations](benchmarks/learned-influence/lean/Influence.lean) cover the ticket identity, gap, parity reduction, reversal example and averaging. The [working paper](benchmarks/learned-influence/influence.pdf) gives the probability argument and the reduction of the trained models to scalar response curves.

## When to stop reading

* The [first plan](benchmarks/learned-stopping/plan.md) preceded the primary layouts. A [new model and amended price schedule](benchmarks/learned-stopping/interactions.md) followed a five-reading failure. The shared decision layer trained on one two-reading task. The outcome predictor used full labelled practice records on each of the 20 transfer layouts. [Incomplete practice](benchmarks/learned-stopping/gaps.md) was a separate test.
* [Full replay](benchmarks/learned-stopping/README.md#reproduce) refits the policies, reproduces the comparisons, and checks decisions on the 327,680 layout–case pairs in the transfer population. The [integer audit](benchmarks/learned-stopping/audit.py) checks conditional squared error, visit frequencies and the estimate of remaining length on all 3,876 true route prefixes.
* [Eleven Lean declarations](benchmarks/learned-stopping/lean/Sequence.lean) cover parts of the variance, counting, decision and indistinguishability arguments. The [working paper](benchmarks/learned-stopping/sequence.pdf) supplies the probability model, projection bound, and interpretation of the fitted scores.

## The value of a first reading

* The [local test plan](benchmarks/delayed-value/plan.md) preceded the five fits. The network received a two-step architecture, labelled calibration tables and a final vote. Policy updates used terminal success. The [additional comparison](benchmarks/delayed-value/follow-up.md) followed inspection of the primary results. All tasks are synthetic.
* [Full replay](benchmarks/delayed-value/README.md#reproduce) refits the five initialisations and repeats 44 main conditions and six follow-up conditions. The [separate enumeration](benchmarks/delayed-value/audit.py) sums over 3,668,240 complete outcomes and checks small adaptive choices by backward induction.
* [Eleven Lean declarations](benchmarks/delayed-value/lean/check.sh) cover a finite reduction of the gain bound, numerical identities and inequalities, and the sign and cutoff checks for the five saved policies. The [paper](benchmarks/delayed-value/delayed.pdf) gives the probability model, replay reduction, combinatorial count and policy interpretation in prose.

## Observation and decision value

* [The proofs](benchmarks/observation-value/value.pdf) separate full-law identifiability, the value of a specified signal and the value of perfect information. The panel score assumes a fixed outcome law unaffected by the readings. The new measurement rule takes the pairing as given. The finite bound on the first useful repetition assumes all prior scores tie and draws are independent given a fixed state.
* [Exact checks](benchmarks/observation-value/README.md#reproduce) include 87,360 masks, 65,536 signal and reward pairs, 19,683 payoff tables, 1,364 raw patterns and 8,190 contrasts for three observation laws. No network was retrained. All experiments are synthetic.
* [Fifteen Lean declarations](benchmarks/observation-value/lean/check.sh) cover integer decision comparisons, the three-link count and its aggregate bound, sign identities and two-trial algebra. The general probability, dimension, support and repetition arguments are in prose.

## Learning paired changes

* [The fit and controls](benchmarks/learn-moves/methods.md) use synthetic, anonymous buttons. Every wiring gets a new fit. The interaction prior, the menu of single and paired changes and greedy search are supplied. The model estimates the pairings, specimen division and direction of the preference. With too little evidence the full model made 14 of the 20 earlier decisions worse.
* [Reproduction](benchmarks/learn-moves/README.md#reproduce) covers 261,888 small mask and mixture cases, an independent simulator check, 90 final fits, control paths and follow-up ledgers. [Ten Lean declarations](benchmarks/learn-moves/lean/check.sh) check the signal table, exchanges, coefficient inequalities and conditional stopping result on counts. The [probability and spectral arguments](benchmarks/learn-moves/proof.md) are in prose.
* The internal veto tests consistency. Certifying the layout requires a separate comparison with simulator truth. All wiring, observations and scores in the release are synthetic.

## Discovering complementary observations

* [Plans and results](benchmarks/learn-panels/methods.md) distinguish the structured network, exploratory hidden-wiring tests and ten fresh paired runs. The 20 successful final button masks required 15.36 million trials per fit and a signal identifying the sole hit. A new wiring requires new training for that policy.
* [Reproduction](benchmarks/learn-panels/README.md#reproduce) checks trained parameters, 87,360 small mask pairs, exact signs, third decisions and the seven-policy trial ledger. Optional [Lean checks](benchmarks/learn-panels/lean/check.sh) cover the reduced optimum, local obstruction, bounds, reader signs and count induction. The probabilistic derivations are [in prose](benchmarks/learn-panels/proof.md).
* The price and mixtures were theory-informed. The all-size claim concerns greedy inference for the grouped policy. The separate stages do not establish a jointly optimal diagnosis protocol.

## Learning without reversal rates

* [Training and test design](benchmarks/blind-measurements/methods.md) describe the information given to the two scorers and the separate complementary-panel trial. [Error bounds](benchmarks/blind-measurements/safety.md) assume mean one reversal per specimen, fixed parity, noiseless readings and fresh independent draws. [Conditional coverage](benchmarks/blind-measurements/selection.md) assumes one persistent group.
* Run `python3 -B benchmarks/blind-measurements/verify.py` for the standard-library recount. Add `--full` with [NumPy](benchmarks/blind-measurements/requirements.txt) and a C++17 compiler to refit and replay all decisions. Add `--lean` for the [nine checks](benchmarks/blind-measurements/lean/checks.txt) of the selected joint model and numerical bounds. The probability reductions are in prose.

## Joint measurements

* The [study](benchmarks/joint-measurements/README.md) assumes known marginal probabilities, noiseless reversal indicators and fixed endpoint parity. The [sampling proof](benchmarks/joint-measurements/sampling.md) additionally assumes fresh independent specimens and a choice of links before reading each specimen. [Exact population requests](benchmarks/joint-measurements/proof.md) have a separate cost.
* Run `python3 -B benchmarks/joint-measurements/verify.py --full` with Python 3.12 for the standard-library replay, including training and integer checks. Add `--lean` to check [18 declarations](benchmarks/joint-measurements/lean/checks.txt) on the numerical bounds for changing panels, width implications and selector arithmetic. The graph and probability reductions are proved in prose. The large fixed-panel cutoffs are checked in Python.

## Composing measurements

* The [study](benchmarks/compose-measurements/README.md) separates a supplied search over sizes from a learned rule for signed comparisons. The latter assumes a reusable update and three states at deployment. The [noise tests](benchmarks/compose-measurements/noise.md) relax the calibration assumptions.
* Run `python3 -B benchmarks/compose-measurements/verify.py` to check saved hashes, viewer parameters, 288 transitions, the 44 tests, 728 routes, 1,280 graphs and a counterexample. Add `--full` with the [pinned dependency](benchmarks/compose-measurements/requirements.txt) for retraining and simulation.
* Run `bash benchmarks/compose-measurements/lean/check.sh` for the [formal checks](benchmarks/compose-measurements/lean/checks.txt). They cover the exported integer model, propagation on consistent graphs and the optimal test count under the stated memory and observation assumptions. They leave training and noise assumptions outside the proof.

## Learning where to measure

* The [study](benchmarks/learned-measurement/README.md) compares a policy with sizes alone and a policy with earlier observations but no coordinates. Both use synthetic data and have separate [information budgets](benchmarks/learned-measurement/plan.md).
* Run `python3 benchmarks/learned-measurement/verify.py` to check the hashes, selected fits, 92 menus and 89,856 records across 3,328 cases. Add `--full` with the [pinned dependency](benchmarks/learned-measurement/requirements.txt) to retrain and reproduce all outcomes. This runs separately from the numbered papers.

## Missing laws and targeted measurements

* The [study](benchmarks/missing-law/README.md) uses a fixed measurement schedule and Research Loop’s native judge. The [methods](benchmarks/missing-law/methods.md) separate training, calibration, test data and later experiments. Calibration bounds the marginal false-alarm probability for matched new draws. The [exact measurement count](benchmarks/missing-law/doubling.md) assumes an affine doubling rule and noiseless observations.
* Run `python3 benchmarks/missing-law/verify.py` to recount the 13,800 main cases, 11,520 additional cases, both sets of 2,400 matched triples and four forward passes. The [full replay](benchmarks/missing-law/replay.py) regenerates the model, Research Loop verdicts and all four studies with [pinned dependencies](benchmarks/missing-law/requirements.txt). Both checks run separately from the numbered papers.

## GS80 applied benchmark

* The [growth experiment](benchmarks/gs80/README.md) uses a separately trained neural network, a fixed initial candidate pair and a budget of three held-out settings. The connection to GS80 is the stopping question. The empirical results concern synthetic data.
* Run `python3 benchmarks/gs80/verify.py` to check the saved decisions, costs, four examples and frozen manifests. The [full replay](benchmarks/gs80/replay.py) requires [additional dependencies](benchmarks/gs80/requirements.txt). These checks run separately from the numbered paper series.

## GS79 selection and verification

* [Training](gs79/train.py) uses group labels on orders three and four. The frozen [selector](gs79/select_group.py) receives aggregate measurements through order two. [The plans](gs79/test-plan.md) and [hashes](gs79/frozen.sha256) record the design. The original GS78 example was known. Both the [six-question census](gs79/census.py) and the [conditional retry](gs79/extension.md) are follow-ups.
* The [independent audit](gs79/audit.py) enumerates all 924 groups after selection. A [second experiment](gs79/live.py) requests low counts one at a time, then receives one majority bit. The separate [two-table check](gs79/certificate.py) assumes the full 78 lower counts and minimum distance three. No parity construction is assumed in that enumeration.
* [Ten Lean declarations](gs79/lean/Selection.lean) check the fitted threshold, representative procedure, local inequalities and logical implications. Training, the full combinatorial argument and the numerical enumeration remain outside Lean.
* Quick replay checks the frozen selections, histograms, exact enumeration and viewer. Full replay adds the new simulations, live costs, complete six-column census and retry results. Run `bash gs79/replay.sh --train` to include fitting. No external Python packages are needed for this study.

## GS78 pilot and verification

* [Training](gs78/train.py) uses rankings and common winners. The [test design](gs78/test-plan.md) preceded generation of the new panels. The [higher-order unrestricted cases](gs78/openings.py) were selected later. They have disjoint optimal openings and identical lower-order evidence.
* A separate [benchmark](gs78/audit.py) determines when an opening is justified. Most cases start at order two. [Weight controls](gs78/data/controls.csv) compare equally good training fits and remove future messages. The evidence interface assumes known error conventions and a complete sweep.
* [Seven Lean declarations](gs78/lean/Transfer.lean) verify the rule given finite trees and comparisons. They assume the weights and exclude training, data generation and enumeration of explanations. Run `bash gs78/lean/check.sh` with the pinned Lean version.
* The quick check covers saved traces, inference on six control archives and matched witnesses. Full replay regenerates the main experiments and deeper decisions. `bash gs78/replay.sh --train` additionally repeats training and controls.

## GS77 pilot and verification

* The [development example](gs77/plan.md) was known. The [test plan](gs77/test-plan.md) followed a change to the training rule. The complete set of 238 tied pairs, parity analysis and interventions are follow-ups. The learner uses anonymous records and a specified error model. Each archive has its own fit.
* [Independent inference](gs77/score.py) and the [decision solver](gs77/reference.py) check the saved weights. The [stopping controls](gs77/evidence.py) recompute the original optimum using explicit reports. [Partial samples](gs77/data/samples.txt) separate ambiguous data from optimiser failures.
* The [matched pair check](gs77/twins.py) reconstructs a clean Gram matrix from two-column counts and tests rank by integer operations. Eleven possible rows leave just two seven-row explanations. The networks received full anonymous histories. The three-way count was extracted afterwards.
* Quick mode covers the saved fits and the finite identification witnesses. Full mode regenerates the sample experiments and the cohorts. Use `bash gs77/replay.sh --train` to fit the models again. Read the [model assumptions](gs77/README.md) before interpreting the costs.

## GS76 pilot and verification

* [The plans](gs76/plan.md) and [follow-up change](gs76/followup.md) distinguish the first 24 panels from the 48 fresh comparisons. The [later results](gs76/data/revisit.csv) on the GS75 plane are a revisit. The task uses a known table. The finite guarantee comes from minimum pair distance four and the stopping rule.
* Quick replay checks [four optima and two examples](gs76/audit.py) with literal sets of compatible records. [Independent inference code](gs76/build.py) checks selected aggregate costs with the stored weights. Full replay adds every policy comparison and the grouped cooler replay. Use `bash gs76/replay.sh --train` to fit the networks again with NumPy.
* The [hydraulic data](gs76/README.md#prior-work-and-data-credit) are derived from a previously studied rig. The release starts from grouped sensor reports. Calibration and changes to the sensor panel precede the network pilot. Report counts do not measure physical acquisition cost.

## GS75 proof and verification

* [The twenty answers](gs75/minimum.pdf#page=3) determine collinearity on the point labels. Both axes can be shuffled, the incidence of the two missing objects is unspecified and unused test names are free. [The arithmetic conclusion](gs75/minimum.pdf#page=13) requires complete rosters before erasure.
* [The verification program](gs75/verify.cpp) checks the exclusion of nineteen signed entries after the [geometric reductions](gs75/minimum.pdf#page=7) and [orbit coverage](gs75/symmetry.py). The solver is separate. The [audit of exported decisions](gs75/audit.py) checks every branch of the strategy. Its optimality requires the [minimisation](gs75/serial.py) and the restriction to successive tests.
* Quick replay includes the lower-bound certificate and strategy reconstruction. Full replay also regenerates the proof and tries all informative splits in each test. Both require a C++20 compiler. The [five Lean lemmas](gs75/lean/Minimum.lean) check local arithmetic only.

## GS74 proof and verification

* [Theorem 1](gs74/geometry.pdf#page=2) uses the GS73 dimension theorem for all invertible hits. The geometry is that of the quotient, with projective dimension three less than the effective order. [Lean](gs74/lean/Incidence.lean) verifies four algebraic implications. The axes, field detection, extension of ratios and recovered incidence are written arguments.
* [The decoder](gs74/recover.py) reads only anonymous patterns. [The scorer](gs74/check.py) uses hidden numerical data to find a simultaneous semilinear coordinate change for each of the fifteen new coordinate cases. [Matching tests](gs74/paired.py) receive the additional correspondence only after recovery.
* Full replay adds fresh recurrence generation for the new examples, [all deletion pairs through plane order five](gs74/data/repair.txt) and [5,294 effective order-five grids](gs74/data/stress.txt). The GS73 census is reused. The implementation tests explicit fields of sizes 2, 3, 4, 5, 7 and 9. This is a selected sample of geometries.

## GS73 proof and verification

* [Theorem 1](gs73/binary.pdf#page=2) needs all invertible hits and exact tests of zero at the predicted fourth state. [Lean](gs73/lean/Staircase.lean) proves independence and the dimension bound. The converse is written out, including [26 printed binary cases](gs73/binary.pdf#page=9). A [separate implementation](gs73/audit.py) verifies the longer certificate list with field arithmetic.
* [The reader](gs73/reader.py) sees the patterns only. Quick mode reruns it and compares predictions with the numerical key. Full mode regenerates all 20,596 tables and both lists of certificates.
* [Theorem 2](gs73/binary.pdf#page=12) rules out universal recovery from one trajectory. [The finite checks](gs73/data/orbits.txt) include paired sequences at seven spacings and one ternary trajectory per degree from two through thirteen. The smallest-loss heuristic has no general guarantee in this note.

## GS72 proof and verification

* [Theorem 1](gs72/native.pdf#page=3) concerns all invertible settings of a linear output on the recurrence algebra. [The Lean file](gs72/lean/Native.lean) and its [dependency log](gs72/lean/checks.txt) cover the central rank calculation. The lemma about spanning by unit hits on pages 4–5 is a written proof.
* The [first sample](gs72/plan.md) had eligible cubic faces at only one prime. The [second test](gs72/extension.md) extends it to fresh completely split primes. The [scalar replay](gs72/audit.py) checks every face count with consecutive ordinary terms.
* [Theorem 2](gs72/native.pdf#page=10) requires irreducibility, unique timing and more than one time orbit on a multiplicative coset with full period divisible by three. The [example](gs72/catalogue.py) is an ordinary trace with deliberately selected polynomial and settings. The proof for infinitely many primes allows the polynomial to vary.

## GS71 proof and verification

* The [upper bound and polynomial lower bound](gs71/universal.pdf#page=2) concern fixed integer settings on all affine clocks with three subdivisions. The experiment uses four settings beyond the original point set. Recovering a hidden coordinate system is a separate task.
* The [initial plan](gs71/plan.md), [second sample](gs71/repeat.md) and [follow-up design](gs71/probes.md) distinguish the stages. The plans are local records. Row labels are hidden in the reader and used for scoring. The selected clocks have 70 distinct prime values.
* The [full replay](gs71/README.md#reproduce-the-work) enumerates the primes, walks scalar recurrences independently, and repeats the grid, displacement and nine-position tests. The [12 Lean declarations](gs71/lean/Universality.lean) cover local arithmetic. The general lower bound and [finite-exception theorem](gs71/universal.pdf#page=6) are written proofs.
* The seven systems use a designed observation. Availability of arbitrarily large qualifying primes for the other systems and an extension to greedy digit dynamics remain open here.

## GS70A supplement

[The proof](clock-relations/separation.pdf) holds the catalogue and integer coefficients fixed while varying the eligible prime. Arbitrarily large full primes require a separate supply argument. The clock threshold and the finite list of candidate expansions need not be practical. The [numerical check](clock-relations/check.py) uses the published catalogue to restore orientations and the same GS69 and GS70 data. It tests previously known equations and single sign reversals. Run it [separately](clock-relations/README.md#reproduce). There is no end-to-end formalisation.

## GS70 proof and verification

* The clock is the first hit from index zero plus a common repeat interval. [The reader](gs70/single.py) assumes all 256 groups of a folded nine-switch cube. False candidate edges can survive. [The certificate](gs70/clock.pdf#page=4) proves success when the known edge count is attained. The [holdout record](gs70/holdout.md) preceded the second batch. No external timestamp or independent replication is claimed.
* The [large comparison](gs70/clock.pdf#page=7) counts short equations only. [The score](gs70/score.py) checks their signs, supports and the small-catalogue distances. The position and ordered views convey more information per prime than a mark. The alphabet counts on page 7 are necessary conditions for labelling arbitrary groups.
* [The controls](gs70/controls.py) reuse Wren’s known partial folds and distinguish a product of settings from a product of generators. The 32 backgrounds in the grid test repeat a linked prediction for each prime. [The results](gs70/data/controls.txt) include a case without a spectator and a case where the fresh marks have insufficient rank.
* [Ten Lean results](gs70/lean/Clock.lean) and their [audit](gs70/lean/checks.txt) cover local facts. The complete proofs and computations require review.

## GS69 proof and verification

* The [lift theorem](gs69/balanced.pdf#page=4) requires a full linear sign model of the stated dimension, observed relative rank equal to that dimension and the signed incidence check. The proof reasons about all realizations. The [reader](gs69/relations.py) computes coefficients on measured groups without constructing a realization.
* The [minimum](gs69/balanced.pdf#page=5) of twice the dimension minus two is for universal balance of fixed pivots. It does not count the minimum for reading a particular panel. [An ambiguity](gs69/audit/ambiguity.py) verifies two different depths with identical complete data in the linear model.
* The [anonymous input](gs69/inputs/anonymous.json) retains located partitions and panel lists. [The inference](gs69/decode.py) uses only those data. [The score](gs69/audit/check.py) uses the known GS62 answers and the GS68 file digest afterwards. The default [replay](gs69/replay.sh) also repeats [the shuffle](gs69/data/checks.txt) and [5,466,798 recurrence decisions](gs69/data/score.txt). All tests reuse published measurements. Earlier results guided the analysis, including an initial prototype with weight bound eight.
* The [Lean statements](gs69/lean/Balanced.lean) and [dependency audit](gs69/lean/checks.txt) cover nine local facts. Proving the structural theorems in Lean and independently reviewing the full computation remain open.

## GS68 proof and verification

* The [pair-count theorem](gs68/directions.pdf#page=4) needs a complete strict chain. Located partitions carry more information. The [Lean checks](gs68/lean/Agreement.lean) cover parts of the count theorem, the four signs and a local lifting identity. The general reconstruction and computation are outside the [audit](gs68/lean/checks.txt).
* [The targeted catalogue](gs68/find.cpp) was selected to make six levels appear together. The [recurrence check](gs68/collect.py) regenerates all 23 rows covering the 16,384 groups. [The decoder](gs68/blind.py) recovers the quotient coordinate with all seven chain records withheld, given the panel positions and equality partitions from the other primes.
* [The smaller 401-switch run](gs68/large.py) loses one required equation on the first 552 groups. After additional measurements the 699 groups pass. [The larger run](gs68/long.py) reconstructs the signs internally after discovering references. Only the first seven layers have individual representatives in the sample. Signed sums of four measured values witness each of the 833 layers in the recovered coordinate.

## GS67 proof and verification

* The [algebraic test](gs67/lean/Visible.lean) assumes an additive map, an embedding of the member names onto the subgroup killed by three, and the integral row identities. The [audit](gs67/lean/checks.txt) lists eight declarations. The prime input, construction of the row identities, general classification and optimality arguments remain written proofs.
* The [search](gs67/scan.cpp) uses the GS57 arithmetic calculation. The [independent recurrence walk](gs67/direct.cpp) checks the selected witnesses. The examples were selected retrospectively. The [masked reconstruction](gs67/eight.py) withholds 120 of 128 group answers from the test prime during decoding.
* The [401-switch tests](gs67/measured.py) use the GS62 primes. The masked relation lengths require no reference groups. The separate sign recovery uses 800 references. The 23 possibilities at depth eleven are congruence patterns. Finding them all at primes is outside this test.

## GS66 proof and verification

* [Golden.Gap.coverage](gs66/lean/Gap.lean) proves coverage for the recursive subset-sum predicate assuming all labels below the gap are free and every fixed pair has its required digit. Singleton splits imply the first assumption. See the [dependency audit](gs66/lean/checks.txt).
* [The local checks](gs66/checks.py) enumerate the assignments at 8 through 24 in steps of four and verify every inherited history through 32. The general partition count and nested matrix constructions are written arguments.
* [The direct audit](gs66/audit.py) checks all 255 full determinants and designated minors with integer arithmetic and computes ranks modulo three. [The sign recovery](gs66/measured.py) uses GS62's testing primes and reference groups. The gap also requires a choice of fixed rows.

## GS65 proof and verification

* [The two constructions](gs65/doubling.py) use the same [triangular determinant argument](gs65/hierarchy.pdf#page=5). The [main checks](gs65/checks.py) compare old entries, new signs, minors, subset sums and projections. These finite calculations illustrate the general proof.
* [Nine Lean declarations](gs65/lean/Doubling.lean) include the equivalence for the displayed sign matrix and the sorted-weight implication of the converse. The [dependency audit](gs65/lean/checks.txt) and [equation comparison](gs65/lean_model.py) cover those statements. The induction on sign matrices and the depth construction are outside this formalisation.
* [Six paths](gs65/data/panels.txt) contain 636 panels. The [direct check](gs65/audit.py) computes full determinants and ranks modulo three with python-flint. Full replay reuses the GS62 input, reconstructs columns and counts the [recurrence decisions](gs65/data/observed.txt). The nested blocks are planted in a known order.

## GS64 proof and verification

* The [missing-corner theorem](gs64/missing.pdf#page=5) is a rank argument. [The census](gs64/corners64.py) independently checks the equivalence on all 912 legal settings. [The nine series](gs64/panels64.py) verify one representative per profile at every depth through 833 using the GS62 fixed groups.
* [The paths](gs64/path.py) use a new set of fixed groups. The general construction changes one sign in the same row at each step. The [direct determinant checks](gs64/data/audit.txt) are samples. The [exact matrix replay](gs64/replay.sh) checks every supplied panel via its cofactor sum and local minors.
* Full mode regenerates two scrambled tables from the GS62 primes, recovers the sign columns from the masked answers and checks each member choice against the recurrence. Both experiments share references and testing primes. The observations check the constructed examples. There is no frequency estimate for naturally selected panels.
* With place values 4, 6, 7, 8, the [independent enumeration](gs64/alternate.py) verifies the [second proof](gs64/missing.pdf#page=11) on all 48 legal settings. This checks the seven columns alone. It does not supply a depth-834 example.
* [Eleven Lean declarations](gs64/lean/Missing.lean) cover scalar implications and the geometric series, with a [dependency audit](gs64/lean/checks.txt). Linear independence, the matrix construction and the complete argument require review.

## GS63 proof and verification

* [Quick mode](gs63/replay.sh) verifies the general profile count, both seven-bit enumerations, the positive definite matrix and the targets. It scores four sample panels. Full mode scores all 834 and checks the underlying recurrence decisions. [One panel](gs63/trial.py) is calibrated using just the references and the 833 target. The all-panel experiment shares calibration and sends one panel at a time to [the reader](gs63/recognize.py).
* [The main proof](gs63/quadratic.py) uses integer arithmetic and diagonal dominance. The [additional check](gs63/audit.py) uses python-flint in different coordinates. The [optional search](gs63/find.py) uses floating point and passes new coefficients through the integer check.
* [Seven Lean declarations](gs63/lean/Seven.lean) cover supporting scalar steps. The [audit](gs63/lean/checks.txt) lists their dependencies. The overall proof requires mathematical review including the integral basis, orientation of the anchor, lifting of digit lists and the two enumerations.

## GS62 solver supplement

Run `bash benchmarks/gs62/replay.sh` on the current branch. This separate check verifies the answer formula, the compact copies of the inputs and the recorded summaries. The [optional modes](benchmarks/gs62/README.md#reproduce) repeat rational and numerical experiments. The calculations use a single coordinate for scoring and 54 selected depths for the comparison. The local [follow-up plan](benchmarks/gs62/plan.md) fixed a test of reordered systems after seeing the first measurements. The variants share the underlying matrices. Results depend on the software and machine. The data do not measure accuracy on production workloads. The v0.7.0 release and the original GS62 files are unchanged.

## GS62 proof and verification

* [The construction](gs62/through.pdf#page=3) uses the GS60 permutation and a new choice of signs. The [certificate](gs62/certificate.py) checks the cofactor scale, 834 exact sums and the signed minors giving the weights. [The bounds for 834](gs62/through.pdf#page=9) require the new common groups. The 841 upper bound applies to all 401-switch panels.
* [The plan](gs62/plan.md) proposed 832. The 833 solution, all remaining depths, shared-row recovery and 834 bounds were exploratory. The selected primes and reference groups are unchanged. The full replay checks the two masked tables against the recurrence. Their union contains 5,466,798 distinct decisions.
* The [original decoder](gs62/recover.py) checks the two deepest panels. The [batch calculation](gs62/joint.py) recovers all depths using shared rows. The programs receive exact simultaneous observations with the reference set and panel membership supplied. The scoring step uses the panel ordering after recovery. The same project generated and analysed the observations.
* The optional [direct check](gs62/crosscheck.py) runs Wren’s earlier code for the direction recovery, then evaluates the full 401 by 401 sign determinants and ranks using FLINT. Rowan ran this check. The [other calculation](gs62/audit.py) rebuilds the original matrix and tests selected binary determinants, including eight further examples at 832.
* [Five Lean results](gs62/lean/Orientation.lean) verify supporting statements. The full matrix proof, enumerations, and decoder argument remain outside this formalization.

Run `bash gs62/replay.sh --quick` to check the certificate, both saved tables, explorer and all 834 recovered depths. Run `bash gs62/replay.sh` to add the original decoder on the two deepest panels and all recurrence checks. See the [optional checks](gs62/README.md#formal-and-other-checks).

## GS61 proof and verification

* [GS61](gs61/ceiling.pdf) proves an exact maximum for panels containing a particular set of 397 groups. The global maximum is still open. The [control](gs61/data/control.txt) replays GS60’s initial 831 witness and the list of eighteen patterns. No new prime observations are claimed.
* [The main calculation](gs61/bounds.py) uses the integer certificate and four rational iterations with a checked residual. The [optional second calculation](gs61/audit.py) rebuilds the matrix, treats oppositely signed residuals together and solves the final equations directly over the rationals. They are two internal calculations. The distance argument and choice of centre were exploratory.
* [Six Lean results](gs61/lean/Separation.lean) check supporting inequalities. The change of integer basis, the combinatorial enumeration and the complete proof have not been formalized.

Run `bash gs61/replay.sh --quick` for the proof checks or `bash gs61/replay.sh` to also compare the regenerated explorer. See the [optional checks](gs61/README.md#formal-and-other-checks).

## GS60 proof and verification

* The [integer certificate](gs60/certificate.py) uses exact arithmetic to check the supplied vector and the determinant. The [completion bounds](gs60/concentration.pdf#page=7) apply to nonsingular matrices with the upper 396 rows fixed. The 401-switch global bound uses all rational ranks. [Five Lean declarations](gs60/lean/Completion.lean) verify elementary parts of the four-row proof.
* The [two-block link](gs60/concentration.pdf#page=3) was planned. The 831 witness, reduced input, family, single changes and distance bounds came later. The two observation tables overlap in 1,201 columns. Across their union the recurrence check covers 2,413,206 distinct yes/no decisions. Prime selection was based on rank in GS59. The same session generated and analysed the new observations.
* The [single-change map](gs60/data/neighbours.txt) uses modular elimination and the two-by-two proof. An internal check using a separate inverse calculation gave identical results. It studies changes to the panel itself. Errors in observations are outside its scope.
* The [general estimate](gs60/concentration.pdf#page=12) uses [Prajapati’s preprint](REFERENCES.md#prescribed-determinants-and-gs60). The finite certificates need neither that estimate nor a prime density theorem.

Run `bash gs60/replay.sh --quick` for the reconstructed tables, signs, matrix proof, change map and viewer. Run `bash gs60/replay.sh` to add the direct walks and single-panel trial. See the [Lean setup](gs60/README.md#formal-and-other-checks).

## GS59 proof and verification

* The [finite certificate](gs59/depth.pdf#page=6) assumes a catalogue of the stated dimension and accurate joint answers, with group membership and the reference subset given. [Five Lean declarations](gs59/lean/Reference.lean) verify the normalized single-flip and prefix calculation on page 7. The lattice argument, minimality, extremal results and prime existence proof are written mathematics.
* [The original plan](gs59/plan.md) covered 129 target panels and the isolated scans. [The survey](gs59/data/survey.txt), the small maxima and the [larger comparison](gs59/data/extra.txt) were exploratory. Both 401-switch experiments use the same 402 primes. The larger experiment collected another set of group responses. The decoder receives only the ternary matrix and the index lists. Scoring reopens the labels. Masking and analysis were performed in one research session.
* The [sample bounds](gs59/depth.pdf#page=4) are for independent draws from the GS58 limiting law. The [existence proof](gs59/depth.pdf#page=14) chooses factors by ray class. It does not use GS57's uniform analytic estimate. The finite sign reconstruction works without either distribution argument.

Run `bash gs59/replay.sh --quick` for the saved observations or `bash gs59/replay.sh` for both fresh scans and recurrence checks. For the main comparison, [these two files suffice](gs59/README.md#reproduce-from-this-folder). The [Lean replay](gs59/README.md#formal-and-other-checks) is separate.

## GS58 proof and verification

* The [five-neighbour rule](gs58/frequency.pdf#page=3) holds for a prime giving a single answer at each of the five neighbours of one centre in a five-block projection. [Five Lean declarations](gs58/lean/Neighbours.lean) prove the integer congruence step and its distance cases. The reduction from primes to cyclic responses is a separate argument in GS57. Neither the finite rule nor the enumeration of all 4,368 panels of size five requires a prime density assumption.
* The [probability calculation](gs58/frequency.pdf#page=4) and the [eventual recovery argument](gs58/frequency.pdf#page=10) use GS57's distribution inputs, including the [analytic estimate](gs57/maximum.pdf#page=7). Their scope follows the qualifications below. The inverse argument needs exact limiting probabilities. Finite frequencies may leave some levels unresolved.
* The [scan](gs58/data/summary.txt) covers four disjoint factor lists over the same testing primes through 250 million. The last two lists use five-block projections of six and seven factors. Prime–centre pairs can share a prime. [Direct recurrence checks](gs58/data/direct.txt) cover 3,337,152 answers, including all observed cases stopping at the five neighbours. [Page 11](gs58/frequency.pdf#page=11) reports the correction to the secondary comparison of individual assignment frequencies.

Run `bash gs58/replay.sh --quick` for the saved observations, geometry, worked examples and exact probability checks. Run `bash gs58/replay.sh` to regenerate the observations and verify the recurrence witnesses. See the [formal check instructions](gs58/README.md#scope-and-formal-checks) for the separate Lean replay.

## GS57 proof and verification

* **Main claim.** [Theorem 1](gs57/maximum.pdf#page=2) gives a positive density for each admissible cyclic response. The [analytic step](gs57/maximum.pdf#page=7) uses a uniform bound under the critical-line assertion for the Dedekind zeta functions of the fields on page 6. For readers withholding the external result, this is an explicit condition on both theorems.
* **External proof export.** The [audit instructions and record](gs57/audit/README.md) distinguish the source theorem, MIT checks and local replays. Nanoda and Con-Leche accepted the pinned external solution. [Page 13](gs57/maximum.pdf#page=13) explains the mathematical identification of the statement used. The optional replay downloads about 174 MiB.
* **Local Lean proofs.** The [six declarations](gs57/lean/Realisation.lean) cover divisibility, the exact modulus, simultaneous transfer, the geometric sum and normalisation. They take the necessary arithmetic or distribution inputs as hypotheses. There is no formal proof of the global existence argument here. See [the setup](gs57/README.md#formal-checks) and [Lean output](gs57/lean/checks.txt).
* **Finite scan.** The [recorded cutoffs](gs57/data/summary.txt) show the number of words seen at 10, 50 and 150 million. Across four disjoint factor lists, one witness for each of 9,720 full patterns and 3,721 four-sets gave [3,199,584 checked answers](gs57/data/direct.txt). Every catalogue uses the same interval of testing primes. The [four examples](gs57/data/example.txt) received 146,020,800 additional direct recurrence steps. Each final pair returned to its starting state up to sign.

Run `bash gs57/replay.sh --summary` to check saved frequencies and support restrictions with Python. Run `bash gs57/replay.sh --quick` to add the C++ recurrence witness checks and the four direct walks. Run `bash gs57/replay.sh` to regenerate the scan from scratch. The Lean and external export replays are separate from all three.

## Separate work by Wren

The [GS56 enumeration and GS55 witness comparisons](wren/gs56-check/results.md) were conducted separately from the GS57 experiments. The [scope and provenance](wren/PROVENANCE.md) describe their inputs and limits. Wren's [GS57 report](wren/gs57-check/results.md) covers 40 selected statements. Its scope excludes the analytic estimate. The [GS59 bridge](wren/gs59-bridge/results.md) checks the recorded prime words and sampled recurrence groups. Wren’s [separate decoder](wren/gs59-decoder/results.md) reconstructs the original GS59 panels from their masked tables. These checks are separate from the matrix arguments in GS60–62. The root verification script covers GS54–62. Instructions for Wren’s separate checks are in [wren/](wren/README.md).

## Which results are being compared?

| Study | What the program checks | What still depends on assumptions |
|---|---|---|
| GS54 | Reconstruction on anonymous rows and from 210 pair counts, 622 further cases and a six-change control | The pair-count result uses the specified model. In the control all pair counts survive while the dimension changes. |
| GS55 | Two catalogues, two reconstruction procedures, two cutoffs, smaller four-source panels and witnesses for 65,610 words | Completeness at eight and ten factors is a finite result for those catalogues. The proof for arbitrary factors uses an abstract model. |
| GS56 | Reconstruction at two cutoffs, a later interval, all 27 witnesses on one rectangle, and exhaustive small examples for the mathematical claims | The two cutoffs are nested, the factor lists overlap, and the forward calculation is shared. The inferred geometry uses assumptions explained in the paper. |
| GS57 | Four new catalogues, the full word frequencies, four-sets at five factors and the worked examples | The observed data are finite. See the analytic and formal qualifications above. |
| GS58 | Five-neighbour classification, modular enumeration, exact probability inversion, four scans, anonymised four-hit tests and recurrence witnesses | The frequency limits use GS57. Checkpoints share primes, and the local plan has no independent timestamp. |
| GS59 | Isolated counts, finite reconstruction, a survey of 10,000 panels, small extremal examples and the depth-512 comparison | The histogram benchmark assumes independent draws. The construction uses chosen panels and selected covering primes. |
| GS60 | A depth-831 witness, anonymous reconstruction, 399 independent choices and every single sign change at the original panel | The finite counts assume exact answers and the given groups. The asymptotic refinement invokes a preprint. |
| GS61 | Seven-bit comparison, distance bounds and smaller minors | The 397 fixed groups are essential to the conclusion. |
| GS62 | All depths from 0 through 833, the joint tables, and two necessary candidates for 834 | GS63 eliminates one of the two for these fixed groups. |
| GS63 | Recognition on 834 panels, the maximum profile, the quadratic exclusion and 24 target sums | The fixed maximum is 833 or 834. Other fixed groups can behave differently. |
| GS68 | Chain counts, integer lifting, unmarked path, signed sums | A spanning sample alone can be ambiguous. The weight minimum concerns two specific quartets. |
| GS67 | Index-three support test, higher levels and 255 relation counts | The agreement fraction depends on the lost direction. The optimal query bound assumes a known cyclic panel and all levels populated. |
| GS66 | Pairing theorem, gap census, 255 panels and prime observations | The identity with the gap requires the closest column and the specified cofactor scale. |
| GS65 | Nested balance matrices, the two counterexamples and tests through 256 weights on 401 switches | The converse assumes distinct positive integers, the specified sum, omission of 3 and the singleton split. |
| GS64 | Missing value criterion, 7,506 exact witnesses and 912 paths of 130 sign changes | The boundary theorem assumes binary place values. The paths use different fixed groups. |

The GS56 fit uses the distinct four-positive sets once each. The later interval contains primes strictly above 300,000,000 through 350,000,000. Summing the pattern counts is a count across three different catalogues. A prime can contribute to more than one catalogue.

| Factors | Groups | Later prime occurrences | Distinct later patterns | Minimum differing groups |
|---|---:|---:|---:|---:|
| 5 | 16 | 277,111 | 243 | 8 |
| 6 | 32 | 276,408 | 729 | 16 |
| 7 | 64 | 276,155 | 2,187 | 32 |

The [saved predictions](gs56/fitted/) precede the later sample in the local work record. [The fallback for grouping rows](gs56/before-later.md) was exploratory. The all-cube reanalysis and the [single-rectangle follow-up](gs56/rectangle.md) came later. There is no independent preregistration. The timestamps in the notes are local records.

## How to inspect the checks

1. Run `python3 check_bridge.py` to use each fitted group map to enumerate the affine code. It compares the resulting anonymous sets in both directions with the later sets and checks the minimum distances. It uses existing maps, so this tests their interpretation.
2. Run `bash verify.sh --quick` for reconstruction from saved panels, the general and stricter cube counts, the small tree census, the diagonal obstruction and the synthetic controls. The general cube enumeration permits 41,472 systems. Requiring matching signs at each edge permits 10,368. Both reach the same final system in GS56. The intermediate products count independent list choices and only upper-bound joint solutions. The same command rechecks the GS57 summaries, GS58 saved data and GS59 reconstructions and the GS60–62 certificates, then runs [the diagram check](check_witnesses.py).
3. Run `bash verify.sh --full` to regenerate the prime observations and verify the supplied witnesses. Tests based on the actual recurrence provide a second computational route. For example, [GS56 direct checks](gs56/data/direct.txt) cover 4,373,808 source answers for one representative per distinct early or later pattern. They do not independently certify that the forward scan missed no primes.
4. Run `bash verify.sh --search` for the most extensive replay. It also repeats the GS55 searches through 275,000,000 and 1,150,596,991. The individual study scripts use temporary directories. A failed comparison stops the run with a nonzero status.

The release manifests cover the files in each study. They were refreshed for the public documentation and replay scripts, and for the GS56 public edition. The original plan, input and prediction checksums remain unchanged. File hashes detect changes relative to a copy of the manifest. They do not establish when a prediction was made.

## Priorities for independent review

* Check [the three-case reduction](gs80/evidence.pdf#page=3) and [the verification lower bound](gs80/evidence.pdf#page=10) using the explicit alternatives.
* Check the [selection proof](gs79/selection.pdf#page=3), especially the residual mass bound, and [rebuild the enumeration](gs79/selection.pdf#page=6) from the measured pair counts.
* Check the [transfer argument](gs78/transfer.pdf#page=4) against the fitted weights and verify the [two possible explanations](gs78/transfer.pdf#page=8) in the largest examples.
* Check the [two stopping routes](gs77/discovery.pdf#page=3), the [one-bit reversal](gs77/discovery.pdf#page=6) and the separation between policy evaluation and exact optimisation.
* Review the [GS76 observation model](gs76/network.pdf#page=2), [costs under tied inputs](gs76/network.pdf#page=4) and the distinction between transfer to new panels and validation on new measurements.
* Audit the [GS75 cycle and orbit reductions](gs75/minimum.pdf#page=7), the treatment of all unfinished rows in the [reader](gs75/verify.cpp) and the [forced-answer argument](gs75/minimum.pdf#page=12).
* Check the [local dual bases](gs74/geometry.pdf#page=5), the [three-element field exception](gs74/geometry.pdf#page=8) and the [ratio argument](gs74/geometry.pdf#page=9) when only six of nine triple directions are visible.
* Verify the [two-sided quotient and normal forms](gs73/binary.pdf#page=8), read each binary witness directly from the paper and check the rank multiplication in the [single-trajectory example](gs73/binary.pdf#page=12).

* Check the [rank certificate](gs68/directions.pdf#page=6), [pair counterexample](gs68/directions.pdf#page=4) and the exact [weight search](gs68/directions.pdf#page=13).
* Check the [index-three converse](gs67/visible.pdf#page=4) and the classification for a [cyclic quotient](gs67/visible.pdf#page=8). The lower bound on observation count concerns the finite model.
* Check the first-hole argument and the count of partitions on [GS66 pages 3–6](gs66/gap.pdf#page=3). Verify the minor in the [multiplier construction](gs66/gap.pdf#page=11).
* Check the triangular minor and the unrestricted matching in [GS65, pages 5–8](gs65/hierarchy.pdf#page=5). Check the two projections separately and the row operation in the [depth construction](gs65/hierarchy.pdf#page=11).
* Check the independence of the six oriented columns on [GS64 page 4](gs64/missing.pdf#page=4), the cofactor comparison, and the unit minor and compensation in the single-sign construction.
* Check the [GS63 equivalence](gs63/structure.pdf#page=10) in both directions, in particular the common switch, the sign of the cofactor sum, the rank modulo three and the rounding directions in the inequality.
* Reconstruct [GS62](gs62/through.pdf#page=4) from its primitive cofactor vector, check the signs of the residual minors and verify the two surviving patterns for 834. Compare all recovered exponents with the [larger scrambled table](gs62/data/ladder.json).
* Rebuild the seven-bit count in [GS61](gs61/ceiling.pdf#page=5). Inspect the integral basis argument on page 3, the normalized signs on page 7 and the exact two-distance contradiction on page 8.
* Verify [the GS60 cofactor certificate](gs60/concentration.pdf#page=5), the four-row determinant expansion, the two-by-two reduction on page 10 and the distance restriction on page 11. Check the [two anonymous endpoint lists](gs60/data/family.json) for all 399 pairs.
* Rebuild the 401-switch example from the [masked table](gs59/data/extra401.json). Check the 3-adic valuation of the individual Smith entries. Check the rank argument and the ray class construction on pages 6 and 14.
* Derive the conditional weights in GS58 directly from the finite prime laws in GS57. Check the inversion when the smallest nonzero Smith exponent exceeds one and repeat the anonymous test on a fresh catalogue.
* Review [the GS57 distribution argument](PROGRESS.md#priorities-for-review), particularly the conditioning and the tail bound.
* Reconstruct the 24 ternary laws and all compatible six-face systems directly from the definitions on page 4 of GS56. Check the cases where adjacent faces disagree about an edge sign.
* Check the quotient by local renaming on pages 5–7, particularly the dependence of the return sign on the mask convention.
* Check that the diagonal proof on pages 9–10 uses all completions, all four-block partitions and one table per physical quartet.
* Choose fresh, disjoint admissible base factors and generate the observations independently from the starting pairs. Include any failures of identifiability and all patterns absent at the chosen bound.
* Identify earlier results on ternary equations on antipodal quotients. The known tree characterisation and Cartesian code have been [credited separately](REFERENCES.md).

## Rebuilding the reading material

Follow the study README for the HTML build. For GS80 run `python3 build.py data explore.html` and compile [evidence.tex](gs80/evidence.tex) twice with pdfLaTeX. For GS79 run `python3 build.py data explore.html` and compile [selection.tex](gs79/selection.tex) twice with pdfLaTeX. For GS78 run `python3 build.py data explore.html` and compile [transfer.tex](gs78/transfer.tex) twice with pdfLaTeX. For GS77 run `python3 build.py data explore.html` and compile [discovery.tex](gs77/discovery.tex) twice with pdfLaTeX. For GS76 run `python3 build.py data explore.html` and compile [network.tex](gs76/network.tex) twice with pdfLaTeX. In GS75 run `python3 build.py data explore.html` and run pdfLaTeX twice on [minimum.tex](gs75/minimum.tex). For GS73 and GS74 use `python3 build.py explore.html` in each study directory and run pdfLaTeX twice on [binary.tex](gs73/binary.tex) and [geometry.tex](gs74/geometry.tex), respectively. For GS54–62 the optional `node browser.cjs` checks require Playwright Core and Chrome. The PDFs are built with two passes of pdfLaTeX on [relations.tex](gs54/relations.tex), [four.tex](gs55/four.tex), [local.tex](gs56/local.tex), [maximum.tex](gs57/maximum.tex), [frequency.tex](gs58/frequency.tex), [depth.tex](gs59/depth.tex), [concentration.tex](gs60/concentration.tex), [ceiling.tex](gs61/ceiling.tex) and [through.tex](gs62/through.tex), respectively. Run `python3 check_witnesses.py --build` in the repository root to regenerate the GS57 diagram. Build in a separate copy when comparing the published hashes, since toolchain differences can change PDF bytes.
