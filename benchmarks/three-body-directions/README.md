# Which way, or how far?

26 December 2026 · Three-body measurements following [the figure-eight pilot](../three-body/README.md)

**The fastest-growing direction remained a good guide to which direction to measure. What sometimes failed was asking about direction at all.** In one striking simulation a question about the size of a velocity error removed 75.40% of the forecast error. The best question about which side of the centre the error pointed to removed 1.07%. This example was selected after inspecting 2,304 comparisons. It was rare.

[Mathematical argument](mathematics.md) · [Initial design](plan.md) · [Later tests](followup.md) · [All results](data/summary.json) · [Numerical checks](crosscheck.py)

## One bit about the initial conditions

Two equal stars travel around their common centre. A third body of negligible mass moves up and down the perpendicular line through that centre. This is the [Sitnikov restricted three-body problem](https://sites.math.northwestern.edu/~clark/publications/sitnikov.pdf#page=1). Its [dynamics can be chaotic](https://people.math.harvard.edu/archive/118r_spring_05/handouts/sitnikov.pdf). For circular stellar motion the force is time independent, so the energy of the third body is conserved and the motion reduces to a one-dimensional energy integral.

Forecast the third body's **height and vertical velocity** at a fixed deadline. Around a nominal starting point, the possible errors initially lie on a circle in these two coordinates. There is one live measurement, with a yes-or-no answer. The value reported is the percentage reduction in mean squared error compared with predicting the same mean for everyone. We report fractions of variance throughout. The initial comparison uses all 512 possible starting headings to calculate the optimal forecast after each answer.

The previous pilot's question about coming close by a deadline eventually produced almost all yes answers. Forecasting the state avoids that issue. It changes both the objective and the observations. We used direct calculations here. No network was trained.

## What changes as trajectories separate?

We measured how strongly the dynamics amplify a very small initial disturbance over each forecast interval. The largest singular value of the derivative gives the largest amplification. Its leading input direction is the **fastest direction**. We tested the sign of a projection along that direction against every other centred line cut through the uncertainty ring.

At each deadline and each nonzero eccentricity, rank 48 starting points by amplification. Compare the lowest twelve with the highest twelve, pooling the three eccentricities equally. Each cell is a mean of 36 individual fractions. The groups can change with the deadline. The table uses the largest initial error radius, 0.02.

| Binary periods ahead | Best direction, low stretch | Best direction, high stretch | Fastest direction, high stretch |
|---|---:|---:|---:|
| 1 | 78.38% | 80.03% | 80.03% |
| 2 | 76.25% | 78.29% | 78.29% |
| **4, primary comparison** | **75.51%** | **62.25%** | **61.92%** |
| 8 | 68.22% | 42.85% | 41.92% |

The trend changed with the deadline. At four periods the mean gap between fast and optimal directions in the high group was just 0.33 percentage points. Yet optimising the direction still left a 13.26 point difference between groups. The high group had much more uncertainty. The best direction removed more error in absolute units there, 0.834 versus 0.0145, even though its **share** was lower.

* **Error size matters.** At four periods and radius 0.00001 the best directions removed 80.98% and 81.06% in the low and high groups. At radius 0.002 they removed 80.89% and 77.77%.
* **Excursions matter.** Excluding centres whose sampled heights exceeded five units in absolute value by four periods left 35 of 36 high cases. Their mean rose to 63.84%. All 36 low cases remained.
* **This alone cannot diagnose chaos.** At four periods the regular circular control also dropped from 76.46% to 72.96% at radius 0.02. The two nominal binary phases duplicate each other in this control. Ranking instead by growth rates over 64 periods gave 77.36% and 61.87% for the noncircular four-period forecasts. None of these finite-time comparisons establishes an asymptotic Lyapunov exponent or causation.

## Why the kind of question matters

For a linear forecast on a continuous uniform ring, we can [prove](mathematics.md) something stronger than the direction comparison. Even if we allow **every possible binary partition** of the ring, a sign along the fastest direction is optimal. The fraction of variance removed is 8/π² times the leading squared singular value's share of the sum of both squared singular values. A strongly stretched linear image approaches 81.06%.

Nonlinear motion can send opposite starting errors to similar futures. Every centred sign gives opposite answers at those two starting points. Their shared part cancels from the difference of the conditional forecasts. This yields an exact ceiling on all centred questions from the variance of half-differences between opposite points. A magnitude test instead groups opposite points together.

[Centre 184](data/example.csv) starts at binary apoapsis with eccentricity 0.35, height 0 and speed 1.25. Compare the future after four periods for 4,096 equally spaced errors of radius 0.02. A velocity deviation of more than 0.02/√2 in absolute value gives mean final height **7.59**. A smaller deviation gives **1.88**. The test only reads whether the initial velocity is outside the interval from about 1.23586 to 1.26414.

| One question on this refined ring | Error removed |
|---|---:|
| Is the initial velocity above its nominal value? | 0.40% |
| Best centred sign over all orientations | 1.07% |
| Best single straight threshold, allowed to move off centre | 32.31% |
| Is the velocity deviation large in either direction? | 75.40% |
| Best balanced magnitude question over all orientations | 75.41% |

![Grouping opposite velocity errors separates the two high arcs from the rest of the simulated heights](example.svg)

Only 10.36% of the forecast variance is in differences between opposite points. This caps every centred sign, including orientations between sampled headings. Optimising the translated line tested every contiguous arc of the finite ring. Magnitude requires a different sensor operation despite returning the same number of bits.

## How often does this help?

* On the [original Sitnikov grid](data/sitnikov.csv), the best balanced magnitude question beat the best centred sign **27 times out of 2,304**. In 14 cases it beat the entire odd-part ceiling. Two of the 27 wins occurred in the circular control. For a fixed velocity magnitude direction on staggered headings the count was 26.
* An exploratory check used **64 calibration simulations** per setting. We chose a cut and its two conditional forecasts on these alone. On 512 different headings, choosing between 32 signs and 16 magnitude questions improved 27 cases and left the others unchanged to numerical tolerance. The mean reduction relative to the calibration mean rose from 77.94% for signs alone to 78.23%. The selected example improved from 1.04% to 74.59%. This is transfer to new headings on the same circles. It does not establish performance on unseen systems.
* On [128 new centres](data/nearby.csv) near the chosen example, the fixed velocity magnitude test beat the best centred sign 82 times. Mean reductions were 28.71% and 14.10% respectively. When we spread the same uncertainty over a filled disc with the same maximum radius, the count fell to 57 and the means reversed to 18.68% and 26.80%. We set the threshold at the median absolute component for each distribution. The change also alters the typical error size. The follow-up centres were deliberately local.
* On the [original equal-mass figure eight](data/figure.csv), centred signs won all 216 comparisons. The largest gap between the fastest and best directions was below 0.025 percentage points. Here we perturbed only the third relative velocity and predicted the three planar positions. This is a separate transfer check with different coordinates and deadlines.

## A hierarchy in the measurements

One half-ring is the first level. Two opposite quarter-rings are the second. Keep doubling the number of alternating sectors. Each level reads one disjoint group of angular frequencies. [Successive pair averages and differences](mathematics.md) explain the rule and give an exact inverse. On the 512-point grid the first three levels won 2,277, 23 and 4 times respectively when all nine levels could compete. The remaining levels never won. All 511 signed vector contrasts together reconstructed the centred output in each simulation with maximum component discrepancy below 1.3 × 10⁻¹³. Knowing only the percentage improvement for each question would discard the vector contrasts.

The symmetry is a property of the observation. It requires no special force law. The dynamics determine how much of the output occupies each group. This distinguishes the mathematical identity from the empirical three-body result.

## Reproduce

[Methods and limits](methods.md) · [Full replay](study.py) · [Integrators](simulate.py) · [Geometry](geometry.py) · [Secondary analyses](followup.py)

Keep the sibling [three-body](../three-body/) folder for the previous reference trajectory. Tested on Linux x86-64 with Python 3.12, NumPy 1.26.4, SciPy 1.15.3, GCC 13.3, OpenMP and libquadmath.

```sh
python3 -m venv /tmp/directions-study
/tmp/directions-study/bin/pip install numpy==1.26.4 scipy==1.15.3
/tmp/directions-study/bin/python -B study.py --jobs 8
/tmp/directions-study/bin/python -B crosscheck.py
/tmp/directions-study/bin/python -B diagram.py
```

The first command after installation rebuilds the data and checks the five CSV files plus summary. Use `--write` only to replace local numerical records. The second command checks the linear formula, the finite inverse, Fourier groups, direct scoring, figure-eight derivatives and an independent integration in eccentric anomaly. This is an AI-assisted numerical study and mathematical note for review. No priority claim is made.
