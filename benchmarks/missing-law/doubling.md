# Which reading can expose a hidden change?

[Main experiment](README.md) · [Measurement plan](relation-plan.md) · [Decision plan](gate-plan.md)

Suppose we want the mean log reading at 176. Two experiments cost the same. One measures 96, a setting that worked well in our earlier benchmark. The other measures 88, exactly half the target. Here is an example with three possible systems and no noise.

| System | 8 | 16 | 32 | 64 | 128 | Extra at 96 | Extra at 88 | Target at 176 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lower | 3.25 | 3.5 | 4 | 5 | 7 | 6 | **5.25** | **7.5** |
| Smooth | 3.25 | 3.5 | 4 | 5 | 7 | 6 | **5.75** | **8.5** |
| Higher | 3.25 | 3.5 | 4 | 5 | 7 | 6 | **6.25** | **9.5** |

The systems also agree at 10, 12, 20 and 24. Every one obeys the same rule. **Double the input, double the reading and subtract three.** The reading at 88 settles the target in one step. An arbitrarily precise reading at 96 leaves all three possibilities open.

## An exact minimum for a class of functions

Write M(x) for the population mean of log observations at positive x. Assume that for every positive x

    M(2x) = q M(x) + c,    q > 0.

We supply the form of this rule. The coefficients may be unknown. Assume the observations include a triple x, 2x, 4x with M(2x) different from M(x). Subtraction determines both coefficients.

    q = [M(4x) − M(2x)] / [M(2x) − M(x)]
    c = M(2x) − q M(x)

Two settings belong to the same class when their ratio is an integer power of two, allowing negative powers. For integer settings this just means **remove every factor of two and compare the odd parts**.

| Settings | Odd part | Consequence |
|---|---:|---|
| 8, 16, 32, 64, 128 | 1 | Learn the rule on this sequence |
| 12, 24, 48, 96, 192 | 3 | One exact value determines the others |
| 10, 20, 40, 80, 160 | 5 | Another sequence already represented |
| 11, 22, 44, 88, 176 | 11 | The original measurements miss this entire sequence |

**Claim.** For finitely many exact measurements and finitely many targets, among all continuous M satisfying the rule, the minimum number of additional exact settings needed in the worst case is the number of distinct target classes yet to be observed. Assume one can measure at least one point in each missing class. If measuring a target directly is forbidden, another member of its class suffices.

**Sufficiency.** One value determines the next by the rule and the preceding one by subtracting c and dividing by q. Iterate in both directions. One new value therefore covers its whole class.

**Necessity.** Suppose a target t lies in a class that the observations miss. Set β = log₂ q. For any continuous function P with period one, adding

    H(x) = (x/t)^β P(log₂(x/t))

to M preserves the rule because H(2x) = q H(x). Each measured point gives a nonzero fractional part of log₂(x/t). There are finitely many. Choose P equal to one at zero, with support so close to the integers that it vanishes at all those fractional parts. Then H is zero at every measured point and H(t) = 1. Arbitrary multiples give identical evidence and different values at t. This also works for β = 0.

If a deterministic adaptive policy finishes with even one target class untouched, apply the same construction to the finite list it actually queried. Its entire transcript is identical on the altered function, so it must fail on at least one of the two. This proves the lower bound. A policy with measurements restricted to classes missing a target cannot give an exact guarantee for that target.

The ambiguity even persists for real analytic functions on the positive axis. For fractional parts r in the finite list, use the product of sin²(π(u − r)) / sin²(πr) as P(u), with the empty product equal to one. Stronger assumptions can remove the ambiguity. In particular, a known global smooth power formula with only a few parameters does not have this freedom.

## Where the doubling rule comes from

For the growth laws in the [main study](README.md), M is either affine in log x or affine in x raised to an exponent β. In either case the differences D(x) = M(2x) − M(x) obey D(2x) = 2^β D(x). Thus a noiseless nonconstant triple recovers β with a single ratio, independently of level and growth. The [numerical checks](audit.py) cover 2,103 ratios on the exponent grid.

The reverse inference has a gap. A fixed doubling ratio need not imply a global smooth power law. When q differs from one, subtract the fixed point c/(1 − q) and divide by x^β. What remains is unchanged by doubling, so as a function of log₂ x it is periodic with period one. When q = 1, subtract c log₂ x to obtain the same conclusion. This freedom explains why extremely good fits on one sequence of doublings can fail on another.

On noisy data, ratios of differences with a small denominator can be unstable. The experiments below fit a slope and offset from several pairs. They do not assume that a finite sample proves a global doubling rule.

