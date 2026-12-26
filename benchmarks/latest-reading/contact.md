# An exact equation for the last useful time

[Overview](README.md) · [Finite bounds and instrument](finite.md) · [Numerical solution](contact.py) · [Inequality checks](bounds.py)

The interval in the finite study can be sharpened conceptually. The unknowns at contact are a time, a measurement direction and two force switching times. This proof reduces the optimisation over arbitrary force histories to four equations. The resulting decimal solution is numerical. The [earlier enclosure](finite.md) remains the rigorous numerical bound. Both arguments await independent review.

## 1. The equations

Use exactly the finite experiment and notation in [sections 1–2](finite.md). Let 0 ≤ ε ≤ 0.70h. Use the two starts with offsets (h,−U) and (−h,U). Write X₊ and X₋ for their physical states under the following profiles.

* For the positive start set η = +δ until time a₊ and −δ afterwards.
* For the negative start set η = −δ until time a₋ and +δ afterwards.

Along each solution define j starting at its switch a by

    j(a) = 0,     j′(a) = 1,     j″(u) = (1+η(u)) F′(z(u)) j(u).

This is the response to a unit velocity impulse at the switch. Solve

    j₊(t) − ℓ j₊′(t) = 0,
    j₋(t) − ℓ j₋′(t) = 0,
    [X₊(t) − X₋(t)]/2 = ε (1,−ℓ)/√(1+ℓ²).                           (1)

The last line is two scalar equations. Restrict 0.0066 ≤ t ≤ 0.014, 0 < ℓ < t−0.00001 and 0 < a₊, a₋ < t.

**Claim.** A solution exists, and its time is unique. This time is exactly the supremum of useful times for any choice of the earlier unit projection and any decision procedure in this experiment. At the time itself, two opposite answers can already share a reading. Even measuring the full earlier state with the same Euclidean error radius cannot improve that time.

At ε = h/4 the [numerical solution](contact.py) gives

    t ≈ 0.01149076535017,       ℓ ≈ 0.00899264422822,
    a₊ ≈ 0.00249812139268,     a₋ ≈ 0.00249812139352.

The two switches are extremely close. They are solved for separately. The deadline is where the best separation runs out. For a schedule use a slightly earlier time and the verified [instrument](instrument.py).

## 2. Why a single reversal suffices for each extreme

Fix t and 0 ≤ ℓ ≤ t−0.00001. We seek the minimum of z(t)−ℓ v(t) from the positive start and its maximum from the negative start. Put g(u,z) = (1+η(u))F(z). The short tube of [the finite proof](finite.md) gives

    |g_z| < K = 0.003,     |F″| < 30,      F < −1.

For any candidate profile let p solve the backward equation

    p″(u) = g_z(u,z(u)) p(u),       p(t) = −ℓ,       p′(t) = −1.

The identity p(a) = j(t)−ℓ j′(t) follows by differentiating p j′−p′ j. Integrating the backward equation twice gives

    max |p| ≤ t/(1−Kt²/2) < 0.015,
    |p(u) − (t−ℓ−u)| < 5 × 10⁻⁹,     |p′(u)+1| < 10⁻⁶.

Give the candidate its indicated single reversal at a. The map a ↦ p(a) is continuous because moving the switch by a small time perturbs the two integral equations continuously. At a = 0 it is positive and at a = t it is nonpositive. Choose a zero. At ℓ = 0 take a = t. For this trajectory p is strictly decreasing through its zero.

We now verify **global** optimality without assuming an optimal control principle. Consider any competing profile η̃ from the same start. Let ξ = z̃−z, Δ = η̃−η and M = ∫₀ᵗ |Δ|. The integral inequality for the two motions gives

    max |ξ| ≤ f t M /(1−Kt²/2) < 0.022 M       if M > 0.

Twice integrating by parts, with zero initial difference, gives

    ξ(t) − ℓ ξ′(t) = ∫ p Δ F(z̃) du + ∫ p E du,
    E = (1+η)[F(z̃)−F(z)−F′(z)ξ],        |E| ≤ 16 ξ².                  (2)

For the minimum, the first integrand is nonnegative everywhere. Before the switch p is positive, Δ ≤ 0 and F is negative. Afterwards the first two signs reverse. For the maximum the first integrand is nonpositive throughout. Its integral has magnitude at least 0.99 ∫ |u−a| |Δ| du since |p′| > 0.99. As |Δ| ≤ 2δ, at most M/2 of its mass can lie within M/(8δ) of a. Thus

    |∫ p Δ F(z̃) du| ≥ 0.99 M²/(16δ) > M²    for M > 0,
    |∫ p E du| ≤ 0.014 × 0.015 × 16 × (0.022 M)² < 10⁻⁵ M².

