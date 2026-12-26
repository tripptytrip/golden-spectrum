# Training, measurements and limits

[Study](README.md) · [Derivations](proof.md) · [Initial plan](plan.md) · [Evaluation plan](test-plan.md)

The model, two time slots, hit rewards, population mixtures and price were supplied. We chose the price using preliminary algebra. No policy received targets for coverage, a panel fraction or the number of follow-up readings. Training used synthetic trials throughout. No patient, industrial or other field data appear here.

## Order of the experiments

1. Freeze the structured training design, fit the pilots, then train a separate reader on independent fair pilot masks. Record [pilot weights](data/pilots.json) and [reader weights](data/reader.json). The transfer plan followed fitting and preceded the main evaluation. The small initial probes motivated the proofs.
2. After inspecting the structured fits, remove the grouping into links and specimens. The [flat experiment](scramble-plan.md) used the same short budget and scalar score. It failed at 100 links.
3. Try [credit for a sole hit](credit-plan.md) on fresh trials and extend training for 100 links. Add a [matched scalar comparison](matched-plan.md) to control the duration and treatment of cost after seeing the local results.
4. Repeat both on [fresh wirings and episodes](replication-plan.md) using the same endpoints and all ten new seeds. Treat this as internal replication. The local plans and hashes document the order of work and inputs. They provide no external timestamp or independent review.

## Scrambled buttons

For a fixed n the simulator secretly permutes all 2n button identities together, including specimen identity. Keep this wiring fixed throughout each fit. The learner has a layer of 2n independent sigmoid outputs with a single trainable bias each. There are no hidden layers, inputs describing the task, paired decisions or sharing of weights. Every bias starts at zero. Threshold the final probabilities strictly above 1/2. No seed or checkpoint selection.

Each episode draws a new uniform pair and a new population type. Conditional on them, fresh specimens follow the [coin model](proof.md). Charge 1/(3n) for each selected button. The number of possible masks is 2 to the power 2n. At n = 100 an independent fair mask is complementary with probability 2 to the power −100. Even if an uninformed rule always presses exactly 100 buttons, a uniform random wiring gives probability 2¹⁰⁰ / binomial(200,100), about 1.4 × 10⁻²⁹. This counts masks and is no statistical test of learners that have received feedback.

### Three gradients

Let Y denote the event of any visible reversal, Aᵢ the action on button i and qᵢ its probability. Each update uses a batch of 1,024 independent episodes. All methods use Adam ascent with rates 0.015 through step 1,000 and 0.005 thereafter.

* [Original scalar](scramble.py) uses the sample covariance of Aᵢ with realised net reward, with denominator batch size minus one. This is the score gradient with a leave-one-out baseline.
* [Matched scalar](matched.py) uses sample covariance with Y, then subtracts the exact expected cost gradient qᵢ(1 − qᵢ)/(3n). A learner can compute the gradient using just its own actions and the common hit reward.
* [Sole hit](credit.py) gives a button local feedback when removing its reading would erase the only visible hit. Its positive gradient sample is (1 − qᵢ) times the indicator of that event. It subtracts the same exact cost gradient.

To see the last identity, fix the specimen and the other actions. The return for the hit changes with Aᵢ only if that button could reveal a reversal and none of the others has done so. In this case the conditional probability of seeing a sole hit there is qᵢ. Multiplying by 1 − qᵢ gives the derivative of qᵢ with respect to its bias. This supplies correct credit using only observed hits. We designed this gradient using the form of the reward. The learner discovers which buttons to press. It receives no signal identifying an unpressed button's outcome or a matching button.

The two matched methods share the stream for hidden pairs, flips and random action uniforms at the four potentially relevant positions. Conditional on those draws, other actions cannot affect Y. In the global control the simulator generates their selection counts per outcome class by independent binomials, exactly the distribution of the sufficient statistics for the sample covariance. Only actions grouped by observed success are passed to the optimiser. In the local method those irrelevant actions integrate out completely. Reading totals in its training logs are conditional expectations given the successive probabilities. The simulator uses this shortcut only to save computation.

### All runs

| Method | Links | Updates | Fits | Perfect complements | Also balanced | Mean repeats | Mean omissions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original scalar | 8 | 1,500 | 10 | 9 | 5 | 0.1 | 0.0 |
| Original scalar | 12 | 1,500 | 10 | 5 | 3 | 0.9 | 0.0 |
| Original scalar | 16 | 1,500 | 10 | 1 | 1 | 1.5 | 0.2 |
| Original scalar | 100 | 1,500 | 10 | 0 | 0 | 26.8 | 12.3 |
| Sole hit | 8, 12 and 16 | 1,500 | 10 per size | 10 each | 6 each | 0 | 0 |
| Matched scalar | 100 | 1,500 | 20 | 0 | 0 | 26.6 | 12.05 |
| Sole hit | 100 | 1,500 | 20 | 1 | 0 | 1.45 | 0.75 |
| Matched scalar, first | 100 | 15,000 | 10 | 0 | 0 | 9.9 | 2.5 |
| Sole hit, first | 100 | 15,000 | 10 | 10 | 1 | 0 | 0 |
| Matched scalar, fresh | 100 | 15,000 | 10 | 0 | 0 | 8.4 | 3.1 |
| Sole hit, fresh | 100 | 15,000 | 10 | 10 | 2 | 0 | 0 |

