# How different can the target and reference forces be?

[Study](README.md) · [Scalar bounds](check_bounds.py) · [Numerical examples](circular.py)

This is a proof for a specified circular restricted three-body experiment. It uses bounds on the nonlinear equation. The simulations are separate. The proof is in prose with numerical inequalities checked by interval arithmetic. It awaits independent review.

## Experiment and result

Use the [previous circular experiment](../uncertain-gravity/theorem.md). The binary follows a prescribed circular orbit of period 2π. For the target T and a separately run reference R the third body obeys

    z″ = −(1 + ηᵢ(t,z)) z / (1/4 + z²)^(3/2),     i = T, R.

Each correction is piecewise continuous in time, with

    |ηᵢ| ≤ δ,    |ηᵢ(t,z) − ηᵢ(t,y)| ≤ 0.01 |z−y|,
    |η_T(t,z) − η_R(t,z)| ≤ D.

The last line compares the two fractional force corrections at the **same time and height**. D is an absolute difference of multipliers, measured relative to the nominal force scale. A cap of 160 parts per million (ppm) means D = 0.000160. It does not require the two bodies to have equal accelerations at different heights.

Take N ≥ 256 divisible by four and use

    ω = √8,      s = sin(π/N),      c = cos(π/N),
    0 < δ ≤ 0.001,      12δ ≤ s ≤ 13δ,      0 < r ≤ δ/100.

The N possible initial labels j = 0,…,N−1 have

    θⱼ = 2π(j+1/2)/N,    p = cos θⱼ,    gⱼ = 5 + sin θⱼ/ω,
    (z,v) = r (p, ω gⱼ).

Decide the sign of p for one unknown target. The known reference starts at j = N/4−1 with p = s and gⱼ = g = 5 + c/ω. Observe the full target state and one fixed unit projection of the reference state, both at time 2π. The two errors can be chosen separately with Euclidean and absolute sizes at most ε = R₀/4 respectively. R₀ is half the distance between the convex hulls of the two nominal endpoint classes when η = 0. Initial conditions and times are exact. There are no other observations of the forces or trajectories.

Write D★ for the supremum of caps permitting a guaranteed decision, allowing any fixed reference direction and any decision function. Then

    0.01304 s ≤ D★ ≤ 0.01344 s.                                     (1)

The lower endpoint works. The upper endpoint is already impossible, even observing both reference coordinates with Euclidean error ≤ ε. For N = 256, δ = 0.001 and r = 0.00001 the endpoints are 160.020859… and 164.929474… ppm. The finite gap remains open.

There is a sharp limit, uniform over the allowed joint scaling,

    lim D★ / sin(π/N) = 0.013415765877830769… .                         (2)

The same limit holds for the full reference state. These conclusions fix the reference **start**, noise model and time. The [earlier impossibility without a reference](../uncertain-gravity/theorem.md) continues to apply since common laws remain admissible.

## 1. Motion and noise scales

Put q = ωt, A = 2πω and x = (Z,U) = (z/r,v/(ωr)). Use

    Q(q) = [  cos q   sin q ]       V = diag(1,ω) Q(A),      B = V⁻¹,
           [ −sin q   cos q ]
    w_b = (1,b) B,      n_b = ‖w_b‖.

The physical endpoint X satisfies B X/r = Q(−A)x(A). With

    F(Z) = (1+4r²Z²)^(−3/2),       hᵢ = (1+ηᵢ(q/ω,rZᵢ)) F(Zᵢ) − 1,

the residual acceleration relative to an oscillator is −hᵢZᵢ. Variation of constants gives

    Q(−q)xᵢ(q) = xᵢ(0) + ∫₀ᑫ (sin t, −cos t) hᵢ(t) Zᵢ(t) dt.         (3)

All starts have norm below 6. While ‖x‖ ≤ 7 we have 0 ≤ 1−F ≤ 6r²Z² and |hᵢ| ≤ μ = δ + 294r² ≤ 1.00004δ. Equation (3) bounds the excursion from Q(q)x(0) by 18 × 7μ < 0.127, excluding a first exit. We have ‖B‖ = 1 and ‖V‖ < 3.

