# Exactly one extra scalar can be necessary and sufficient

[Study](README.md) · [Numerical example](collision.py) · [Evidence from wider simulations](experiment.md)

This is a special case of the perturbed Sitnikov equation with a circular binary. It concerns a known labelled division and one unknown target. It makes no assumption about reconstructing an order from a cloud. The argument below is a mathematical proof for the differential equation, independent of the numerical integrator. [Exact arithmetic checks](bounds.py) cover the numerical inequalities. It awaits independent review.

## Statement

Use the dimensionless height and velocity units of the [previous study](../predicting-robustness/mathematics.md). The binary has period 2π, half-separation 1/2 and a prescribed circular motion. Give the small third body the acceleration

    z″(t) = −(1 + η(t,z)) z / (1/4 + z²)^(3/2).

The fractional correction is unknown, piecewise continuous in time and Lipschitz in height, with

    |η(t,z)| ≤ δ,      |η(t,z) − η(t,y)| ≤ 0.01 |z−y|.

These are hypotheses about the allowed error in the force. Put ω = √8. For an integer N ≥ 256 divisible by four choose

    s = sin(π/N),     c = cos(π/N),
    0 < δ ≤ 0.001,    12δ ≤ s ≤ 13δ,    0 < r ≤ δ/100.

Start the N possible targets at the following labelled height and velocity pairs,

    θⱼ = 2π(j+1/2)/N,    (zⱼ,vⱼ) = (r cos θⱼ, 5ωr + r sin θⱼ).

The question is the sign of cos θⱼ. Observe one unknown target at time 2π. The law is shared by the target and any separate, known reference run. Initial states and the observation time are exact. We allow no information from other targets, earlier times or the actual law.

Let R₀ be half the convex hull distance between the classes for the unperturbed equation at the deadline. The following two facts hold together.

1. **No rule on the final target state alone can always decide the sign**, even with exact height and velocity. Two smooth time-dependent corrections in the allowed set give identical endpoints for labels N/4−1 and N/4, which have opposite signs.
2. **One extra scalar suffices under every allowed correction** even with independent measurement errors bounded by R₀/4 on each reading. Take one reference from the known start N/4−1. The same projection is used on both states.

The minimum is one additional real scalar observation in this experiment. This does not give a minimum number of bits. A device that cannot measure a linear combination directly might require two sensor channels. There is no assumption of repeatability under different laws.

For N = 256 one may take δ = 0.001 and r = 0.00001. For every admissible N one can take δ = s/12.5 and r = δ/100. Thus the example persists at arbitrarily fine resolution with both scales shrinking. The theorem does not assert a fixed error allowance as the grid gets finer.

## 1. The decision rule

Let A = 2πω, w = (cos A, −sin A / ω), g = 5 + c/ω and λ = 5/g. The reference has initial state (rs, ωrg). For final states X of the target and Xᵣ of the reference take the sign of

    w·X − λ w·Xᵣ + λ r s.                                      (1)

The scalar sensor can report the projection along the **unit** vector w/‖w‖. Multiply its reading by ‖w‖ in (1). A Euclidean error of size ε on the full state or an error of ε on this unit projection contributes at most ‖w‖ ε to the corresponding unweighted term.

Why λ? It cancels the common 5ωr velocity in the difference of initial states. The additive term restores the known initial height of the weighted reference. The argument below bounds how much the nonlinear motion spoils this cancellation.

## 2. Bounds along each orbit

Use scaled time τ = ωt, state x = (z,v/ω), and the rotation

    Q(τ) = [  cos τ   sin τ ]
           [ −sin τ   cos τ ].

Write F(z) = (1+4z²)^(−3/2), u(τ) = η(τ/ω,0), and

    G(τ,z) = z[1 − (1+η(τ/ω,z)) F(z)] = −u(τ) z + H(τ,z).

In these variables the unperturbed linear oscillator is x′ = (x₂,−x₁). The exact variation formula is

    Q(−τ)x(τ) = x(0) + ∫[0,τ] (−sin q, cos q) G(q,z(q)) dq.      (2)

At A the first component on the left is w·X. We use 17 < A < 18, A < 6π and ∫₀ᴬ |sin q| dq ≤ 12.

Since 0 ≤ 1−F(z) ≤ 6z², in the region |z| ≤ B = 7r,

    |H| ≤ B [6(1+δ) B² + 0.01 B] ≤ 0.006 δ r.
    |G| ≤ 7.006 δ r.

Indeed B ≤ 0.07δ and δ ≤ 0.001. The first inequality splits off (1+u)z(1−F) and the height dependence of η. Every initial norm is at most 6r. By (2) the distance from the oscillator is at most 18 × 7.006 δ r < 0.127r. This excludes a first exit from the region and proves the bounds throughout the period.

## 3. How large is the nominal measurement allowance?

For the ideal oscillator the final physical state is the image of x(0) under V = diag(1,ω) Q(A). We have ‖V‖ < 3, ‖V⁻¹‖ = 1, w = V⁻ᵀ(1,0) and ‖w‖ ≤ 1. After removing the common centre, the projection gap gives radius at least rs/‖w‖. This is exact. On each side the two boundary labels give a vertical segment in initial scaled coordinates, at ±rs with second coordinates from −rc/ω to rc/ω. The point

    V⁻¹ [rs w / ‖w‖²]

has first coordinate rs and norm at most 3rs < rc/ω, so it lies on the positive segment. Its negative lies on the other. Their images attain the projected distance.

