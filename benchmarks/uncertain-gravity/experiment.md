# Predicting the effect of a wrong force law

[Results](README.md) · [Exact circular example](theorem.md) · [Run the tests](reproduce.md) · [Study decisions](plan.md)

The general experiment asks whether a preselected binary question can be answered on a single unknown target. We condition on known starting labels and exact deadlines. The reference reading comes from an independent copy prepared at one known label. The physical perturbation is common to the two copies. Their measurement errors are independent choices in the allowed balls, with no probabilistic assumption.

## 1. What changed in the equations

Write M = M₀ + t and solve E − e sin E = M. The binary half-separation is ρ = (1−e cos E)/2. Our benchmark uses the nominal acceleration and dimensionless height fraction

    f(t,z) = −z / (ρ² + z²)^(3/2),     s = z² / (ρ² + z²).

We first multiply f by 1 + δu. The binary motion remains prescribed. The change describes a synthetic error in the test body's dynamics, with |u| ≤ 1. We also vary eccentricity separately. The relative bound compares accelerations at the same time and height, with the multiplicative formula extending over zero force. It places no such bound on endpoint errors.

| Use | Variations | Number |
|---|---|---:|
| Initial library | Nominal plus u = (1−s)a + sb for all a,b = ±1 | 5 |
| Expanded library | Also ±cos M, ±sin M and eccentricity e ± δ(1−e)/4 | 6 more |
| Withheld coefficients | (±1,0), (0,±1), ±(0.35,−0.65) | 6 |
| Withheld shapes | ±(0.6 cos M + 0.8 sin M), ±cos(2M), ±[1−8s(1−s)] | 6 |
| Targeted stress | Two quarter-period sign histories from the first variations | 2 |

For the eccentricity perturbations, at fixed M,

    ∂ log ρ / ∂e = (e−cos E)/(1−e cos E)².

The numerator in absolute value is at most 1−e cos E by squaring. Thus |∂ log |f| / ∂e| ≤ 3/(1−e) away from z = 0. Integrating this bound gives absolute log change ≤ 3δ/(4−δ), which is below log(1+δ) for 0 < δ ≤ 0.001, using log(1+δ) ≥ δ/(1+δ). Both eccentricity variants therefore obey the same relative bound.

## 2. What a fixed line can do

Use the [preceding ten-start procedure](../predicting-robustness/mathematics.md) to nominate a starting half A. Its complement B is negative. The orientation stays fixed. The model supplies all endpoints Xᵢₖ for label i and scenario k. For the nominal model let R₀ be half the hull distance of A and B. Withhold if R₀ = 0. Otherwise set the requested noise budget ε = R₀/4. All distances refer to the original scaled height and velocity coordinates.

For a unit normal w put yᵢₖ = w·Xᵢₖ, hₖ = min over A of yᵢₖ, and lₖ = max over B of yᵢₖ. Every target projection may change by ε. A common threshold along this direction has signed allowance (min hₖ − max lₖ)/2. Its optimal intercept is the midpoint of those two endpoints. Strict classification requires an allowance greater than ε.

Pooling the positive states over all models and doing the same for the negatives gives the best common oriented line by the [convex hull argument](../predicting-robustness/mathematics.md). In contrast, computing a margin separately in each model and taking the minimum allows an observer who knows the law to rotate and move the line. The latter is an upper bound for the linear strategies here.

Two further lower estimates start with the nominal radius and subtract the maximum endpoint error, or the maximum remaining error after translating each scenario to the nominal centroid. The latter permits recentering with knowledge of that displacement. The data record both estimates. At 0.1%, only two nominal splits passed the first test on the eleven-model library. The median maximum endpoint error among the 1,263 positive cases was 20.06 times their nominal radius.

## 3. What one reference can do

Keep w at the optimal nominal normal. For a reference start j measure the same projection yⱼₖ. Subtract it from the target projection. Across all forecast models define

    Uⱼ = minₖ (hₖ − yⱼₖ),       Lⱼ = maxₖ (lₖ − yⱼₖ).

Choose the threshold (Uⱼ+Lⱼ)/2 on that difference. The signed allowance per reading is (Uⱼ−Lⱼ)/4. Both readings can move adversely so the difference can move by 2ε. The rule exhausts all starts and takes the largest allowance. A translation shared by all starts in a scenario cancels exactly.

If the same start always realises hₖ, it has Uⱼ = 0 and Lⱼ = −minₖ(hₖ−lₖ). Thus one reference already achieves **half** the worst known-model tolerance along this direction, even with arbitrary common translations. The same conclusion holds for an extreme on the negative side. In 848 of the 1,263 positive settings at 0.1%, a chosen nominal extremum on one side stayed extreme across the 11 models to absolute tolerance 10⁻¹¹.

**What interpolation protects.** An affine decision on the joint target and reference states that meets the budget at each scenario also meets it at every convex mixture of those states with the same coefficients on target and reference. Each noiseless signed score obeys the same linear inequality under the mixture. Force coefficients can interpolate without their trajectories being convex mixtures. The six withheld coefficient tests check this distinction numerically.

