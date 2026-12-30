# How the missing-position study worked

[Study 241](README.md) · Evidence and scope

## Evidence available to the fit

The collector uses a segmented sieve on (499,700,000,000, 500,000,000,000]. It compares the count, first, last and sum of primes in each 100-million segment to GS37. For each prime p with its whole radius-48 neighbourhood inside this interval it forms two arrays. An exact array describes nearby primality and a coarse array X indicates survival against divisors through 31. The latter includes only even nonzero offsets j between −48 and +48. For each signed training separation d, the reference set contains every central prime with p+d prime. The original and reversed pair can both appear. No claim of independent sampling is made.

The collector uses exact primality to decide which pairs enter each sample. A requires no prime strictly between p and p−d. B requires no prime strictly between p and p+d. C uses one bit from a seeded random generator for each directed pair. Out of 18,001,476 pairs, A kept 10,981,720, B kept 11,480,482 and C kept 8,999,603.

The fitting code received only the four arrays below.

| Array | Shape | Meaning |
|---|---|---|
| d | 22 | Signed training separations |
| j | 48 | Signed probe coordinates in a fixed shuffle |
| cov | 22 × 48 × 48 | Reference covariance of the readings for each separation |
| delta | 22 × 3 × 48 | Selected mean minus reference mean at each location for each anonymous task |

The fitted networks never receive p, the individual readings, the selection labels for pairs, ring membership, counts of selected observations, or the mechanism used to create the samples. The aggregate contrasts still carry evidence of selection. The investigation uses an explicit reference population and a supplied sensor at each offset. It is an inverse problem on those summaries.

## From summaries to a map

For each task, fit a shared function w(d,j). At fixed d its values form a vector w. Let C be the covariance and Δ the observed change in means for that task. Minimise the average over d of

    ½ wᵀ C w − wᵀ Δ + 0.000125 × sum of wⱼ² over variable positions.

The [projection argument](limits.md) relates this loss to relative selection rates. At a constant position the data contain no information about the coefficient. We leave those weights unpenalised and exclude the positions when fitting the cut and straight lines. This is why the endpoint can receive an arbitrary raw output. A new application must decide explicitly how to treat such positions.

The input is the two signed coordinates divided by 24. Each of 15 independent models has three tanh hidden layers of widths 24, 24 and 16 and one linear output. Each has 1,089 trainable parameters. Seeds 24101 through 24105 initialise one replica per catalogue. Replicas for the same seed start at identical weights and use separate gradients. We run 1,600 full-batch Adam steps. Learning rate 0.009 is divided by five after 1,000 and after 1,400 steps. The average over five fits is the network forecast.

We choose the one-dimensional two-means partition of the pooled variable training weights by sorting and checking every cut. Centres were −0.27185 and −0.00045. The midpoint −0.13615 marks locations with a large negative score. Test cells are classified with this frozen cut. The optional local-cut check repeats the split separately for each catalogue. When no signal exists, forcing two clusters can still produce many marked cells. For random C the clustering threshold used alone was +0.00011.

## From a map to a rule

Search over two lines of the form a d + b j + c = 0. Use coprime integer directions with absolute components at most three, omit sign duplicates and use even translations from −8 through 8. Each line splits the observations into negative, zero and positive. For each of the nine joint signs predict the majority decision on the **training map**, resolving ties and unseen cells to unmarked. First minimise disagreements, then total absolute coefficients, then use the fixed enumeration order. This is a deliberately limited class of geometric partitions. No test decisions enter it.

For B the chosen lines were j and d−j, with the same nonzero sign required. For A they were j and d+j with opposite signs. C retained nothing. All fit their neural training maps on all 810 variable positions. For B there were no variable training positions on either line. Thus the empty equality cells are partly determined by the default. The exact strict boundary at the always-prime endpoint cannot be inferred uniquely from these summaries. The later experiment tests that convention.

The support test masks the known endpoint and positions forced composite modulo three. The first controls are a single fitted coefficient per catalogue, all zeros, always marking the interior, and a separate ridge fit at each training distance copied from the nearest one. A subsequent control applies the same line search to the per-distance ridge coefficients with its own training cut. It succeeds as well. This is evidence for the usefulness of the geometric readout. It provides no neural superiority claim.

## Ring predictions

The arithmetic calibration uses only ring 2 candidates in the window ending at 450 billion. It fits two logistic regressions with penalty 5/2 times the squared coefficient norm. Both have an intercept for each observed residue modulo 360. The full fit adds indicators for whether 7, 11, 13, 17, 19, 23, 29, 31, 16, 25 and 27 divide p−1. The calibration window was separate from the four test windows.

For each signed d on the held ranges, evaluation operates on all qualifying endpoint pairs. For each method it averages quantities using weights exp(wᵀ X). This positive weighting is an extra modelling choice. A method predicting the same score on every pair gives ordinary endpoint averages. The compact method uses the lower learned centre on its region. The fixed arithmetic benchmark uses log(1−u) on the true interior with u = 0.242865 as in Study 240. The fixed formula knows which positions to use for B. It is deliberately applied without adjustment to A and C.

* Local readings compare predicted and observed frequencies of each Xⱼ among selected pairs, equally weighting 934 variable cells after pooling the four windows.
* The predicted ring-rate mix is the full minus baseline probability. Compare its weighted mean under the forecast with its actual mean over selected pairs. Subtract outgoing from incoming, then score root mean square error equally across the 13 positive distances.
* Actual adjusted membership uses the same forecast, with the observed outcome minus baseline as the target instead. This last target includes uncertainty and any misspecification of the separate arithmetic fit.

For B, endpoint-only versus network errors for actual outcomes were 0.472 versus 0.468, 0.562 versus 0.550, 0.355 versus 0.342 and 0.323 versus 0.325 percentage points, respectively. Measurements across distances share primes and one fitted model. Four intervals give a limited picture of variation. We avoid interpreting millions of pairs as independent experiments.

## Verified examples and the limits of the claim

The challenge checks the endpoint failure and groups the +42 pairs within each window by all 48 readings. It verifies both worked examples by trial division independent of the scanner. The lower bound is the sum of the smaller label count in each group. Giving the researcher additional distinguishing information can change the bound.

The extension supplies counts of real primes and coarse candidates in each learned region and its complement, in both fixed half-neighbourhoods and in the whole radius-96 neighbourhood, plus signed and absolute distance. It learns a threshold in one shuffled column from the 64 fitting replies per task and accepts only after the specified second 64. Label costs are simulated reads of exact archive facts. Computing every available measurement, including exact counts, is free to this learner. The longer test uses the compact rules evaluated at new coordinates. It makes no neural extrapolation claim beyond 48.