For the unperturbed nonlinear equation, G = z(1−F), so the maximum physical displacement from the oscillator is bounded by 3 × 18 × 6(7r)³ ≤ 0.012 δ r. Half the hull distance changes by at most the largest individual displacement, by applying the same bound to every convex combination and then reversing the comparison. Consequently R₀ is positive and

    |R₀ − rs/‖w‖ | ≤ 0.012 δ r.                                (3)

## 4. Sufficiency for a continuous family of laws

Write p = cos θⱼ, so |p| ≥ s, and d = x − λ xᵣ. Initially d/r = (p − λs, sin θⱼ/ω), hence ‖d(0)‖ ≤ r(|p| + s + 0.354). The residual acceleration for d is −u d₁ + H − λ Hᵣ. From (2) and the scalar integral inequality obtained by iterating it,

    ‖d(τ)‖ ≤ exp(18δ) [‖d(0)‖ + 18 × 0.012 δ r]
            ≤ 1.02 r (|p| + s + 0.355).

Use just the first component of (2) for the final decision. The absolute deviation of (1) from rp, divided by r, is at most

    12 δ [1.02 (|p| + s + 0.355) + 0.012].

By (3), independent measurement errors at the stated radius add at most (1+λ)‖w‖ R₀/(4r) ≤ (s + 0.012δ)/2 to this expression. The difference between |p| and the total bound is smallest at |p| = s since 12 × 1.02δ < 1. There the dynamical term is at most 4.808δ because s ≤ 0.013. The remaining signed clearance is at least

    s/2 − (4.808 + 0.006)δ ≥ 1.186δ > δ.

Thus (1) is correct for every target, every time dependence allowed above and every permissible pair of reading errors. In particular this argument controls the full nonlinear equation.

## 5. Necessity, even for a noiseless target

The two boundary labels of interest start at x₊(0) = r(s,g) and x₋(0) = r(−s,g). In the two possible experiments respectively use

    η₊(t,z) = −U(ωt),    η₋(t,z) = U(ωt),
    U(q) = a + b sin(2q),    0 ≤ a ≤ 0.6δ,    |b| ≤ 0.4δ.

Each is smooth, independent of height and bounded by δ. We prove that some pair (a,b) in this rectangle gives **exactly** equal final states. There is no violation of uniqueness of the flow. The laws in the two experiments differ.

Put D = Q(−A)(x₊(A)−x₋(A))/(2r). The mean of the ideal oscillator heights, divided by r, is g sin q. Substitution in (2) gives

    D₁ = s − g (I a + J b) + E₁,
    D₂ =     g (K a + L b) + E₂,

    I = ∫ sin² q dq                 = A/2 − sin(2A)/4 > 8.25,
    J = ∫ sin² q sin(2q) dq         = sin⁴ A / 2,
    K = ∫ sin q cos q dq            = sin² A / 2,
    L = ∫ sin q cos q sin(2q) dq    = A/4 − sin(4A)/16 > 4.

All four integrals are over [0,A]. The remainder E is the integral against (−sin q,cos q) of

    U(q)[(z₊+z₋)/(2r) − g sin q] + (H₊−H₋)/(2r).

Section 2 gives ‖E‖ ≤ 18(0.127 + 0.006)δ < 2.4δ. To get D = 0 we need a fixed point of

    P(a,b) = ( (s + E₁ − g J b)/(g I),  −(E₂ + g K a)/(g L) ).

Here 5 < g < 6 and 0 ≤ J,K ≤ 1/2. The first numerator lies between 8.4δ and 16.6δ and its denominator exceeds 41.25. The absolute second numerator is at most 4.2δ and its denominator exceeds 20. Thus P maps the rectangle into itself.

**Convergence.** For two inputs write m = sup |U−Ũ| ≤ 2‖(a,b)−(ã,b̃)‖∞. In this subfamily H = (1+η)z(1−F). Throughout the region of section 2,

    |∂H/∂z| ≤ 18(1+δ) B² < 10⁻⁷,        |∂H/∂η| ≤ 6B³ < 10⁻⁶ r.

In each experiment the residual G has height derivative at most δ + 10⁻⁷ in magnitude. Changing U at fixed z changes G by at most 7rm. Applying the same integral inequality as in section 4 gives

    ‖x − x̃‖ ≤ 18 × 7 r m exp(18(δ + 10⁻⁷)) < 129 r m.

In the remainder integral the change in U contributes at most 0.127m to the integrand norm, the change in mean height contributes at most 129δm, and the H terms at most (129 × 10⁻⁷ + 10⁻⁶)m. Hence the change in E is less than 9.3 times the input max-norm difference for distinct inputs. The Lipschitz constant of P is bounded by (9.3+3)/20 < 0.62. Iterating inside the closed rectangle therefore gives a Cauchy sequence by geometric summation. Continuity gives the required fixed point.

At that point D = 0, hence the two target states coincide. The correct answers differ. No function of that single state can be correct in both experiments. Together with section 4 this proves the claimed minimum.

## Numerical illustration

For 256 labels the fixed point iteration in [collision.py](collision.py) gives a ≈ 0.000252796325 and b ≈ −0.000022372483. Both laws differ from the nominal acceleration by at most 0.02752% at fixed height and time. With the rounded solver outputs, the endpoint discrepancy was about 1.23 × 10⁻¹⁸ in the original coordinates. The projected reference readings differed by about 2.45 × 10⁻⁷. The two decisions in (1) had opposite signs, as required. The floating-point example illustrates the construction. Equality follows from the fixed point argument.
