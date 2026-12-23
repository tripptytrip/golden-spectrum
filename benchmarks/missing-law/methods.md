# Methods and evidence

[Main results](README.md) · [Doubling proof and targeted tests](doubling.md)

## Order of the studies

The [initial design](plan.md) preceded training. The [evaluation plan](test-plan.md) followed model selection and preceded scoring the five main samples. The [frozen manifest](frozen.sha256) records these plans, the generator, model code, training code, weights and calibration. The [forecast digest](data/forecasts.sha256) was produced before comparing the predictions with the new setting. The three subsequent plans were written after seeing preceding results and before their own test draws. They have separate seeds and checksums. These are local exploratory records. A file digest makes later changes detectable against a saved copy and supplies no independent registration date.

## Data

Each setting x has independent observations with Gaussian noise on the natural log scale. The population mean of the logged observations is

    M(x) = a + h uβ(x)
    u₀(x) = log(x/8) / log 4
    uβ(x) = ((x/8)^β − 1) / (4^β − 1)    for β ≠ 0.

The level a is uniform from log 10 to log 100. The growth h is log-uniform from 0.15 to 1.45. They are independent of the law. These choices agree on the parameter meanings at 8 and 32, while allowing different growth between and beyond those settings. The two regimes use four repeats at log standard deviation 0.60 or twenty at 0.35. Equal numbers of cases use each regime.

For β equal to 0, 1 and 2 the original response follows respectively power, exponential and exponential-in-area growth up to multiplicative noise. The ordered pair IDs are 0 for (0,1), 1 for (0,2) and 2 for (1,2). The main unseen exponents are 0.5, 1.5 and 2.5. Near matches add 0.01 to an offered exponent. The bent case, coded −99, uses the β = 1 form through 32, then u(x) = 1 + 0.20 log(x/32). The curve continues rising, with an abrupt decrease in slope. Its generator lies outside the single-exponent family.

The first seven settings are 8, 10, 12, 16, 20, 24 and 32. The next two are 64 and 128. A third setting of 96 is available if needed. The scoring setting 192 is withheld from all fits, detectors and native verdicts. Simulations generate the full noise array at once for matched comparisons. Prediction code receives only the observations allowed at each look. The target for scoring is the fresh **sample mean of the logarithms** at 192, including measurement noise. Training and testing share a generator, with separate random draws. No prior for real-world omissions is inferred from this mixture.

## What was trained

[Training](train.py) uses 15,360 questions, each presented at both looks, with equal totals for present and missing laws. Only the three original β values are used. On each look the [feature calculation](detector.py) independently refits each of the two candidates on all then-available setting means. Write s² for the mean of the estimated variances of these means, pooling across settings. The 25 inputs are

* A flag for the third held-out setting, log repeat count and log s.
* For each candidate, the fitted growth divided by s and up to ten residuals divided by s. These values are transformed with inverse hyperbolic sine. The unavailable final residual is zero at the first look.

The model sees neither the generating parameters, the candidate IDs, a third fit, the native verdict nor a future reading. The pair is used to calculate the fits and to calibrate the threshold. Candidate information can therefore be implicit in the features. The 25 inputs are standardised on training data and clipped to ±8. Two fully connected ReLU layers of widths 48 and 24 lead to one logit, totalling 2,449 trainable parameters. The loss is binary cross-entropy. Adam uses batches of 256, with learning rates 0.002 for 30 epochs then 0.0007 for 15. The lowest loss on 3,840 separate validation questions selected epoch 34. A numerical directional derivative check runs before training.

The logit ranks evidence for an omission. Its value is not used as a posterior probability. For m settings, the poor-fit score is the smaller of the two residual sums of squares divided by s² and by m − 2. The fit-gain score is the decrease in that smaller sum of squares after allowing a free exponent, divided by s². Level and growth are unrestricted in these least-squares fits. The continuous search profiles them out over 701 grid points from −0.5 through 3 in steps of 0.005, followed by a local parabolic interpolation for interior optima. This is a numerical approximation. The explicit third-law comparison in the follow-up uses its specific exponent instead of the free search.

## What the 1% budget means

Fix a trained detector, one candidate pair, one noise regime and one of the two possible correct laws. Draw 1,999 new cases with that truth. For each save the maximum score over both possible looks. Take the 1,980th smallest of these maxima. Do the same separately for the other truth and use the larger cutoff for that pair and noise regime. All triggers use strict exceedance. There are 23,988 calibration cases in total.

**Rank argument.** A new matched maximum and the 1,999 calibration maxima for its own truth are exchangeable. With random tie-breaking its rank among 2,000 is uniform. To strictly exceed the 1,980th calibration value its rank must be among 1,981 through 2,000. This has probability at most 20/2,000. A larger cutoff and stopping early can only reduce the event. For either of the combinations in the follow-up use rank 1,990 for each component. The two upper bounds of 10/2,000 add to 1%, even if the scores are dependent. For the targeted test at 88 there is only one look.

