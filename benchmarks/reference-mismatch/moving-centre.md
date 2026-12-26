# Why a moving centre changes the scale

[Study](README.md) · [Circular calculation](theorem.md) · [Numerical check](scaling.py)

In the circular example the entire starting ring approaches the equilibrium as its radius shrinks. In the wider simulations the small ring sits on top of a flight that continues even when the ring disappears. This difference affects how closely two runs must agree.

Here are two results for a **fixed moving centre**. The first gives a fundamental obstruction, even without noise. The second identifies a sharp leading coefficient under smaller, time-only uncertainties. Both are working proofs awaiting review.

## 1. An obstruction with identical reference histories

Let the nominal trajectory start from a fixed state x₀ = (z₀,v₀) ≠ (0,0). On a finite interval [0,T], T > 0, prescribe a smooth positive binary half-separation a(t). Write

    x′ = (v, F(t,z)(1+η)),       F(t,z) = −z / (a(t)²+z²)^(3/2).

Use a ring in height and velocity,

    xⱼ(0) = x₀ + r (cos θⱼ, sin θⱼ),    θⱼ = 2π(j+1/2)/N,

and decide the sign of cos θⱼ. Take N divisible by four and s = sin(π/N). Allow arbitrary piecewise continuous corrections in time of magnitude at most δ and target–reference discrepancy at most D.

**Claim.** For some finite C depending on the centre, orbit and deadline, all sufficiently small r and every such N, if δ and D are both at least C r s then two opposite answers can have *identical exact final target states and identical reference histories*. The same obstruction holds if the allowed corrections also include height dependence.

**Proof.** The central trajectory cannot be identically at zero height. Choose a closed subinterval inside (0,T) on which |F| along this trajectory is bounded away from zero. Let z₊ and z₋ be the nominal heights of the adjacent labels with initial offsets r(±s,cos(π/N)). Their heights, velocities and accelerations differ by O(rs) uniformly, since the initial difference has norm 2rs and the nominal dynamics are smooth on this finite interval. Both trajectories approach the central one uniformly as r decreases.

Choose a smooth function χ increasing from zero to one entirely inside the subinterval. Construct a second target height

    z̃(t) = (1−χ(t)) z₋(t) + χ(t) z₊(t).

This starts from the negative label and ends on the positive trajectory with the same velocity too. On the subinterval set η(t) = z̃″(t)/F(t,z̃(t)) − 1 and elsewhere set it to zero. The denominator stays bounded away from zero. In the numerator after subtracting F(t,z̃), the two terms from derivatives of χ are 2χ′(v₊−v₋) and χ″(z₊−z₋). Both are O(rs). The remaining force interpolation error is also O(rs) by smoothness. Hence |η| ≤ C r s, uniformly in N.

In the first experiment run the positive target nominally. In the second run the constructed negative target. Give every separate reference the nominal law in both experiments. No observation of those reference runs, even continuously, can distinguish these two cases. This obstruction concerns an unknown difference **specific to the target**. It does not apply to an earlier observation of the target during the separated part of the trajectories.

## 2. A sharp coefficient from one nominal flight

Restrict now to time-only force corrections, |η_T|, |η_R| ≤ δ with |η_T−η_R| ≤ D. Use a known start of the same ring as the reference. Keep the noise and observations of the [circular theorem](theorem.md), with R₀ recomputed for this orbit. Fix x₀, a(t) and T. Let s tend to zero and assume

    r = o(s),       rs = o(δ),       δ = o(r).

For example r = s², δ = s^(5/2) works. These conditions keep nominal curvature smaller than the resolution, allow individual errors larger than the troublesome mismatch and let the raw target identify which arc it came from. The finite simulations in the [wider study](experiment.md) need not satisfy this regime.

Write Φ(t,u) for the transition matrix of the nominal variational equation along the central trajectory and e₁,e₂ for the two coordinate vectors. Define

    J = Φ(T,0),    v = J e₁,    n = ‖e₁ᵀ J⁻¹‖,    σ = 1/(4n),
    k(t) = Φ(T,t) e₂ F(t,z_c(t)),      K h = ∫₀ᵀ k(t) h(t) dt,
    G(w) = ∫₀ᵀ |w·k(t)| dt.

**Claim.** Let D★ denote the supremal mismatch cap for guaranteed classification using the full target and one reference projection, each measured with error at most R₀/4. Then

    lim D★/(r s) = d★ = max over ‖w‖=1 of (w·v − 2σ) / G(w).          (1)

Exactly the same limit holds with the full reference state. The right side requires one nominal flight, its two-dimensional variational equation and an optimisation over one angle. It uses no observed endpoint values.

### Technical facts