## Constructed alternatives and the cost of noise

For the worked example take M₀(x) = 3 + x/32. For the simulations use the random in-pair mean M₀ of the main experiment. Add or subtract the same displacement

    d = distance from log₂(x/88) to the nearest integer
    H(x) = 0.5 (x/88)^β max(0, 1 − (d/0.10)²)².

This displacement vanishes at every original setting and at 96. It is 0.5 at 88 and 0.5 × 2^β at 176. It is deliberately chosen to test a blind spot. Real systems need not have this structure. We imposed no monotonicity constraint on the modified curves.

### First test with 2,400 matched triples

Each triple shares level, growth, law and noise between its smooth, lower and higher versions. The six observed doubling pairs are 8→16, 10→20, 12→24, 16→32, 32→64 and 64→128. Fit an ordinary least-squares line predicting the second reading from the first across these six pairs. Apply it to the measurement at 88. This procedure has no input describing the hidden displacement. Both axes are noisy and these pairs share points. No optimality of least squares is assumed.

The table gives mean absolute prediction error on a new mean log reading at 176. Each row uses the same number of settings. The two hidden signs are averaged **within** each triple. Each noise regime has 1,200 triples. Lower is better.

| Prediction method | Hidden, 4 repeats | Hidden, 20 repeats | Smooth, 4 repeats | Smooth, 20 repeats |
|---|---:|---:|---:|---:|
| Better original candidate with 96 | 1.212 | 1.167 | 0.453 | 0.104 |
| Free exponent with 96 | 1.260 | 1.167 | 0.727 | 0.178 |
| Better original candidate with 88 | **1.028** | 0.939 | 0.455 | 0.104 |
| Free exponent with 88 | 1.481 | 1.386 | 0.701 | 0.171 |
| Doubling rule with 88 | 1.229 | **0.329** | 1.178 | 0.312 |

On the hidden changes the doubling rule improved over the original pair at 96 in 1,196 of 1,200 lower-noise triples and 675 of 1,200 noisier triples. Against the pair at 88 the counts were 1,168 and 524. The noisier regime shows why counting wins and measuring error answer different questions. The rule lost enough on some cases to increase its mean error against both pair forecasts.

The network raised just 16 initial alarms across the 2,400 smooth systems. The very same 16 fired on each hidden sign. There was no information to distinguish them. [Simulation](relation.py) · [All results](data/target.json) · [Matched observations and forecasts](data/target.csv.gz)

### Second test with 2,400 fresh triples

A new experiment asked when to trust the doubling forecast. Everyone measures 88. Compare the frozen network, with the final features recomputed at 88, against a test of how surprising the reading at 88 itself is. For each candidate separately, fit on the first nine settings and predict 88. Divide the absolute error by its estimated standard error, including uncertainty from estimating level and growth. Take the smaller of the two scores. A large value means **both** candidates missed this particular reading. Both detectors get separate new calibration data with a 1% false-alarm budget and a single decision. The network weights stay fixed.

If the detector fires, use the doubling prediction. Otherwise use the better original candidate after refitting with 88. Each hidden count covers two signs from 1,200 matched triples per regime. The signs share noise and are dependent. The last four columns are mean absolute errors at 176.

| Regime and truth | Network alarms | Targeted alarms | Always pair | Always double | Network chooses | Targeted test chooses |
|---|---:|---:|---:|---:|---:|---:|
| 20, hidden | 126 / 2,400 | 2,065 / 2,400 | 0.939 | 0.309 | 0.924 | 0.411 |
| 20, smooth | 4 / 1,200 | 6 / 1,200 | 0.100 | 0.292 | 0.101 | 0.101 |
| 4, hidden | 16 / 2,400 | 226 / 2,400 | 1.026 | 1.241 | 1.030 | 1.067 |
| 4, smooth | 3 / 1,200 | 13 / 1,200 | 0.450 | 1.196 | 0.452 | 0.471 |

At lower noise the targeted decision cut hidden-case error by **56.2%** relative to always using the original pair, while smooth error moved from 0.1001 to 0.1009. At higher noise it made both groups worse. Repeats and per-run noise change together here, so their effects cannot be separated.

The ratio, measurement choice and rule for acting were supplied by the researchers. The frozen network largely missed this new kind of failure even after an informative reading. Whether a learner can find the relation and choose the informative setting by itself remains open.

[Decision code](gate.py) · [Results and thresholds](data/gate.json) · [Case records](data/gate.csv.gz) · [Back to main experiment](README.md)