For an ideal oscillator R₀/r would be s/n₀. Projection along w₀ gives the lower bound. After subtracting the common centre in scaled initial coordinates, both classes have a boundary segment at ±s spanning [−c/ω,c/ω] in velocity. The preimage B(s w₀ᵀ/n₀²) has first coordinate s and norm at most 3s < c/ω. It and its negative attain the bound. For the nominal nonlinear motion (3) displaces each physical endpoint divided by r by at most 3 × 18 × 6 × 7³ r². This also bounds the change in half the hull distance by moving the same convex combinations in both directions. Thus

    |R₀/r − s/n₀| ≤ 3 × 18 × 6 × 7³ r² ≤ 0.012δ.                      (4)

## 2. A decision using a single reference scalar

Fix b = 0.43. Measure H = w_b X_R/n_b with error ≤ ε. Write (P,W) = B X_obs/r from the noisy target.

* If |P| > 0.15 use the sign of P.
* Otherwise set gₐ = 5 + sign(W−5)c/ω, λ = gₐ/g and a = 6.42δ. Use the sign of

      P + b(W−gₐ) − λ(n_b H/r − s − b g) − aλs.                       (5)

The second coordinate distinguishes the two arcs near the decision boundary. This determines how much of the reference response to subtract. Tilting the projection reduces the cost of measurement noise. The last offset balances the error bound at the two ends of the gap.

Indeed ε/r < 0.006 by (4), so each recovered coordinate differs from its initial value by less than 0.133. The early return is correct. Otherwise |p| ≤ 0.30 and |sin θⱼ|/ω > 0.133, making the arc choice correct. Here 0 < λ ≤ 1 and

    |ν| = |gⱼ−gₐ| = (p²−s²) / [ω(c+|sin θⱼ|)] ≤ 0.06 (|p|−s).         (6)

## 3. Uniform error of the rule

Suppose D ≤ 0.01304s. The actual scaled heights differ by less than 1.5 since the initial separation is bounded by √((1+s)²+0.708²) and the two oscillator excursions add at most 0.254. Along the two moving trajectories,

    |h_T−h_R| ≤ D + 1.5(0.01r + 1.001 × 84r²) ≤ D + 0.000014s ≤ d,

where d = 0.013054s. This uses the height derivative of F on |Z| ≤ 7 and r ≤ s/1200. The extra term matters because the force comparison in the hypotheses is at equal heights.

Let y = x_T−λx_R. Its residual acceleration is −h_T y₁ − λ(h_T−h_R) Z_R. For the reference and difference the ideal oscillator heights are

    Z_R⁰(q) = s cos q + g sin q,      y₁⁰(q) = (p−λs) cos q + ν sin q.

Let C(q), S(q) be the integrals of |cos| and |sin| from 0 to q, and set

    H_R = sC + gS,     H_y = |p−λs| C + |ν| S,     E = exp(μA) < 1.019.

By (3) the integral of |Z_R| up to q is at most E H_R(q), from the inequality |Z_R| ≤ |Z_R⁰| + μ∫|Z_R|. Therefore the errors relative to ideal oscillator motion satisfy

    ‖x_R−Qx_R(0)‖ ≤ μ E H_R,
    ‖y−Qy(0)‖ ≤ E (μ H_y + λ d E H_R).

The second bound follows by applying the integral inequality to the error in y with the displayed nondecreasing inhomogeneous term inside parentheses.

Write f = sin q − b cos q. All remaining integrals are over [0,A]. The following inequalities are checked in [check_bounds.py](check_bounds.py) by integrating on intervals between sign changes,

    H_c = ∫|f cos q| < 6.339,     G_b = ∫|f sin q| < 9.071,
    M = ∫|f| C < 71,              Lₛ = ∫|f| S < 71,
    P_R = ∫|f Z_R⁰| ≤ 5.354 × 9.071.

