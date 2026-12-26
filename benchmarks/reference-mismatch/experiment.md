# What the equations predict before a measurement

[Overview](README.md) · [Study record](plan.md) · [Reproduce](reproduce.md) · [Tables](data/)

Three numerical checks explore different questions. The first two illustrate proofs. The third uses a separate decision rule on harder trajectories and can give false assurances. All observations are simulated.

## A. Circular boundary pair

[Circular proof](theorem.md) · [Calculation](circular.py)

For the example with 256 starts, take the negative target label 64 and the positive reference label 63. Increase the target force by 1,000 ppm and the reference force by 930 ppm, both constant. After accounting for possible measurement errors, the [previous decision rule](../uncertain-gravity/theorem.md) has negative signed clearance. The new one remains positive. Here are the signed scores in units of the initial boundary height, using the lower end of the noise bracket to demonstrate failure of the earlier rule and the upper end to test the new rule.

| Difference with target held at +1,000 ppm | Earlier projection and weight | New projection and arc choice |
|---:|---:|---:|
| 0 ppm | 0.25554 | 0.65095 |
| 70 ppm | −0.00366 | 0.37972 |
| 100 ppm | −0.11475 | 0.26345 |
| 160 ppm | −0.33694 | 0.03088 |

This numerical example gives a failure of a particular earlier rule. It sets no sharp threshold for that rule.

Now take the two experiments in section 4 of the proof, which have a cap of 164.92947456… ppm. The midpoint readings below work in either experiment. Values are rounded.

| Channel | Positive experiment (height, velocity) | Negative experiment | Possible shared reading |
|---|---|---|---|
| Target | (−4.71532894, 7.16851379) | (−4.71787030, 7.15802097) | (−4.71659962, 7.16326738) |
| Reference | (−4.71206345, 7.18859662) | (−4.70950520, 7.19906742) | (−4.71078432, 7.19383202) |

Multiply every entry by 10⁻⁵. The distances from the respective midpoints were 99.714% and 99.553% of a conservative lower bound on the allowed error. The calculation used the nonlinear equation and restarted integration at every sign change. The proof of overlap uses explicit error estimates, independent of this solver.

## B. Three moving centres

[Moving-centre proof](moving-centre.md) · [Calculation](scaling.py) · [36 tests](data/scaling.csv)

Start the binary at pericentre. Use one full period, s = sin(π/N), r = s², δ = s^(5/2) and N in {256,512,1024,2048}. For each centre solve the nominal trajectory and its variational equation once. The projection w is chosen from this calculation alone. For the coefficient d and a time pattern h = sign(w·k), the endpoint residual satisfies

    e = J e₁ − d K h = 2σ w.

This identity both attains the maximum in the [limit formula](moving-centre.md) and provides a check on the optimisation. Indeed the projection along w gives equality. For any other unit vector u, the decomposition J e₁ = d K h + 2σ w gives u·J e₁ ≤ d G(u) + 2σ. Numerically we solve for the angle making the residual parallel to w. The integral uses a primitive of the force response between sign changes. Solve for b constant on twelve equal intervals of eccentric anomaly with K b = −e/2.

Now simulate two experiments with opposite boundary labels, using a known positive boundary start for the reference. Divide each pair's endpoint distance by **twice** its allowed error from the full nominal ring. A ratio ≤ 1 in both channels allows identical noisy observations. For N = 2,048 the table shows the larger ratio in each test.

| Binary eccentricity | Central height and velocity | Predicted d | At d | 1.02d by amplitude | 1.02d by timing |
|---:|---|---:|---:|---:|---:|
| 0 | 0.09, 0.71 | 0.226839 | 1.000161 | 0.873159 | 0.965324 |
| 0.20 | 0.13, 1.05 | 0.502855 | 1.000735 | 3.192024 | 0.923803 |
| 0.33 | −0.16, 1.38 | 0.804320 | 1.001236 | 8.477547 | 0.814543 |

The actual mismatch allowance is the column coefficient times rs. The prediction at d is **contact** in the limit. All six channel ratios were within 0.13% of 1 on the finest grid. This compares the constructed pairs with the noise scale. It does not measure the exact finite optimum.

### Why spending more can make a particular pair easier to tell apart

Take the reference and target profiles below in that order, multiplied by ±rs according to the experiment.

* At the boundary use b and b − d h.
* For the amplitude test, substitute 1.02d for d. Rebalance b to split the new residual equally between the two channels. The change in endpoint separation need not follow the direction of e. It can overshoot the region of overlap.
* For the timing test, return to the original b and h. Use (1−τ)b and (1+τ)b − d h, with τ = min(0.99, 0.01d/‖b‖∞). The difference in the profiles is now 2τ b − d h, whose magnitude never exceeds 1.02d. Because 2K b = −e, the leading residual becomes exactly (1−τ)e.

The third construction gave overlap in both channels for all twelve centre and grid combinations. A larger set of allowed histories can only make guaranteed classification harder. One chosen pair can move farther apart as its amplitude grows. Timing here means redistributing the correction over the orbit. The observation time stays fixed.

## C. Fixed decisions in wider simulations

[Prediction code](wider.py) · [Additional challenges](pooled.py) · [Independent checks](checks.py)

We drew 128 fresh centres, 64 from each of two ranges, with three ring radii and four deadlines per centre. The resulting 1,536 settings include correlated observations of the same physical systems. Use the [earlier planner](../uncertain-gravity/experiment.md) with 1,000 ppm force uncertainty and nominal noise allowance R₀/4 per channel. This planner chooses a labelled semicircle, its nominal normal and possibly a reference and threshold. Here the division can be rotated relative to the height axis. The reference rule subtracts one fixed projection with unit weight. It uses neither the circular arc adjustment nor the moving-centre optimum.