**Other sensor choices.** For comparison, let Hₖ be the projected reference, or one of the two raw coordinates for a designated reference. A free coefficient gives the normalised score

    (1−|γ|) yᵢₖ − γ Hₖ − t,       −1 ≤ γ ≤ 1.

Its noise cost is ε because the absolute weights sum to one. For fixed γ the best intercept t again bisects the two extremes. The resulting signed margin is

    minₖ,ₘ [(1−|γ|)(hₖ−lₘ) − γ(Hₖ−Hₘ)] / 2.

On either side of zero this is a concave minimum of affine functions. The code brackets a maximiser by the slope of an active function. Tests compare with exhaustive intersections of the upper and lower envelopes. The unit subtraction rule has γ = 1/2. In the 0.1% tests, optimising γ on the eleven models raised the projected reference acceptance count from 1,026 to 1,034. Against the 23 smooth scenarios the number of false assurances rose from 93 to 161. Fitting the precise movement in those eleven scenarios carried a cost.

## 4. Ignorance of when the force is wrong

Let each quarter-period b have an unknown relative perturbation δuᵦ, with |uᵦ| ≤ 1. The sequence is shared by all the starts. At most 32 entries are needed for eight orbits. Around the nominal flow the first variation of the projection is

    yᵢ(u) = yᵢ(0) + δ Σᵦ Kᵢᵦ uᵦ + higher-order terms.

For each start the derivative state satisfies ζ′ = ν, ν′ = f_z ζ + f 1ᵦ(t), with zero initial data. Here 1ᵦ selects a quarter and f_z = (2z²−ρ²)/(ρ²+z²)^(5/2). [flow.cpp](flow.cpp) differentiates the integrator's individual kicks. Each quarter stores its two-by-two state derivative and a column for the local forcing. Multiply the final normal backwards through these maps. The dot product with each local forcing column supplies K for that quarter.

For the linearised difference yᵢ − yⱼ the exact worst absolute change is

    δ Σᵦ |Kᵢᵦ − Kⱼᵦ|.

The triangle inequality gives the bound. Choose each sign to attain it. The same formula for an uncalibrated target uses Kⱼ = 0. If the two histories could be chosen independently, the corresponding penalty would be δ Σᵦ (|Kᵢᵦ| + |Kⱼᵦ|). This is why sensitivity in common can be more helpful than low sensitivity in isolation.

For each reference, lower every positive nominal difference and raise every negative nominal difference by its own worst change. Combine these extrema with the eleven smooth-model projections by taking the more adverse value on each side. Then choose the midpoint and maximise the allowance over references. For the no-reference option take the normal of the best pooled line and re-optimise its intercept on the enlarged set. This is an exact calculation for the stated direction and the **union** of the finite and linearised sets. It does not cover simultaneous sums of those errors. Nonlinear remainders are unbounded by this calculation.

In the 0.1% panel 681 settings cleared the budget using reference subtraction with the time test. For these selected references, allowing fully independent time histories would leave **zero** clearances above budget in the first-order calculation. That comparison holds the rules fixed. It does not rule out other instruments or policies.

## 5. What was tested

Both policies first try the common orientation with its corresponding intercept. If it fails they try one reference, then withhold. In each case select the most vulnerable label by its first-order signed clearance, using the proposed reference for a withheld view as a diagnostic. For each quarter choose the sign giving that label the largest movement towards the wrong class. [score.py](score.py) reruns both sign sequences through the nonlinear system with the discontinuities aligned to step boundaries. Both policies face the same set of 25 trials per setting. A failure means a wrong answer is possible within the noise allowance. The errors are bounded analytically on the computed states, without random noise draws.

| Positive nominal settings meeting the requested budget | 0.01% | 0.1% |
|---|---:|---:|
| Separate line per model, 11 forecast models | 1,263 | 1,239 |
| Best single oriented line, 11 forecast models | 551 | 25 |
| Separate line per trial, all 25 trials | 1,261 | 1,036 |
| Best single oriented line, all 25 trials | 475 | 21 |
| Nominal normal with freely chosen threshold per trial | 1,181 | 840 |
| Successful decisions with the time test | 1,155 | 666 |

For the 0.1% test the basic policy's 454 false assurances included 153 settings where some trial defeated even the best line at the requested precision. Of the 19 misses with the time test, none had this property. Nine settings had their worst case at twice the orbital frequency, seven under the quadratic shape in s and three under the other policy's chosen history. These 19 views came from nine centres. Five misses remained among 479 decisions even when requiring the selected allowance to exceed 1.5 times the target.

At 0.01%, of 1,155 successful time-aware decisions, 446 used a common line and 709 used a reference. In 686 of those 709, pooling all test cases ruled out a fixed oriented line. At 0.1% the corresponding successful counts were 17, 649 and 646. These statements are about a finite set of simulated laws and an oriented classifier on one observation. The [separate theorem](theorem.md) rules out even nonlinear decisions in one continuous family.
