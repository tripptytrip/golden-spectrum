# Can a network pick 88 for 176 without the doubling rule?

26 December 2026 · Applied experiment following [the exact measurement count](../missing-law/doubling.md)

**Yes, in a population with one stable relationship.** With 63 choices, the network selected 88 for a target of 176. Both numbers were absent from training and validation. A straight line through the best settings on the training data did just as well. When 88 was unavailable and the right answer was 44, the selected network chose 60. Learning a useful one-step choice left the two-step problem open.

We also changed the rule without changing the available settings. Then the useful information was in earlier paired readings. A second network trained without any size information found the exact setting on 1,532 of 1,536 lower-noise tests. **Ordinary uncentred correlation got all 1,536.** We have evidence that these observations suffice for selection. The comparisons give no advantage to using neural networks.

[Initial plan](plan.md) · [Test plan](test-plan.md) · [Frozen choices](data/choices.csv) · [Results](data/summary.json) · [Audit](verify.py)

## What was learned from sizes

The [first model](net.py) takes only the candidate and target sizes in common units, each divided by 256. It estimates whether two measured changes will have the same sign. The most confident prediction in either direction picks the measurement. There are no input ratios, periods, odd parts, example answers or correct-action labels.

The [simulator](world.py) does contain a rule. A specimen's mean log reading has a common smooth part plus a random function of log base b of size, periodic with period one. The random function sums 12 sine and 12 cosine terms with independent standard Gaussian coefficients and divides by the square root of 12. Its amplitude is 0.5. Differences between two independent specimens remove the common part. The latent changes at x and bx coincide. Many settings near a match still give useful signs. Each observed change includes independent noise from both specimens.

For the size learner the training population has b = 2. It sees 4,096 specimen pairs on all combinations of 55 candidate sizes and 72 targets, with another 2,048 pairs for validation. Candidates run from 65 to 127 excluding 84 through 91. Targets run from 144 through 161 and 195 through 248. Training minimises binary cross-entropy on the observed proportion of agreements at each pair of settings. The network has three hidden layers and 4,097 parameters. The [training code](train.py) selects an epoch and one of three initialisations by validation loss alone.

| Available relationship | Selected network | Other two fits | Fitted line | Nearest size |
|---|---:|---:|---:|---:|
| Withheld targets 162 to 194, 63 options | 17 / 17 | 17, 17 | 17 | 0 |
| Larger targets 330 to 450, 127 options | 61 / 61 | 61, 61 | 61 | 0 |
| Two steps required, 48 options | 0 / 8 | 0, 5 | 0 | 0 |
| Six further menus under doubling, 54 options | 6 / 6 | 6, 6 | 6 | 0 |
| Same six menus under tripling | 0 / 6 | 0, 0 | 0 | 0 |

All targets are even in the first two tests. In the third, every multiple of four from 164 through 192 has a quarter-sized option and no half-sized option. A uniform random choice has probability one over the number of options in each row. These are finite grids, not independent samples of possible mechanisms. The final menus reuse some targets with different options. The fitted training line was approximately 0.500427 times target minus 0.101096. One unselected seed found five two-step answers. This instability is a reason to avoid inferring a general algorithm from the one-step successes.

**Original hidden change.** On new specimen pairs at 176 with one smooth and one perturbed specimen, we asked for the sign of the underlying difference. The [original displacement](../missing-law/doubling.md) at 88 is plus or minus 0.5. The measurement at 96 has no displacement. Both conditions include noise. The three original exponents and two signs have equal representation.

| Regime | Learned 88 | Fixed 96 | Random size |
|---|---:|---:|---:|
| 20 repeats, log noise 0.35 | 2,400 / 2,400 | 1,202 | 1,378 |
| 4 repeats, log noise 0.60 | 2,089 / 2,400 | 1,180 | 1,311 |

This tests direction of a change. The earlier [forecast study](../missing-law/README.md) measured absolute error on a different task.

## When the same menu needs two different answers

Take target 180 and all settings from 50 through 103. The exact setting is 90 for doubling and 60 for tripling. The same argument works for all six multiples of six from 162 through 192. A policy with only the sizes has exactly the same inputs in the two populations. The probabilities it assigns to the two different correct choices add to at most one. **At equal population weights its mean exact-choice accuracy is at most 50%**, even with randomisation.

The second network gets past observations. It was trained on anonymous Gaussian pairs with random correlations and scales. It has 421 parameters and sees no size or growth law even in training. For each candidate it normalises the two histories by their root mean squares, processes each pair with shared weights, averages the representations and estimates the probability of agreement on a fresh pair. The training target is the measured sign agreement of that fresh pair. The candidate order is independently randomised per case and shared across the two populations. The check against cosine similarity uses the magnitude of the normalised dot product of the two histories.

### Exact settings chosen from 54 options

Every row contains 1,536 choices across the two equally represented populations. There are 128 independent cases per target and population. Rows for different history lengths reuse the cases. The shuffled control gives the network the target history from a different case.

| Repeats | Earlier pairs | Anonymous network | Correlation | Sign votes | Shuffled | Sizes only |
|---|---:|---:|---:|---:|---:|---:|
| 20 | 4 | 505 | 1,096 | 166 | 34 | 768 |
| 20 | 16 | **1,532** | **1,536** | 1,258 | 40 | 768 |
| 20 | 64 | 1,536 | 1,536 | 1,526 | 29 | 768 |
| 4 | 4 | 111 | 180 | 68 | 33 | 768 |
| 4 | 16 | **927** | **1,024** | 448 | 23 | 768 |
| 4 | 64 | 1,452 | 1,489 | 1,143 | 26 | 768 |

At the planned 16 pairs the network and correlation both found 1,532 cases under lower noise. Correlation alone found four. Under higher noise, both found 827, correlation alone 197 and the network alone 100. The two other neural initialisations found 1,536 and 1,531 under lower noise, 934 and 909 under higher noise.

**Direction after one new measurement.** At 16 prior pairs, the anonymous network predicted the latent sign correctly in 1,462 and 1,146 cases respectively. Correlation got 1,463 and 1,195. Even the known exact choice gave 1,463 and 1,277 because the new measurement itself is noisy. On the separate random-field test at 176, the anonymous network found 88 in 128 of 128 lower-noise and 81 of 128 higher-noise cases at 16 pairs.

**Information cost.** The anonymous policy requires a history including past measurements at the target. At 16 pairs this is 16 × 55 × 2 = 1,760 specimen-setting means per simulated archive, or 35,200 individual runs at 20 repeats. Only the next pair is limited to one selected setting measured on both specimens. The size-only network has no such test-time archive. The number of repeats and the noise per repeat change together. Neither the noise effects nor the costs should be extrapolated to other systems without testing.

## Evidence and reproduction

The design, plans, training code, [weights](data/model.json) and [size choices](data/choices.csv) were fixed on 23 December. Size choices were already inspected then. On 26 December the [scorer](score.py) evaluated the stored policies on new draws without retraining. The plans are local exploratory records. Dates are not externally certified. [Anonymous decisions](data/trials.csv.gz) include choices, orientations, measured changes and latent targets. The [summary](data/summary.json) includes all methods and the original bump counts.

From this directory, use Python 3.12 with assertions enabled for the standard-library recount.

~~~sh
python3 verify.py
~~~

The full replay trains all six fits in a temporary directory, recomputes the choices and compares all decisions and summaries. Tested on Linux with Python 3.12.3. Differences in numerical libraries or architecture can alter exact floating-point comparisons.

~~~sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python verify.py --full
~~~
