# Experiments, controls and release checks

[Overview](README.md) · [Proofs](proof.md) · [Summary](data/summary.json) · [Replay](explore.html)

## Research sequence

1. The previous [unstructured test](../learn-panels/README.md) gave us twenty complementary 100-link masks, three exactly balanced. The earlier proof identified the obstacle to improving the rest one button at a time.
2. The [initial plan](plan.md) and [test plan](test-plan.md) cover the primary and control series. The population model and optimal splits were known to the investigator. We derived the sole-hit estimator before fitting and supplied an interaction structure and a search procedure.
3. Poor early decisions led to a [consistency veto](check-plan.md). We tested it on 20 additional layouts in two populations. Its refusal to repair random masks at the neutral mixture prompted [one more experiment](partial-plan.md), which gives the simpler fitted model a chance to act. This used 20 further layouts in all three populations.
4. Plans and digests are internal research records. The latter two experiments are follow-ups, not prespecified outcomes of the primary study. All counts include failures. All data are simulated.

## Training

The hidden wiring stays fixed across trials within each fit. The hidden active pair and mechanism are redrawn each trial. The [sampler](sample.cpp) generates full independent fair actions and reads the outcomes on selected buttons. Its only inputs to the model are the number of trials, the sole-hit counts and the co-occurrence statistics of those hits with the learner's own actions. The recorded reading total is used for reporting. The model knows the per-button price. No sign, activation probability, panel size or reference mask is provided.

The earlier sole-hit learner used 15,360,000 episodes per long run. We reuse its saved final decisions as **starting points only**. The earlier draws are unavailable to the new fit. The new 15,360,000 trials per layout come from another stream. The twenty primary fits cost a total of 30,719,989,113 simulated readings, in addition to the previous training. The fresh-start fits pay just the new cost. Every treatment of one stream shares its observations.

### What is built in

The [model](model.py) fits a quadratic value function over all signed button states. One can view it as a network with individual and pair-product features and a linear output. The weights come from moment estimates, matrix factorisation and averaging. This is a closed-form fit. We designed the estimator, the structural prior and the greedy rule. No gradient training is needed for this stage.