For the last bound the integral is convex in (s,g), so the four corners of [0,0.01228] × [0,5.354] suffice. Keeping the signed oscillator height inside the absolute value avoids an unnecessary loss.

In (5) the oscillator value is p + bν − aλs. Projecting (3) and using the two error estimates bounds the dynamical disturbance by

    μ(H_c + μ E M)|p−λs| + μ(G_b + μ E Lₛ)|ν|
       + λ d [P_R + μ E(1+E)(s M + g Lₛ)]
    ≤ a |p−λs| + 0.00915 |ν| + 0.6443s.

The sensor contribution is ≤ (1+λ)n_b ε/r ≤ 0.3488s by (4). Since sign(p)|p−λs| = p−λs, multiplying (5) by sign(p) leaves a lower bound

    (1−a)|p| − (0.43+0.00915)|ν| − (0.6443+0.3488)s.

At |p| = s this is at least 0.00048s. By (6) the bound after substitution increases with |p|. This proves the lower side of (1).

## 4. Two experiments with overlapping readings

Now set b = 0.43, d = 0.01344. Use the time function

    T(q) = sign[sin q (sin q − b cos q)].

The values at jumps can be either adjacent sign. Write

    I = ∫sin² q             = A/2 − sin(2A)/4,
    J = ∫sin² q sin(2q)     = sin⁴ A/2,
    K = ∫sin q cos q        = sin² A/2,
    L = ∫sin q cos q sin(2q)= A/4 − sin(4A)/16.

With h = arctan b, T is negative on the six intervals (jπ,jπ+h), j = 0,…,5. Hence

    i = ∫T sin² q      = I − 6(h − sin(2h)/2),
    k = ∫T sin q cos q = K − 6 sin² h,
    l = ∫T cos² q      = A − I − 6(h + sin(2h)/2).

Choose α and β by the nonsingular system

    Iα + Jβ = 1/(2g),       Kα + Lβ = 0.

Define U(q) = α + β sin(2q) and use two profiles

    u_T = s (U + d T/2),         u_R = s (U − d T/2).

In experiment + the target and reference both start at (s,g) in scaled coordinates. Give them corrections −u_T and −u_R respectively. In experiment − the target starts at (−s,g) and the reference stays at (s,g). Give them corrections +u_T and +u_R. These laws depend only on time. Their magnitudes are at most 0.0181s < δ, and each experiment respects the difference cap ds.

### The two midpoint tests

For each channel separately let m be the mean of the two trajectories and y their half difference (+ minus −). Omitting the channel subscript, the two residual accelerations relative to the oscillator are

    ±u Z± + H±,          H± = (1∓u) Z± (1−F(Z±)).

Thus the residuals for m and y are respectively u y₁ + H_mean and u m₁ + H_diff, using the mean and half difference of H±. The initial mean is (0,g) for T and (s,g) for R. The initial half difference is (s,0) for T and zero for R.

First replace m by its oscillator motion and omit H_diff in the half difference. Applying (3), with kernel (−sin q,cos q) for a positive residual acceleration, gives these values of Q(−A)y(A)/s,

    target        v = ((1−g d i)/2, g d k/2),
    reference    −v + s u₀,
    u₀ = (−(αK+βL−d k/2), α(A−I) + β(1−cos⁴ A)/2 − d l/2).

The common part U was chosen so that the leading half differences point in opposite directions and split the burden of hiding the change in label. In physical coordinates ‖Vv‖ and ‖V(−v+s u₀)‖ are both < 0.440. The interval check uses 5.35350 ≤ g ≤ 5.35356 and the endpoints 0 and 0.01228 for s, by convexity at fixed g.

For the exact equation, r ≤ s/1200 implies the bounds

    |H±| ≤ 6 × 343 × 1.001 r² ≤ 0.001432 s²,
    ‖y‖ ≤ s + 18(0.0181s × 7 + 0.001432 s²) < 3.3s,
    ‖m−Qm(0)‖ ≤ 18(0.0181 × 3.3 + 0.001432)s² < 1.102s².

