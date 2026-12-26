# Can the instrument recognise that its model might be wrong?

[Overview](README.md) · [Definitions and deadline proof](theorem.md) · [Calibration](calibration.md) · [Numerical checks](experiment.md)

Suppose the investigator wants two guarantees.

1. Always answer correctly when the normal assumptions hold.
2. If the force changes faster than expected, either answer correctly or decline.

There is a limit even to this weaker requirement. We can locate it by making a lawful flight and an unexpected flight give the same observations.

Use the calibrated case d = 0.05, k = 0.25 and t = 0.0094. The ordinary model allows either a rate bound of 0.04 or a fixed position law with local slope bound 5. The wider class adds any background changing at a rate up to R along the target path. All other assumptions, including the early acceleration range, centre and noise bounds, remain in force. Assume exact timing until section 4. All rates are absolute acceleration changes per model time unit.

## 1. How much variation can one reading tolerate?

Let S be the signed difference between the observed unit projection of height minus half the elapsed time times velocity and the reported centre divided by n = √(1+t²/4). Write σ for the correct sign. From [the kernel argument](theorem.md),

    σ S ≥ (J* − J) t³/(12n),       J* = 12 H(t)/t³ ≈ 0.07070959677

for any rate bound J. Here H includes both measurement errors and the disturbance. For a position law the inequality holds with the **effective** rate Jₚ = K (U + Mt/2) ≈ 0.04708618, even if the instantaneous rate exceeds that value. It comes from the weighted integral.

For a rate-only family, J* is the sharp limit for always deciding at this time. Equality allows the symmetric construction of section 4 of the theorem with J = J*. Although the earlier uniform interval check stopped at 0.04, here b + J* t/2 < B is verified directly, and all the same contact and continuation arguments work. A larger family still contains this pair. An answer with no refusals can therefore become impossible well before the limit in the next section.

## 2. A rule that can decline

At the chosen time the smaller of the ordinary margins is

    m = (J* − Jₚ) t³/(12n) ≈ 0.0133242 h.

For the wider family, a reading of the wrong sign can have magnitude at most

    e = max(0, R − J*) t³/(12n).

Whenever e < m choose a threshold q with e ≤ q < m. Decline when |S| ≤ q, otherwise report the sign of S. Every ordinary case gets a correct answer. On the wider family every issued answer is correct, including answers far from zero when the sign would no longer be guaranteed for all flights. The rule need not identify the force.

It works for every R below

    2 J* − Jₚ ≈ 0.09433301670.

This is a sufficient limit. To show where all rules must fail we need a pair with one ordinary member. A pair of unexpected flights could simply be declined.

## 3. Two experiments no warning system can separate

First consider an ordinary class restricted to rate J = 0.04. For any R ≥ 2 J* − J ≈ 0.10141919355 there is an exact obstruction. With b = U/t − ε/(2n) and qᵤ = min(u,t) − t/2, take

    a₊(u) = −f + b + J qᵤ,
    a₋(u) = −f − b − (2 J* − J) qᵤ.

Their mean changes at rate |J−J*|. Their half difference b + J* qᵤ is exactly that of the symmetric construction. Use the same opposite disturbances and the same continuation for the half difference, letting the mean follow the average acceleration. References follow the mean by cancelling the two offsets. The first world is ordinary and the second is in the wider class. The observations can be identical. Replacing Jₚ by J in section 2 proves the converse, giving a sharp boundary for the rate-only question.

### An ordinary position law closes most of the gap

For the full ordinary class we can do better. Keep the same starts as in [section 4](theorem.md), the centre reading z*, and set

    g₁ = g − B − A,     g = 1.9984,      B = 0.001525,
    R₊ = 2 J* − K (U + g₁ t/2) ≈ 0.09447881543.

Prescribe the following accelerations along the two paths up to t.

    a₊(u) = −g + b + K [ U(u−t/2) + g₁ (u²/2−t²/6) ],
    a₋(u) = −g − b − R₊ (u−t/2).

Use disturbances ±A sign(u−t/2) for the two motions. Both background offsets from −g are bounded by B, as can be checked at the endpoints. The second flight violates the ordinary rate limit. Its initial velocity U also makes its initial change of acceleration faster than K U, ruling out an ordinary position law.

**Why is the first law ordinary?** The positive flight starts with velocity −U and has total acceleration ≤ −g₁. Thus its height z₊ decreases strictly, with speed ≥ U+g₁u. Define G₊(z₊(u)) = a₊(u) on the traversed interval. This is a well-defined fixed function of height. For any two times the change in acceleration is the integral of K(U+g₁u) between them, bounded by K times the height change in absolute value. Extend the law constantly on either side. It stays within B of −g and satisfies the position assumptions everywhere. It can be fixed before the flight by computing this path once.

**Why do the observations agree?** The nonconstant terms in each acceleration have integral zero. Their contributions to the projected half difference are

    −[K (U + g₁ t/2) + R₊] t³/24 = −J* t³/12.

With the same b and the same opposite disturbances, the half difference at t is therefore ε (1,−t/2)/n. The two experiments admit the identical noisy state at the midpoint. For later times continue the mean under −g and use the cubic in the theorem for the half difference. Keep G₊ fixed and freeze the other background at its value at t. The disturbances needed are at most B + 6h/25 < A. Every independent reference can follow the common acceleration −g. The exact final states agree.

Any procedure that must decide on the ordinary flight now gives a wrong answer on the other one. Declining would violate the first requirement. This argument allows the whole noisy early state and every separate reference of the stated kind. The same pair excludes later schedules as well.

Consequently the supremum of R for the two requirements, with the ordinary class allowing both types of law, lies between **0.09433301 and 0.09447882**. The relative gap is below 0.16%. We do not have the exact boundary for this union. More precise timing, another independent observation or a different assumption about the residuals changes the problem.

## 4. A schedule allowing for clock error

Set R = 0.09 and q = 0.012 h. Use the [calibrated schedule](calibration.md) with a tighter clock allowance of ±4 × 10⁻⁹. Keep the coefficient and comparator fixed. The timing cost in either direction is at most

    (U + M (t + t/2 + 4 × 10⁻⁹)) × 4 × 10⁻⁹ / n.

After including it, the wrong sign in the wider family has magnitude at most 0.011801 h and every ordinary magnitude exceeds 0.012403 h. This leaves room for the displayed threshold. The [interval checks](bounds.py) verify the inequalities. The [test](experiment.md) includes cases further outside the promise that give confident errors. The rule gives a guarantee conditional on bounds. It cannot diagnose every possible wrong model.
