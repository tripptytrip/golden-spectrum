# When to take one earlier reading

[Study](README.md) · [Finite construction](finite.md) · [Numerical checks](experiment.md)

This argument extends the [moving-centre limit](../reference-mismatch/moving-centre.md). It addresses a potential difficulty with defining a deadline. A sufficiently precise extra sensor can be useful again just before the final observation. We separate that situation from the early deadline.

## Model and statement

Keep a fixed nonzero central state (z₀,v₀), a prescribed smooth positive binary half-separation a(t) and a fixed deadline T. The vertical equation is

    z″ = F(t,z)(1+η(t)),         F(t,z) = −z / (a(t)²+z²)^(3/2).

Use time-only piecewise continuous corrections with |η| ≤ δ on the target and the known reference. The difference between those corrections is at most D = d h at every time. The starts are offsets r(cos θⱼ,sin θⱼ) from the centre, with θⱼ = 2π(j+1/2)/N and N divisible by four. Decide the sign of the starting height offset. Take

    s = sin(π/N),      h = r s,      r = o(s),      h = o(δ),      δ = o(r).

Observe the full target state and a chosen unit projection of a known reference at T, with separate errors at most (σ+o(1))h, σ > 0. As before, a full state's error is bounded in Euclidean norm. We may add **one unit projection of the target** at a time t < T, with absolute error ε = κ h, 0 ≤ κ < 1. Choose times and directions before any readings. Errors may be chosen adversarially. Initial conditions, schedules and nominal physics are given exactly.

Let z_c denote the nominal central flight. Its starting force satisfies

    F(u,z_c(u)) = c uᵐ + O(uᵐ⁺¹),     c ≠ 0.

There are two cases here. With nonzero starting height, m = 0 and c = F(0,z₀). At a crossing z₀ = 0 with nonzero velocity, m = 1 and c = −v₀/a(0)³. Define

    ρ = [h/(δ |c|)]^(1/(m+2)),      b = 2^(−1/(m+1)),
    C = (1−b)/(m+2),                C_height = 1/[(m+1)(m+2)].

The terminal calculation in section 1 gives a residual R in units of h. **If R < σ + min(σ,κ)**, the latest useful time t★, in the sense of a supremum, satisfies

    t★ / ρ  →  [(1−κ)/C]^(1/(m+2)).                                  (1)

The projection that attains this leading limit is

    [z(t) − (1−b)t v(t)] / √[1 + (1−b)² t²].                          (2)

For t = Lρ, the leading strict requirement on the additional error is

    ε/h < 1 − C L^(m+2).                                             (3)

Use a fixed positive margin in this inequality when applying the asymptotic result. The terminal condition must also hold for the chosen κ. The upper bound applies even to the full earlier state and a full reference endpoint with the same Euclidean error allowances. With height alone replace C by C_height in (1) and (3).

| Central start | Time scale for a fixed error fraction | Useful combination before normalising | Extra time over height alone, leading ratio |
|---|---|---|---:|
| Away from the plane | Square root of h/(δ abs(c)) | z − t v/2 | √2 |
| Crossing the plane | Cube root of h/(δ abs(c)) | z − (1−1/√2)t v | ≈ 1.195 |

The finite 256-start study uses a different relation between r and δ. Its coefficients include the possible initial velocity difference explicitly. Its 85% gain should not be equated with the limiting ratios here.

## 1. Check whether there is an early deadline at all

Write Φ(t,u) for the nominal variational flow, J(t) = Φ(t,0), and e₁, e₂ for the coordinate vectors. Put

    v = J(T)e₁,     k(t,u) = Φ(t,u)e₂ F(u,z_c(u)),
    K_t q = ∫₀ᵗ k(t,u) q(u) du,         G(w) = ∫₀ᵀ |w·k(T,u)| du.

The [previous expansion](../reference-mismatch/moving-centre.md) holds uniformly in time for any initial unit offset p and allowed correction,

    X(t) = X_c(t) + r J(t)p + K_t η + O((r+δ)²).                       (4)

The remainder is o(h) under our scaling. If the final instrument uses one quarter of the nominal half hull distance, σ = 1/(4‖e₁ᵀ J(T)⁻¹‖). Other fixed positive σ are allowed here.