The derivative of Z(1−F(Z)) is at most 18 × 49 r² in magnitude on our region, so

    |H_diff| ≤ 18 × 49 r² ‖y‖ + |u| × 6 × 343 r² < 0.0021s³.

The omitted terms in the physical half difference divided by rs have norm at most

    3 × 18 (0.0181 × 1.102 + 0.0021) s² < 0.00019.

By (4), ε/(rs) ≥ 1/(4n₀) − 0.00025 > 0.4411. Each pair of endpoints is closer than twice ε. In each channel an adversary can report the midpoint, producing the **same two noisy states** in both experiments. The target signs differ. Even with both full states no rule can guarantee a correct answer. This proves the upper side of (1). The obstruction uses bounded noise. It does not assert equality of noiseless states.

## 5. Why the bounds meet as resolution increases

Put g∞ = 5 + 1/ω. For b in [0.43,0.44] use i,k from section 4 as functions of b and form

    G_b = ∫ |sin q| |sin q − b cos q| = i − b k,
    d(b) = (1 − n_b/(2 n₀)) / (g∞ G_b).                               (7)

The numerator is the separation left after paying for both measurement errors. The denominator is the response to the most damaging time dependence of the difference between the forces. The tilt b trades one against the other.

Since G′_b = −k, a stationary point satisfies

    (2 n₀ − n_b) k − G_b n′_b = 0.                                   (8)

The left side is positive at 0.43 and negative at 0.44. Bisection with outward rounding in [check_bounds.py](check_bounds.py) encloses a root b★ ≈ 0.431393071402897 and d★ = d(b★) ≈ 0.01341576587783077. We will sandwich the performance of **every** rule at this value. No assumption about global optimality of the stationary point is needed.

### Achievability

Use (5) with b★. Let D = d s for d slightly below d★. The reading error contribution divided by s is at most n_b/(2n₀) + O(s), by the r² estimate in (4). Consider any sequence of alleged failures with N increasing. The early return remains correct. Passing to a subsequence, either |p|/s tends to infinity or it stays bounded and the same arc is selected.

In the first case the dynamical error and noise are O(s) uniformly, while |bν| ≤ 0.44 × 0.06 |p| by (6). This cannot fail. In the second case |p| = O(s), ν = O(s²) and both oscillator excursions are O(s). The common disturbance on the difference and the offset in (5) are O(s²). The only first-order force term in section 3 is the discrepancy acting on the reference. On the upper arc the two heights differ by O(s) in scaled coordinates, so the discrepancy is at most ds + O(s²). Its projected contribution divided by s is at most

    g∞ d G_b + O(s).

On the lower arc the uniform spatial bound of section 3 gives at most

    (5−1/ω)(d+0.000014) G_b + O(s).

This too is strictly below g∞ d★ G_b since (5−1/ω)(d★+0.000014) < g∞ d★. In each case adding the reading cost leaves a strict margin by (7) and |p|/s ≥ 1. This contradiction proves the lower limit, using monotonicity for smaller caps.

### Impossibility

Use section 4 with b★ and d near d★. The controls stay feasible, since |α|+|β|+d/2 < 1/13 in a neighbourhood of the limit. The two physical half differences divided by rs tend to opposite vectors ±V u(d)/2 with

    u(d) = (1 − g∞ d i, g∞ d k).

At d★ equations (7) and (8) give

    u₁ + b★ u₂ = n_b/(2 n₀),         u₂ = n′_b/(2 n₀).

Equivalently V u(d★) = w_bᵀ/(2 n₀ n_b). To see this, take inner products with the independent rows w_b and w′_b and use w′_b w_bᵀ = n_b n′_b. Thus both half distances reach the limiting error allowance 1/(4n₀) precisely. The derivative of ‖V u(d)‖ at d★ is −g∞ G_b/n_b < 0. For any larger allowed coefficient we may choose d just above d★ and within that cap. Both half distances are then strictly below the allowance for all sufficiently large N. The midpoint argument proves the upper limit, completing (2).

The proof gives the same limiting price for one carefully chosen reference projection as for the full reference state. It leaves open whether another reference start or another observation time can improve that price.