| Planner outcome | Standard | Wide | Total |
|---|---:|---:|---:|
| No nominal gap | 7 | 298 | 305 |
| Positive gap, withhold | 371 | 153 | 524 |
| Use a fixed line alone | 0 | 26 | 26 |
| Request a reference | 390 | 291 | 681 |

We test the last group. There are no scores here for the 26 decisions without a reference. None of the other 829 settings is counted as a successful decision.

### Exact mismatch cost for the linear approximation

The target and reference multiplier errors u and v are constant within each quarter of a period. They can change independently between quarters, subject to

    |u|, |v| ≤ δ,     |u−v| ≤ D ≤ 2δ.

Let a and b be the derivatives of the two projected endpoints with respect to that quarter's fractional force change. The largest possible change in a u − b v is

    (δ−D/2)|a−b| + (D/2)(|a|+|b|)
      = δ|a−b| + D × min(|a|,|b|) if a and b have the same sign,
      = δ|a−b|                    otherwise.

For a proof, with opposite signs choose the common extreme. With like signs factor out the common sign and, if |a| ≥ |b|, write the expression as (|a|−|b|)u + |b|(u−v). Both terms attain their separate bounds at u = δ, v = δ−D. Exchange the roles with signs reversed if |b| is larger. A simultaneous sign reversal handles the other extreme. The formula also covers zero derivatives.

This gives a direct physical quantity. A time interval costs extra only to the extent that the two responses had been cancelling each other. Equal, large responses give excellent protection against shared error and high sensitivity to a mismatch.

Sum over quarters. For target i and chosen reference j let Aᵢ be the sum of absolute derivative differences and Bᵢ the sum of the same-sign minima. Write yᵢ for the nominal projection, t for the fixed threshold, lᵢ for the desired sign and ε for the allowed error on each reading. The remaining signed clearance is

    mᵢ − D Bᵢ,       mᵢ = lᵢ(yᵢ − yⱼ − t) − 2ε − δ Aᵢ.

Thus the first linear failure occurs at the smallest mᵢ/Bᵢ over Bᵢ > 0, if this lies within [0,2δ]. All 681 initial proposals had positive mᵢ and a limit inside that interval. The forecast requires no readings of the perturbed systems. The integrator supplies nominal sensitivities by propagating the endpoint normal back through the quarter transitions.

### Tests after freezing the predictions

We recorded the proposals, limiting labels and history signs [before scoring](plan.md). For the limiting label at half, one and one and a half times the predicted cap, take a pair of histories attaining its worst linear change. At zero take the label with the smallest shared clearance. Integrate the full nonlinear equation under each pair, evaluate **every** target label and keep the smallest signed clearance after allowing for noise. A single nonpositive result fails the setting.

The primary test uses one selected pair at each cap. Those pairs may challenge different labels. After seeing the results we added a nested comparison. At each cap retain the nominal trajectory, every planned pair whose requested budget is within that cap, and their simultaneous sign reversals. This includes proposals from the 160 ppm comparisons when eligible. The collection of tests can now only grow as the cap increases.

| Cap for each original rule | Primary passes | Expanded passes | Expanded failures |
|---|---:|---:|---:|
| Shared force | 679 | 679 | 2 |
| Half its prediction | 681 | 679 | 2 |
| Its prediction | 371 | 341 | 340 |
| 1½ times its prediction | 2 | 1 | 680 |

The two failures at zero are standard row 21 and wide row 26, indexed from zero. They persist in the expanded results. A first-order formula cannot guarantee the nonlinear answer. The only survivor at 1½ times its prediction is wide row 206. Survival in a finite collection of trials provides no universal guarantee.

### How different are the predicted tolerances?

| Panel | Radius | Reference settings | Median predicted cap in ppm |
|---|---:|---:|---:|
| Standard | 0.00001 | 131 | 0.01771 |
| Standard | 0.002 | 131 | 3.622 |
| Standard | 0.02 | 128 | 38.52 |
| Wide | 0.02 | 144 | 69.90 |
| Wide | 0.05 | 107 | 200.76 |
| Wide | 0.10 | 40 | 355.03 |

For the 125 standard centre and deadline combinations calling for a reference at all three radii, a 200-fold increase in radius from 0.00001 to 0.002 gave a median 201.6-fold increase in predicted tolerance. This is a comparison of forecasts. The fixed allowance, chosen reference and changing ring geometry differ from the hypotheses in the moving-centre limit.

### Could we rescue the decision at 160 ppm?

Keep the measurement direction fixed. First retain the rule, then allow the best new threshold at the original reference, then search all possible reference starts for the best threshold and reference. The planner maximises the smallest predicted clearance under the quarterly model and the eleven original planning scenarios. For each design replay its worst predicted quarterly pair at 160 ppm. The expanded column compares all designs against the same admissible collection of quarter histories and their reversals.

| Permitted adjustment | Predicted passes | Primary passes | Expanded passes |
|---|---:|---:|---:|
| Keep the original rule | 113 | 113 | 112 |
| Adjust threshold | 115 | 115 | 115 |
| Adjust threshold and reference | 116 | 116 | 116 |

The original rule gave a false assurance at wide row 216 and a false rejection against its own challenge at wide row 448. The expanded set defeated row 448 as well. All 112 expanded passes persisted under both adjustments. Recentring rescued three settings and changing the reference rescued one further setting, despite a change of reference in 424 proposals.

The linear support calculation agreed with 10,240 cases of explicit vertex enumeration. A separate adaptive integrator checked 43 distinct selected nonlinear comparisons, including the exceptions and cases nearest the decision threshold. All agreed on pass or failure. The maximum change in clearance divided by 2ε was below 7.6 × 10⁻⁷. The checks concern numerical agreement on selected cases. They do not bound the untested histories.