Let S be the closure of K_T q for piecewise continuous |q| ≤ d. It is compact, convex and symmetric. Its support along w is d G(w), by approximating the sign of the projected kernel with step functions. The distance from v to S is

    R = max(0, max over unit w of [w·v − d G(w)]).

Indeed projecting along w gives a lower bound on distance. If v lies outside S, the direction from the nearest point to v attains it. The possible cases with strict inequalities are as follows.

1. **R > 2σ.** The terminal measurements already suffice, by the projection in the previous proof. No additional reading is needed.
2. **σ + κ < R < 2σ.** The extra reading can be taken arbitrarily close to T, for all sufficiently fine grids. This requires κ < σ. Project the reference at T along a maximising w. Take the earlier target projection along Φ(T,t)ᵀw normalised to length one. Propagate its deviation from the centre by multiplying by the norm. For T−t = o(h/δ), the unobserved target force contributes O(δ(T−t)) = o(h) and the propagated sensor error is at most (κ+o(1))h. Compare with the known reference projection as in the previous proof. The remaining margin near the boundary is at least (R−σ−κ)h + o(h). The full terminal state still identifies the relevant arc as below.
3. **R < σ + min(σ,κ).** The improved terminal accuracy cannot by itself restore the answer. Sections 2–4 prove (1).

With a common error radius for all instruments and σ < 1, case 2 vanishes. The strict inequalities leave equality cases open. The deadline conclusion also holds if D/h tends to infinity. The lower construction uses only the individual bound δ. The adversary may use any sufficiently large fixed d, for which R = 0 because k spans the endpoint plane.

## 2. What to measure and why

For t = Lρ the velocity response to a force impulse at u ≤ t is 1+O(t²) times the impulse. Its height response is t−u+O(t³). These estimates follow by integrating the bounded variational acceleration twice from unit velocity and zero position. Thus the leading force error of the projection z − (1−b)t v is at most

    δ |c| t^(m+2) ∫₀¹ |b−x| xᵐ dx + o(h).

The integral is minimised by the weighted median, where the weight xᵐ has half its mass on each side. Hence b^(m+1) = 1/2, and the minimum is C. Measuring height alone sets b = 1 and costs C_height. Normalisation changes these leading estimates by a factor tending to one.

For the decision, estimate p by J(T)⁻¹(X_obs(T)−X_c(T))/r. Its error tends to zero by (4) and δ = o(r). If the magnitude of the first coordinate exceeds 0.1 use its sign. Otherwise the second coordinate reliably identifies the upper or lower arc. Subtract from the early projection the same projection of

    X_c(t) + r J(t)(0, ±cos(π/N))ᵀ,

choosing the arc sign. Use the sign of the difference. If the initial height offset is r p₁, the error from replacing the second coordinate of p by this boundary value is O(rt p₁²), since the projection of J(t)e₂ is O(t). The first coordinate contributes r p₁(1+O(t²)). For |p₁|/s bounded, the net signed nominal contribution is at least h + o(h). If |p₁|/s tends to infinity it dominates all errors. Subsequence selection covers both possibilities. This proves sufficiency with strict slack in (3).

The physical interpretation is that an early force error changes both position and velocity. Subtracting some velocity makes a force error acting before the weighted median count in the opposite direction from one acting after it. The optimal split minimises the total effect even when the sign of the error can change.

## 3. Closing the gap at the early reading

We prove necessity in case 3. Consider the two adjacent labels with offsets r(±s,cos(π/N)). Take half differences between the positive and negative experiments. Start by applying opposite corrections to the two experiments, using the **same** correction for target and reference within each experiment up to the end of this first interval.

Write t = Lρ, with L tending to a positive finite number. Use target corrections ±δ u(x), x = time/t. By (4) and the short-time estimates, the target half differences in scaled coordinates are

    Δz/h   = 1 + sign(c) L^(m+2) ∫₀¹ (1−x)xᵐ u(x) dx + o(1),
    t Δv/h =     sign(c) L^(m+2) ∫₀¹      xᵐ u(x) dx + o(1).           (5)