The 1,500 and 15,000 snapshots on the matched runs come from the same trajectories. Both methods received 15,360,000 prospective episodes per long fit. Mean training readings per episode were about 104.40 globally and 100.85 locally. On final greedy decisions, the exact mean first-signal probabilities were respectively 69.95% and 68.80%, with 106.35 and 100 readings. Mean net scores were 0.345009 and 0.354711. Of 20 local fits, three split 50 / 50, seven 49 / 51, seven 48 / 52, two 47 / 53 and one 46 / 54, up to exchange.

[Original fits](data/scramble.json) · [Sole hit](data/credit.json) · [Matched](data/matched.json) · [Replication](data/replication.json) · [Greedy masks scored](data/certificate.json)

These comparisons test particular gradient estimators. A failure to learn from scalar scores here does not prove impossibility. A flat policy can memorise one good choice on one wiring without identifying which reading goes with which. Rewiring after training would destroy that guarantee.

## Showing the pilot policy which readings share a link

The [structured pilot](train.py) knows which two measurements belong to the current link. It sees only two running counts divided by n. The four possible actions are skip, first only, second only and both. A 2-input, 12-ReLU, 4-output network has 88 parameters. Both output weights and biases start at zero. Softmax therefore gives independent fair masks on all 2n positions at initialisation. Visiting links in random order is equivalent to indexing the uniformly random hidden pair in visit order.

For the symmetric fits average logits with the panel-exchanged copy. The untied control omits that operation. Train by the score gradient with realised terminal reward, including cost, using the same Adam schedule as above. No signal is observed until both plans are fixed. Cycle through n = 8, 10, 12 for 1,500 batches, 1,536,000 episodes per fit. Evaluate greedy actions every 100 steps on a common separate set of 8,192 episodes at n = 14. Report the initial checkpoint, then choose the highest validation reward among trained checkpoints, preferring later checkpoints on ties and the first seed on tied fits. Test data play no role in this selection.

All three primary checkpoints were at step 1,500 and tied with a validation score of 0.354655, up from 0.301586. The primary seed 0 used 15,360,840 training readings. [All learning histories](data/pilots.json)

