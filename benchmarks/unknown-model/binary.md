# The eccentric three-body experiment

[Study](README.md) · [Endpoint proof](endpoint.md) · [Interval checks](eccentric.py) · [Choose a reading](reproduce.md) · [Data](experiment.md)

## What can the target itself tell us?

Take the [earlier circular experiment](../latest-reading/finite.md) and allow an unknown binary eccentricity from 0 to 0.0214 and **any** starting phase. Keep the 0.1% multiplicative force error of that experiment. Give the observer an independent calibration of the initial centre to within h/20. Here the background equation is known up to parameters. The [more general theorem](theorem.md) allows entire unknown functions and uses an additive error. The numerical limits of the two studies should be kept separate.

**Working result.** The supremum of useful times for one earlier target reading lies in **[0.0093996, 0.0094000]** when the orbital period is 2π. The gap between the bounds is under 0.0043% of the upper time. The earlier observation can succeed alone. From the upper time, even the full noisy early state and the exact final target state allow opposite answers. This assumes the binary phase is unobserved, with no separate reference flights. At 0.0094, 0.0095 and 0.00952 a single bit from the binary makes one target projection sufficient again.

The proof combines analytic inequalities and interval arithmetic. It awaits independent review. The eccentricity cap is a test case chosen during exploration near the crossover at 0.0094. It has no special status as an astronomical constant.

## 1. Observations and dynamics

Use the 256 [catalogue starts](theorem.md) at heights C + r cos θⱼ and velocities r sin θⱼ. The decision is the sign σ of cos θⱼ. The half-gap h = r sin(π/256) is approximately 1.22715382857 × 10⁻⁷. The largest initial speed is U = r cos(π/256). Assume |C−z*| ≤ h/4, z* = 1/√8, and the centre report Ĉ satisfies |Ĉ−C| ≤ h/20. At T = 2π the target's height and velocity are known exactly. Schedule one earlier measurement before seeing the target, a unit projection of height and velocity with absolute error at most h/4. The negative result grants both early coordinates with a joint Euclidean error at most h/4. A clock allowance is included only in the positive schedules. Exact timing is among its possibilities.

Use the following dimensionless prescribed binary and test particle, with initial eccentric anomaly φ unrestricted.

    E(0) = φ,           E′ = 1/(1−e cos E),     0 ≤ e ≤ 0.0214,
    a = (1−e cos E)/2,  a′ = e sin E/(4a),
    F = −z/(a²+z²)^(3/2),       z″ = F (1+η),       |η| ≤ 0.001.

Here a is half the binary separation. The correction can be piecewise continuous in time. The small body moves along the perpendicular axis. This is an idealised restricted three-body model. The two possible worlds in a counterexample may have different parameters. No direct observations of the binary are initially supplied.

## 2. A schedule that works for every phase

Write ℓ = t/2, n = √(1+ℓ²). Read m = (z−ℓv)/n with error h/4. Compare it with

    Ĉ/n + q h.

A higher reading means the target started above the true centre. A lower one means below. The following choices allow the stated absolute timing error. The coefficient and threshold stay fixed if the clock slips.

| Scheduled t | q | Clock error | Lower bound on margin / h before clock error |
|---:|---:|---:|---:|
| 0.00939 | 0 | 2 × 10⁻⁹ | 0.0006 |
| 0.0093995 | 0.000185 | 4 × 10⁻¹¹ | 0.000012 |
| 0.0093996 | 0.000185 | 6 × 10⁻¹² | 0.000002 |

The small offset balances the unequal worst backgrounds for the two signs. These extreme precision requirements apply to the simulated units. The [calculator](observer.py) checks a selected schedule, including rounding the comparator.

### What the interval calculation proves

Use the zero-integral kernel of [the general proof](theorem.md). Put u = tx. Differentiating the background along the true path gives

    F′ = [3az a′ + (2z²−a²)v] / (a²+z²)^(5/2).

For each σ, a lower bound on the signed margin divided by h, before the threshold shift, is

    (0.95 h − Ut/2)/(nh) − 1/4
    − t³ σ ∫₀¹ x(1−x) F′(tx) dx / (2nh)
    − 0.001 t² ∫₀¹ |1/2−x| |F(tx)| dx / (nh).

Subtract σq to include the shift. Both integrals use the **actual disturbed path**. This follows by bounding just the explicit correction term in the projection identity. We never differentiate η. For the two most difficult starts with extreme centres specified below, adverse reading error and η = −0.001 σ sign(u−t/2), the expression is an equality when Ĉ = z*.

Here is how [eccentric.py](eccentric.py) encloses the integrals.