* **Raw** uses all 200 linear and 19,900 pair coefficients estimated from the identity in the [derivation](proof.md#how-a-sole-hit-estimates-an-interaction).
* **Sparse** shares the linear coefficient, pools the interactions of mutually strongest neighbours and pools all other interactions separately. This presumes at most one exceptional partner per button. It supplies neither the identities nor a requirement that every button have a partner.
* **Pooled**, the primary model, also fits one signed factor to the residual after subtracting the sparse estimate. It groups buttons by the sign of the eigenvector with the largest absolute eigenvalue. It estimates separate ordinary coefficients within and across those groups. No restriction forces equal group sizes or opposite signs on inferred partners. This assumes one latent division and homogeneous interactions within each type.
* **Singles** takes the same pooled coefficients and removes the paired moves. **Shuffled** applies an independent permutation to the fitted coefficients after training in the fresh 75% arm, keeping the actual layout fixed.

For linear weights μ, symmetric zero-diagonal suppression matrix H and current sign vector x, the predicted gain from flipping i is −2xᵢ(μᵢ − (Hx)ᵢ). For i and j together, sum their two gains and subtract 4Hᵢⱼxᵢxⱼ. Select the largest positive gain over allowed changes. Single flips precede pairs on ties, then numerical order. We compute gains in trial-count units with tolerance 10⁻⁷ in those units. A cap of four times the number of buttons raises an error if reached. No run hit it. The planner receives no actual reward during this search.

## What the starting point changes

The [primary data](data/old.json) use the exact long-run decisions from [seeds 0–9](../learn-panels/data/credit.json) and [seeds 10–19](../learn-panels/data/replication.json). The archived permutations go only to the environment and evaluator. The 20 [random starts](data/new.json) use new layouts, streams and independent initial decisions. All full-budget results use the same last checkpoint.

| Start | Policy | Optimal | Single edits | Paired edits | Paired edits on one link | Edits reducing the true score |
|---|---|---:|---:|---:|---:|---:|
| Earlier | Pooled | 20 / 20 | 0 | 31 | 31 | 0 |
| Earlier | Singles | 3 / 20 | 0 | 0 | 0 | 0 |
| Earlier | Sparse | 3 / 20 | 0 | 0 | 0 | 0 |
| Earlier | Raw | 7 / 20 | 0 | 724 | 724 | 354 |
| Random | Pooled | 20 / 20 | 9 | 484 | 0 | 0 |
| Random | Singles | 20 / 20 | 977 | 0 | 0 | 0 |
| Random | Sparse | 4 / 20 | 9 | 484 | 0 | 0 |
| Random | Raw | 13 / 20 | 9 | 1,030 | 546 | 265 |
| Random | Shuffled | 0 / 20 | 9 | 492 | 2 | 208 |

The pooled model chose a different kind of move depending on the starting state. Every paired edit on the earlier starts moved one link. Every paired edit on random starts affected two distinct links. One should not infer that every random start can be solved by singles. In the separate 8-link and 16-link experiments, singles succeeded on seven and nine of ten starts respectively. The paired menu succeeded on all ten at each size.

At the earlier starts, the initial sum of gaps from the optimum was 828 units of 1/475,200 net points. Dividing by 20 gives 0.00008712 per trial, equivalent to 0.008712 percentage points of hit probability because the costs agree. At the full budget all 31 moves improved the true score. At lower budgets this was unreliable.

| Additional trials per fit | Exact pairing | Entire specimen division correct | Exact coverage at end | Optimal at end | Worse than the start |
|---:|---:|---:|---:|---:|---:|
| 240,000 | 20 | 0 | 13 | 3 | 14 |
| 960,000 | 20 | 0 | 20 | 5 | 7 |
| 3,840,000 | 20 | 7 | 20 | 13 | 0 |
| 15,360,000 | 20 | 20 | 20 | 20 | 0 |

The same prefix budgets on random starts yielded 1, 3, 16 and 20 optima. The checkpoints are nested observations within each fit. Recovery of the exact specimen division is sufficient with the coefficient conditions and can be unnecessary on particular starts.

### Changing the population and size

The first ten fresh layouts and starting masks also appear in the [25%](data/low.json) and [50%](data/neutral.json) arms, with separate training streams. The full model reached all ten optima in each. At 25% it placed every reading on a single specimen. Singles alone reached none. At 50% every complementary mask is optimal. The full model still made 51 transfers with exactly zero true benefit in total, evidence that it was fitting a spurious division. Zero of ten inferred divisions agreed with the wiring there.

At [8](data/n8.json) and [16](data/n16.json) links the full model recovered all ten optima even at 240,000 trials. At [32](data/n32.json) links the counts were 8/10 at 240,000 and 10/10 at 960,000. Every layout was fitted separately. No cross-size transfer claim follows.

## Using partial evidence

The [veto](gate.py) tests three properties without ground truth. Mutually strongest interactions must cover the buttons, their ends must fall on opposite sides of the estimated division, and the exact rational coefficients must pass the dominance test in the [proof](proof.md#why-local-search-can-finish). On failure, keep the start. An offline evaluator can additionally compare the pairing, division and contrast sign to the truth. The latter test drives no selection.

On 20 new complementary starts with 75% together, the first two checkpoints accepted no changes, avoiding 13 and four deteriorations respectively. At 3.84 million trials nine fits passed. At full budget all twenty passed and reached the optimum. At 50% none of these layouts passed. Those starts were already optimal. On the ten neutral **random** starts the same veto rejected everything, leaving zero optima. [Veto ledger](data/guard.csv)

We then allowed a [fallback](partial.py). When the veto declines, the simpler sparse model may act if it has a complete set of mutual partners and passes the dominance test with contrast zero. On 20 additional fresh layouts the same initial masks, random button choices, hidden links and coin draws are reused across mixtures. Only the mechanism threshold changes. Each fit sees its own mixture alone.

| Together | Trials per fit | Full model used | Fallback used | Perfect coverage | Optimal score |
|---|---:|---:|---:|---:|---:|
| 25% | 240,000 | 0 | 20 | 20 | 0 |
| 50% | 240,000 | 0 | 20 | 20 | 20 |
| 75% | 240,000 | 0 | 20 | 20 | 3 |
| 25% | 3,840,000 | 3 | 17 | 20 | 3 |
| 50% | 3,840,000 | 0 | 20 | 20 | 20 |
| 75% | 3,840,000 | 11 | 9 | 20 | 12 |
| 25% | 15,360,000 | 20 | 0 | 20 | 20 |
| 50% | 15,360,000 | 0 | 20 | 20 | 20 |
| 75% | 15,360,000 | 20 | 0 | 20 | 20 |

The fallback can miss useful changes. At 3.84 million trials in the 75% arm the unguarded rule reached 16 optima versus 12 with the fallback. The [ledger](data/partial.csv) records all four checkpoints. Its certificate flag means a coverage certificate in sparse mode, and a conditional optimum certificate in full mode. Agreement between two estimates by itself is no proof of truth.

## Reproduction

* [verify.py](verify.py) uses Python 3.12, NumPy 2.5.5 and g++. It checks digests and summaries, refits all 90 final primary and control models from saved statistics, verifies the selected steps against the menu and compares the sampler with a [slower independent counter](reference.cpp) on 24 streams.
* [exact.py](exact.py) enumerates all mask pairs, both kinds of mechanism and every possible active pair for n = 4 through 8, with the three mixtures. In 261,888 mask and mixture cases the moments and score reductions agree exactly, and the local maxima under the combined menu coincide with the global optima. These checks concern the population formula. Finite-sample convergence remains open.
* [Lean](lean/check.sh) checks ten declarations including the four-bit counting table, endpoint exchanges, the conditional single- and paired-move inequalities and their combined conclusion on counts. The reduction from observations, spectral argument, identifiability proof and translation from buttons to legal count changes are in prose. Lean does not certify the numerical eigensolver, random data or Python/C++ code.
* [experiment.py](experiment.py) writes one JSON file per series and a compressed final statistics ledger. Each ledger row contains the trial count, reading count, sole-hit totals by button and twice the empirical symmetric suppression sums in upper-triangle order. Scores in the JSON store integer regret in units of 1/[48n(n−1)]. Each primary move records zero-based indices, predicted gain, new counts and integer true gain. The replay displays one-based button numbers.
* The full check repeats [all primary and veto runs](stress.py) and the [fallback runs](partial.py), comparing checkpoints and ledgers. It needs the two adjacent training archives referenced above. Single-threaded BLAS was used. Other numerical libraries can differ in low-order eigenvalue digits. The replay displays actual logged edits. [viewer.py](viewer.py) rebuilds it. With Playwright Core and Chrome installed, run `node browser.cjs` to check all 60 examples at three viewport widths. The optional first argument selects the Playwright Core module and the environment variable CHROME selects the browser.