J is invertible by uniqueness of the linear flow. G(w) is positive in every direction. Indeed on an interval with nonzero F, if w·Φ(T,t)e₂ vanished identically, differentiating it in t gives −w·Φ(T,t)e₁ = 0 as well, which is impossible. Thus G has a positive minimum on the unit circle. The maximum in (1) is finite and positive, since the unit vector along e₁ᵀJ⁻¹ gives w·v = 1/n > 2σ.

Uniformly over starts u on the unit circle and allowed corrections, the endpoint admits the expansion

    X(u,η) = x_c(T) + r J u + Kη + O((r+δ)²).                         (2)

To see this, subtract the central equation. The displacement is O(r+δ) by the integral inequality for a Lipschitz vector field on a compact tube around the central trajectory. After subtraction of the variational equation, the Taylor remainder in F is quadratic in the displacement and the product with η costs at most δ times the displacement times a bounded derivative. Variation of constants gives (2) with a constant independent of the time variation. The error is o(rs) under the hypotheses.

For the linear image of the ring the nominal half hull distance is rs/n for all sufficiently large N. The normal e₁ᵀJ⁻¹ gives this lower bound. The boundary segments attain it because the preimage of the closest point on the projected supporting line has first coordinate s and second coordinate O(s), inside [−cos(π/N),cos(π/N)]. The nominal error O(r²) in (2) changes the half distance by at most that much. Consequently ε/(rs) → σ.

### A rule attaining the limit

Let D = d rs with d < d★ and fix a maximising w. Compute J⁻¹(X_obs−x_c(T))/r. This differs from the unknown starting direction by o(1) since δ = o(r). Choose a cutoff 0 < β ≤ 0.1 small enough that 2β |w·J e₂| < w·v / 2. If the absolute first coordinate exceeds β, use its sign. Otherwise the sign of the second coordinate identifies the arc. Write uₐ = (0,±cos(π/N)) for the boundary midpoint on that arc, and u_R for the known starting direction of the reference.

Measure its projection H along w. Take the sign of

    w·X_obs − H − r w·J(uₐ−u_R).                                     (3)

Writing p = cos θⱼ, the remaining arc has |p| ≤ 2β for large N. The second component of u−uₐ has magnitude

    (p²−s²) / (|sin θⱼ|+cos(π/N)) ≤ 2β |p|.

The nominal signed part is therefore at least r |p| w·v / 2. If |p|/s diverges, it dominates the O(rs) disturbances. If |p|/s stays bounded, the second component is O(s²). By (2) the signed clearance of (3), divided by rs, is then at least

    w·v − d G(w) − 2σ + o(1) > 0.

These alternatives exclude any sequence of failures by taking subsequences. This proves the lower limit. The scalar projection is chosen before seeing either measurement.

### Why no other rule improves the coefficient

Let C be the closure in the endpoint plane of the vectors K h for piecewise continuous h with |h| ≤ 1. It is compact, convex and symmetric about zero. Its maximum projection along w is G(w), since the sign of w·k can be approximated by step functions in the integral. For example take the sign at the midpoint of each small interval and use uniform continuity of k. The set has interior because G has a positive minimum.

For d > d★, v lies at distance strictly less than 2σ from d C. Otherwise project v onto that compact convex set. The unit vector w from the nearest point to v is a supporting normal, giving w·v − d G(w) ≥ 2σ in contradiction with (1). Choose an actual piecewise continuous h with |h| ≤ 1 and

    e = v − d K h,        ‖e‖ < 2σ.

There exists a bounded piecewise continuous b with K b = −e/2. For example k spans the plane by positivity of G. The integrals over two sufficiently small intervals around independent values are independent, and two constant amplitudes suffice.

For the two opposite starts r(±s,cos(π/N)) relative to the centre, give the reference corrections ±rs b and the target corrections ±rs(b−d h), using the same sign in each experiment. Each magnitude is ≤ δ eventually because rs = o(δ), and the difference is ≤ d rs. By (2), the physical half differences divided by rs tend to −e/2 for the reference and +e/2 for the target. Both are strictly shorter than σ. Reporting the two midpoints is allowed under either answer, even with two full states. This proves the upper limit.

## Interpretation and boundaries

The factor r in (1) comes from the label separation. A fractional force change still acts on the whole moving centre, so G(w) stays positive as r shrinks. In the [co-shrinking circular family](theorem.md), the central force itself shrinks with r. There is no fixed nonzero G in that limit. Its mismatch threshold scales like s instead.

The obstruction in section 1 allows a common force envelope large enough to contain the example. The sharp coefficient in section 2 assumes time-only corrections and joint scaling. It cannot be applied unchanged to a fixed spatial Lipschitz allowance, to a fixed δ as r vanishes, to an equilibrium centre, or to growing observation times. This result addresses a labelled decision. It does not reconstruct a trajectory from unlabelled data.