[Transfer](transfer.py) scores all 12 frozen fits at n = 8, 10, 12, 14, 15, 16, 17, 32, 50, 100, 101, 256, 1,000 and 10,000. It uses the first index for displayed ties. Uniform ties are used in greedy validation and the prospective experiment. For the symmetric fits either tied orientation has the same final value. All nine symmetric fits attained the unrestricted optimum at all 14 sizes. Untied fits attained it at 7, 4 and 10 sizes. The [bounds](proof.md#what-the-fitted-weights-guarantee) explain coverage for all twelve. At 10,000 links the untied splits were 5,335 / 4,665, 5,416 / 4,584 and 5,076 / 4,924.

### First signal at 100 links and 75% even

| Design | Expected readings | Signal probability | Net |
|---|---:|---:|---:|
| Independent fair buttons | 100 | 64.4531% | 0.311198 |
| Two independent random halves | 100 | 64.5714% | 0.312380 |
| One full panel | 100 | 62.5000% | 0.291667 |
| Complementary halves or any of the three greedy symmetric fits | 100 | 68.8131% | 0.354798 |

For fair masks, a single even specimen misses with probability 5/8 and an odd one with probability 1/2. Square each conditional probability for the two independent masks, then mix. For independently chosen halves, replace 5/8 by 1/2 + (n/2)(n/2 − 1)/(2n(n − 1)). The complete and complementary designs follow from the [mask formula](proof.md#every-mask-is-covered-by-three-counts).

Drawing actions stochastically from the selected network instead produced 16,306 exact complements among 16,384 fresh 100-link masks. Of these 7,106 were perfectly balanced. Averaging exact rewards conditional on the sampled masks gave 0.354775. [Every fit, exact scores and stochastic results](data/transfer.json)

## Three specimens

The separate [reader](reader.py) uses six input bits per link. For each pilot it sees whether the link was read, whether that reading showed a reversal and whether any reading showed a reversal. An unresolved panel has at most one visible hit. This is a supplied summary of the observations. A 12-unit ReLU network with 97 parameters produces a logit, averaged over the two panel orders. Training samples independent sigmoid actions, greedy evaluation retains positive logits.

Each seed received 1,536,000 episodes at 8, 10 and 12 links. The two pilots during reader training were independent fair masks. For unresolved episodes optimise the observed third double indicator minus the third cost. Earlier costs are fixed with respect to this decision and logged separately. Use checks every 100 updates on 16,384 held-out 14-link episodes with the same selection procedure as for pilots. The three validation rewards conditional on proceeding were 0, 0.020201 and 0.114641. Seed 2 won, with 1,265,390 eligible episodes, 15,361,369 pilot and 9,184,661 follow-up readings in training. [Weights and histories](data/reader.json)

The [prospective comparison](witnesses.py) uses 65,536 fresh 100-link trials, including 49,186 even episodes. All seven policies see the same potential specimens within a trial. The selected structured pilot and reader came from separate training. The scrambled policies play no role in this test. Both pilots are always paid, even after a first-panel double. A pilot double ends the episode before the third specimen. This differs from the stopping convention in the earlier study.

| Pilot panels | Third choice if needed | Any pilot hit | Pilot double | Double by end | Mean total readings |
|---|---|---:|---:|---:|---:|
| Learned balanced | Learned | 45,242 | 12,172 | 30,627 | 150.46 |
| Prescribed halves | Learned | 45,165 | 12,067 | 30,585 | 150.65 |
| Fair independent | Learned | 42,166 | 11,551 | 30,294 | 156.70 |
| Learned balanced | Random 51 | 45,242 | 12,172 | 16,922 | 141.53 |
| Learned balanced | Previous scorer, 51 | 45,242 | 12,172 | 23,911 | 141.53 |
| Learned balanced | All 100 | 45,242 | 12,172 | 30,627 | 181.43 |
| Complete first, empty second | Learned | 40,863 | 24,513 | 36,802 | 137.90 |

Counts are episode totals, including odd episodes where a double is impossible. The prescribed halves use the first 50 and last 50 positions in visit order. The learned policy randomises equal top actions. They have identical expected performance by symmetry. Their realised witness count difference was 42, with 3,767 learned-only and 3,725 prescribed-only. Against independent pilots the difference was 333, with 3,984 learned-only and 3,651 independent-only. The paired difference is 0.508 percentage points with an estimated standard error of 0.133 points, using the sample standard deviation of the per-episode differences divided by the square root of the trial count. This describes test sampling conditional on fitted weights.

The earlier scorer uses the [archived pair output](../blind-measurements/data/types.json), the best incident score for each link, then 51 readings with uniform ties. It and the learned reader both caught 6,273 doubles in the 24,722 one-hit histories. The random 51 caught 1,611 there. Over all histories the new reader spends more than the fixed 51, mainly because it reads all 100 after silence. Its savings of 17.1% use the **full follow-up** as the comparator. The full and learned follow-ups agreed on every individual witness.

[Totals and paired differences](data/results.json) · [Per-episode ledger](data/trials.csv.gz)

The ledger has one row per episode. For each policy it stores the two visible hit counts, total pilot readings, third readings and final witness flag. The generator's even flag is retained for evaluation only. The paired summary uses the learned result minus the named policy, with both directions recorded separately.

## Verification

* [verify.py](verify.py) checks file hashes, repeats the exhaustive mask enumeration, derives the exact rational bounds from the weights, checks selection and all scrambled decisions, independently enumerates conditional third actions on small systems and recounts the seven-policy ledger. Its optional full run regenerates all data and compares file contents, decompressing the ledger first. The reference run used Python 3.12.3, NumPy 2.5.5 and single-threaded BLAS.
* [emit.py](emit.py) converts each saved binary float to an exact scaled integer. [Lean](lean/check.sh) checks 13 declarations, including the reduced optimum, the single-button obstruction, the bounds for each ReLU and their sums, all decision signs and the induction on panel counts. The connection from probabilities to the reduced formula, interpretation of the contrasts as logit differences, input encoding and posterior calculations are given in prose. Lean does not check Python training, the simulation or those modelling assumptions.
* [viewer.py](viewer.py) embeds saved greedy button masks, wirings and reader weights in [the offline replay](explore.html). The third-panel example randomises a representative balanced split. Run `node browser.cjs` with Playwright Core and Chrome installed to exercise all 20 wirings, both training budgets and every reader choice at three widths. The first optional argument is the path to Playwright Core. Set `CHROME` for an alternative executable.
* All experiments are internal. The natural next test is to hide the wiring again and allow the learner to propose paired changes of buttons, checking whether it discovers how to move one link between panels without an oracle for expected reward.