This bound averages over matched calibration and test samples. It does not guarantee a rate conditional on the realised cutoffs, a particular nuisance value, an initially inconclusive verdict, other noise models or a shift in population. It says nothing about missed detections. The 95% intervals in the comparisons resample the paired differences within each pair, noise and truth group, holding the model and calibration fixed. The calculation uses 10,000 multinomial bootstrap draws and percentile endpoints. These are individual exploratory intervals without multiplicity adjustment.

## Research Loop and acting on an alarm

The [adapter](reference.py) uses [Research Loop](https://github.com/PolyLabs-research/research-loop/tree/33a903ad40e4ac542a6c0935fe0f197c23c339a1) and [Kepler](https://github.com/PolyLabs-research/kepler/tree/88974988d8fb97823b139b40ac0d4a96cb1d96fd) at the commits in [requirements](requirements.txt). It retains the native seven-setting fit, ranking, prediction, pooled scatter, decision and fragility check. For each available set of additional measurements we ask for one batch containing that fixed set. The schedule is shared and prescribed, so this tests the native judge under that schedule. No model chooses a different initial experiment. Every hundredth question within each sample, starting at zero, also runs the full native ask procedure at both looks, checking verdicts, run counts and ledger integrity. That gives 278 such cross-checks. The original projects are unchanged.

The detector can veto even a stable name. With no alarm, a stable name ends the path. Otherwise, if 96 is still available, measure it and try again. A remaining unresolved result becomes an abstention. The native comparison uses “none fits” as its alarm. The no-alarm comparison treats it as unresolved. For the learned and fit-based comparisons, only the respective detector can trigger a wider search. Native decisions and the separate detector use different fits by design. The network comparisons share the same native decisions at each look.

All methods see the same potential settings. A run is a single repeat at a single setting. Cost through decision includes seven initial settings and two or three further settings. Confirmation costs one extra setting with the same repeat count on each alarm. Detector compute time and the cost of designing a new class of laws are excluded.

## Independent extensions

* The [additional comparison](followup-plan.md) uses a new calibration population and evaluates the frozen weights on fresh cases, including exponents 0.25, 0.75, 1.25, 1.75, 2.25 and 2.75. All detectors have access to the two looks. Forecasts on alarms use the first alarm. There is no native early stop in this comparison. [Implementation](followup.py) · [Manifest](followup.sha256)
* In the [measurement test](relation-plan.md) the new target is 176. Each sample consists of matched triples that share their noise within a triple. The next [decision test](gate-plan.md) uses independent new triples. At 88 the original network's last input slot describes the new setting after recomputing both fits. The weights stay fixed. Each method receives fresh single-look calibration. [Measurement manifest](relation.sha256) · [Decision manifest](gate.sha256)
* The targeted score estimates each candidate's standard error for a new mean at 88 as s times the square root of 1 + 1/9 + (u(88) − ū)² / Σ(u(x) − ū)², with s and ū computed over the first nine settings. The first term accounts for the new reading. The remaining terms account for fitting level and growth. The smaller of the two absolute standardised residuals is the test statistic. [Implementation](gate.py)

## Files and verification

The master seed for the [original generator](design.py) is 231226821, with child streams indexed by split, pair, regime and truth position. The optimiser uses 231226822. Bootstrap resampling uses 231226825. The follow-up, measurement and decision tests use 231226829, 231226833 and 231226837 respectively.

| File | Contents |
|---|---|
| [Training history](data/fit.json) and [model](data/model.json) | Validation loss, calibration order statistics, weights and per-pair cutoffs |
| [Forecast writer](predict.py) and [scoring](score.py) | Record alarms and predicted log values, then compare against 192 |
| [Main decisions](data/decisions.csv.gz) and [summary](data/summary.json) | Native verdicts, detector bits, decision path, network alarm forecasts and fresh readings |
| [Follow-up cases](data/additional.csv.gz) and [summary](data/additional.json) | Single and combined detector bits on independent samples, forecasts at both looks |
| [Identities](data/identities.json) and [audit](audit.py) | Equality of inputs, scores and forecasts on the twins, numerical ratio checks and four example inputs |
| [Target cases](data/target.csv.gz) and [summary](data/target.json) | Paired measurement choices and five forecasts at 176 |
| [Decision cases](data/gate.csv.gz) and [summary](data/gate.json) | Single-look scores and choice of predictor on fresh triples |

In the two-look files, read alarm strings as two characters. For example, 01 means an alarm only after the third additional setting. The second character records what would happen even if stopping early. In the triple files use pair, regime, β and ID together as the key. The conditional results over two hidden signs must respect that pairing.

[Verification](verify.py) uses only the standard library to check [evidence hashes](evidence.sha256), evaluate four saved inputs independently, reconstruct decisions and recount errors from the compressed records. The [full replay](replay.py) regenerates all the data and compares the model, calibration, forecast digest, decisions and scores with their archived counterparts. Run instructions are in the [main report](README.md).