Take u = −sign(c) q before b and +sign(c) q after it. The leading velocity difference vanishes and the height difference becomes 1−q C L^(m+2). For L strictly beyond the right side of (1) choose 0 ≤ q < 1 to put that height strictly within κ of zero if κ > 0, or exactly at zero if κ = 0.

The scaled velocity estimate alone would be insufficient for an upper bound. We can make the actual velocity difference **exactly zero**. Allow the two constant amplitudes to vary independently near their chosen values. The limiting affine map in (5) is invertible since the two intervals have different weighted averages of 1−x. The true map is continuous and converges uniformly on a small closed ball of amplitudes inside (−1,1)². To hit the limiting central value, subtract the inverse linear part applied to the remainder from the central amplitudes. For sufficiently fine grids this continuous map sends the ball into itself and has a fixed point. This argument also gives exact height equality at κ = 0. Thus even full states at this time admit the same noisy observation.

For height only, one constant amplitude suffices by the intermediate value theorem and the integral C_height. The velocity difference may then be O(h/t) = o(δ). This difference can be removed after the observation, as shown next.

## 4. Excluding every later opportunity

It remains to keep the terminal observations compatible with each other. The calculations here take half differences, so a half distance smaller than the allowed error permits the same midpoint reading.

By the strict condition on R, choose a piecewise continuous |q| ≤ d with

    e = v − K_T q,       ‖e‖ < σ + min(σ,κ).

Use a difference between the reference and target corrections of +h q in the positive experiment and −h q in the negative experiment, except where the common early construction is in effect. Omitting that difference on a shrinking interval costs o(h) at T. Thus the terminal target half difference minus the reference half difference is h e + o(h) by (4).

We may steer the terminal target half difference to any fixed multiple of h up to o(h) using an extra common correction on any fixed open time interval. Indeed k(T,u) spans the plane there. Otherwise a nonzero row would annihilate Φ(T,u)e₂ wherever F is nonzero. Differentiating there would also annihilate Φ(T,u)e₁, which is impossible. The central flight cannot have zero force throughout an interval. Two short subintervals therefore give independent integrated responses, and two constant amplitudes of order O(h) produce the needed terminal displacement. For the height-only construction the correction can instead have size O(h/t) = o(δ). Both obey the force bound with room for h q on that interval.

Consider any proposed sequence of later measurement times exceeding the predicted deadline by a fixed factor. Pass to a subsequence on which t has a limit and t/ρ is bounded with a limit or diverges.

* If t/ρ is bounded, use section 3 and steer after t. Split h e between the two terminal half differences so that each has norm strictly below σ h. The earlier states and both final readings can therefore all be made compatible.
* If t/ρ diverges, first bring the two target trajectories **exactly together** using section 3 at a fixed multiple of ρ larger than C^(−1/(m+2)). Hold their target laws equal afterwards. If the proposed measurement stays away from T, steer after that measurement using a fixed interval before T. The reference correction can differ by ±h q from the end of the early construction, including while the targets coincide.
* If t tends to T and κ > 0, choose a vector a with ‖a‖ < min(κ,σ) and ‖a−e‖ < σ. Steer with a common correction of order h on a fixed interval well before T to put the terminal target half difference at h a + o(h). Across the remaining shrinking interval from t to T its change is o(h) by continuity of the variational flow and bounded scaled response. Thus the earlier and both terminal readings are all ambiguous.
* If t tends to T and κ = 0 then ‖e‖ < σ. Keep the targets coincident after the exact early merge. The reference half difference alone has norm h‖e‖ + o(h) < σ h.

For the height-only rule the second and later bullets may use the full-state merge, since t/ρ diverges. This exhausts the possible subsequences and proves the upper limit. No assumption of monotonic loss of information is needed.

## Scope

All statements concern the nominal dynamics and the stated family of possible corrections, with independent bounded errors. The sharp law uses a fixed terminal time, a known initial catalogue, and preselected measurements. It assumes a single terminal reference observation, even when the upper bound grants both reference coordinates. The [separate finite obstruction](finite.md) keeps even the complete reference histories identical. Neither result estimates uncertainty from data or claims to handle a general unrestricted three-body system.