The second term cannot change the sign. This proves a unique extremising history up to changes on sets of measure zero. In particular the switch is unique. It depends continuously on (t,ℓ) by compactness and uniqueness of the zero.

The same two starts control all labels for this direction. For any fixed profile, take the difference of two trajectories. It solves a linear equation with the divided difference of g as coefficient, bounded by K. Its output difference is −p′(0) times the initial height difference plus p(0) times the initial velocity difference, with p defined using that coefficient. Both weights are positive by the displayed bounds. Among positive labels the chosen start has both the smallest height and the smallest velocity. Among negative labels the chosen start has both the largest height and the largest velocity.

## 3. First contact and the sensor direction

Write (y,q) = (X₊(t)−X₋(t))/2 for the extremisers at (t,ℓ), and let

    P(t,ℓ) = (y−ℓ q)/√(1+ℓ²),     M(t) = max over 0 ≤ ℓ ≤ t−0.00001 of P(t,ℓ).

This is the largest signed half gap in the specified direction range. If M(t) > ε, the midpoint between the two projected extremes supplies a threshold working for all labels. We will use the pair itself to exclude every other direction at and after contact.

The two functions are continuous. When differentiating P with respect to ℓ, hold the extremising histories fixed. This follows by bounding the change between the changes evaluated at the old and new optimisers and using continuity of the switches. Thus

    ∂P/∂ℓ = −(q + ℓ y)/(1+ℓ²)^(3/2).                                 (3)

The half differences obey

    |y| < 4.2 × 10⁻⁷,    |q| < 0.000032,
    |q + U − A(2ℓ−t)| < 4 × 10⁻¹¹.

For the first two bounds use (1) of the [finite proof](finite.md) on each of the two boundary labels. For the third, the acceleration of each relative to the centre differs from −η f by at most L × 4.2 × 10⁻⁷ + δ L × 0.000162 < 1.6 × 10⁻⁹. Each switching time differs from t−ℓ by less than 5 × 10⁻⁹. Integrate those errors to get the stated estimate.

At ℓ = 0, q < 0. At ℓ = t−0.00001 we have q > 1.2 × 10⁻⁷ while |ℓ y| < 6 × 10⁻⁹. Thus the maximiser is interior. At a maximum, (3) gives q = −ℓ y.

At 0.0066 we have M > 0.70h by testing ℓ = 0.00654 in the sufficient bound. At t₀ = t(B₋,0) from [the finite proof](finite.md) an exact merge is possible, so M(t₀) ≤ 0. Take the first time in this interval with M(t) = ε. Then the extremising projected half gap and q = −ℓ y imply exactly the last line of (1). This proves existence. Every earlier time works, using section 4 of the finite proof for times below 0.0066.

## 4. Every later time fails

Take any solution of (1). At t the two early error balls touch. The distance of either state from the midpoint is ε. To extend this obstruction, let the mean state from t onwards follow the nominal law and keep the relative velocity q constant until t₀, when t ≤ t₀. The resulting half separation in height is y[1−ℓ(u−t)] for times u in this segment. It remains nonnegative and the half distance does not increase. At t₀ bring the differences to zero with the cubic in section 2 of the finite proof. For a solution with t > t₀ start the cubic at t itself.

These continuations are admissible. Until the cubic, the relative height has magnitude at most h, with zero relative acceleration. Apply equation (2) of the finite proof using this mean path instead of z_c. The starting mean was (z*,0) and the mean acceleration has always been at most (1+δ)f in magnitude. Thus the mean plus either offset stays within the same 0.000162 tube on the short interval, and within 0.005 through the end of the cubic. The relative speed at contact is at most 0.014 ε. The same force bounds apply. After the cubic both histories follow the same nominal path and can have identical separate references throughout. For observations from t₀ on, the original exact merge from the finite proof already suffices.

This rules out a guaranteed decision at every time from the first solution onward. It remains to exclude other solution times. At any solution, fix ℓ and vary the endpoint time slightly. With the optimal switches strictly inside the interval, they remain feasible for nearby times. The same comparison of old and new optimisers used for (3) gives

    ∂P/∂t = (q − ℓ a_d)/√(1+ℓ²),

where a_d is the terminal half difference of accelerations after both switches. Here a_d ≥ A − 1.6 × 10⁻⁹ > 0.0015. At a solution q = −ℓ y ≤ 0 and ℓ > 0, so this derivative is strictly negative. The same direction therefore has P > ε immediately **before** any solution. A second solution time would contradict the all-later impossibility already proved. This identifies the exact deadline.

The argument uses the analytic bounds in this note and [bounds.py](bounds.py). The switch solver is a numerical illustration, independent of the proof of existence and uniqueness of the time. The precision curve and conservative instrument in [finite.md](finite.md) avoid using an approximate root as a guarantee.