1. Up to 0.011491, the whole trajectory stays in |z−z*| ≤ 0.00025. Within this tube and even for e up to 0.04 we have 1 < |F| < 2. The integrated displacement bound r+h/4+Ut+1.001t² prevents a first exit.
2. For each box of eccentricities and phases use 1/(1+e) ≤ E′ ≤ 1/(1−e) and then the interval for a to refine the speed. Bound the full acceleration on the tube by an interval I. For times in each subinterval use z ∈ z(0)+v(0)u+Iu²/2 and v ∈ v(0)+Iu. Bound F and F′ by interval operations on those ranges. For the positive result bound all starting heights and velocities at once.
3. Multiply the enclosures by exact polynomial integrals of the two nonnegative weights on each subinterval. The split at 1/2 handles the absolute value. Use outward-rounded real balls. Keep a parameter box only when both signed lower bounds exceed the stated slack. Otherwise split it and repeat. The calculation covers the continuous rectangle. The last row uses 3,415 accepted boxes.
4. With clock tolerance Δ, subtract at most (U+2.002(t+ℓ+Δ))Δ/n. The interval code checks this cost and the displayed comparator precision against the slack.

## 3. One more bit from the binary

Consider an instrument reporting just the sign of a noisy estimate of **a′(0)**. Its positive report means the binary is moving apart. Its negative report means the binary is moving together. At zero either report is allowed. The error bound is on the estimate of the rate before taking its sign.

| t | q if apart | q if together | Rate error at most | Clock error | Margin / h before clock error exceeds |
|---:|---:|---:|---:|---:|---:|
| 0.0094 | −0.012 | +0.012 | 0.001 | 10⁻⁸ | 0.004 |
| 0.0095 | −0.014 | +0.014 | 0.0002 | 5 × 10⁻⁹ | 0.0015 |
| 0.00952 | −0.0145 | +0.0145 | 0.00002 | 3 × 10⁻¹⁰ | 0.0001 |

Increasing separation usually makes the negative acceleration weaker, lowering the projected reading through the F′ term. Decreasing separation tends to do the reverse. The sign of a′ is enough to shift the comparator usefully. The proof uses the full F′, including the velocity term. In each parameter box retain every report compatible with the rate interval and the specified error. Require both decisions to be safe wherever both reports are possible. The 0.0094 schedule takes 58 boxes. It tolerates a wrong sign close to a turning point and covers the circular case where the true rate is zero.

At each of these three times the next section rules out zero extra information. A binary message is therefore minimal in alphabet size, with the given centre calibration, target precision and scheduled observation. Measuring a rate may itself require several raw samples. We have no optimality result for the latest time attainable with one bit.

## 4. Why the missing phase can erase the answer

Use the positive label 192 with C = z*−0.05h and negative label 64 with C = z*+0.05h. They have initial heights z* ± 0.95h and velocities ∓U. Both admit the centre report z*. Give the two binaries the same eccentricity e = 0.0214 but phases

    φ₊ = 1.212 + ξ,           φ₋ = 5.086 + ξ.

Choose η = −0.001 σ sign(u−t/2) in each world until the reading. Let y and y′ be the half differences of height and velocity at that time. The two exact signed expressions of section 2, averaged and increased by 1/4, give

    S = (y−ℓ y′)/(nh).

We need more than a small projection to defeat arbitrary sensors. Select ξ to make the **perpendicular difference** vanish. The required equation is

    D = (y′+ℓy)/(n²t) = y′/t + h S/(2n) = 0.

Compute y′/t as −U/t plus half the difference of the mean total accelerations. The same interval quadrature encloses the means with constant weights on each half. For each row below the calculation shows D < 0 at the left phase shift and D > 0 at the right one, uniformly over the whole time interval. The bound on |S| holds throughout the whole rectangle of shifts and times.

| Time interval | ξ interval | Subintervals | Upper bound on abs(S) |
|---|---|---:|---:|
| 0.0094 to 0.0094002 | 0.00476 to 0.00492 | 256 | 0.249996 |
| 0.0094002 to 0.009402 | 0.0044 to 0.0053 | 64 | 0.249989 |
| 0.009402 to 0.00941 | 0.0038 to 0.0062 | 32 | 0.249816 |
| 0.00941 to 0.0095 | 0.0025 to 0.007 | 16 | 0.248986 |
| 0.0095 to 0.011491 | −0.004 to 0.010 | 16 | 0.248225 |

For each scheduled time, continuity in ξ gives a zero. At that phase the half distance of the two full states is h|S| < h/4. The early instrument can report their common midpoint, defeating every choice of unit projection and every subsequent decision function. The construction may use a different pair for each scheduled time.

**The final observation requires a separate argument.** Setting η to zero afterwards generally leaves a measurable difference at T. The [continuation proof](endpoint.md) constructs allowed later disturbances making both final coordinates exactly equal for every row. The binary phases remain different. A report about the binary itself can distinguish these worlds.

From 0.011491 through T the [earlier circular impossibility proof](../latest-reading/finite.md) already supplies overlapping early readings and identical final states. Its eccentricity zero and common centre z* are allowed here. Together these arguments cover every time from 0.0094 through the final observation. They establish a deadline for a guaranteed decision. Particular histories can remain distinguishable much longer.
