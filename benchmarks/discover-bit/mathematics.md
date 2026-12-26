# Why two sums can replace the direction bit

[Overview](README.md) · [What was learned](experiment.md) · [When one bit fails](messages.md) · [Run the verifiers](reproduce.md)

These are analytic arguments with real ball calculations for specific inequalities. They are working results awaiting independent review. Section 4 is a characterisation under an extra condition. The observation experiments alone do not imply that condition.

## 1. What the instrument sees

Use the [previous eccentric binary](../unknown-model/binary.md). The binary period is 2π. The target moves in height z perpendicular to the binary plane. Its initial state is one of

    (C + r cos θⱼ, r sin θⱼ),    r = 10⁻⁵,    θⱼ = 2π(j+1/2)/256.
    z* = 1/√8,    h = r sin(π/256),    U = r cos(π/256).

We know |C−z*| ≤ h/4 and have a report Ĉ with |Ĉ−C| ≤ h/20. Decide σ = sign(cos θⱼ). The target's equation uses eccentric anomaly E and half the binary separation a,

    E(0) = φ,    E′ = 1/(1−e cos E),    a = (1−e cos E)/2,
    z″ = F(1+η),    F = −z/(a²+z²)^(3/2),    |η| ≤ 0.001.

Here 0 ≤ e ≤ 0.0214, the initial phase is unrestricted, and the time-dependent disturbance can be piecewise continuous. At scheduled t the one target instrument returns

    m = (z−ℓv)/n + error,    ℓ = t/2,    n = √(1+ℓ²),    |error| ≤ h/4.
    R = (m−Ĉ/n)/h.

The decision rule compares R with a threshold selected by a message from the binary. The earlier observation and its timing remain fixed. The positive results use no terminal information. Section 3 grants an exact terminal target state as well. The later [three-message comparison](messages.md) uses only R and the message in addition to the centre report.

Put s = 1−e cos φ. At the starting epoch use any unit vector u in the plane and either handedness τ = ±1. Let J be a counterclockwise quarter turn. The relative position d and relative velocity w of the two massive bodies in the chosen dimensionless units are

    d = s u,      w = [e sin φ u + τ √(1−e²) J u]/s.

These are the radial and tangential components of the prescribed orbit. In particular s′ = e sin φ/s. Equivalently, in principal axes the separation vector is (cos E−e, √(1−e²) sin E) up to rotation or reflection. Differentiating it gives the displayed formula. The four vectors the camera reports before scrambling are

    P₁ = c + d/2,     P₂ = c − d/2,     V₁ = b + w/2,     V₂ = b − w/2.

The origin c and common velocity b have arbitrary components in [−0.5,0.5]. These are camera coordinates. They do not change the target's axial height or velocity. A second unrelated binary supplies eight more coordinates. All 16 are put through a fixed permutation and sign changes. Up to 0.00001 error in each reported channel is allowed independently in the compact guarantee. Neither the frame nor parameter values are given to the learner.

## 2. Expanding the learned rule

The frozen, rounded matrix gives two integer sums. Number channels from 1.

    L₁ = x₃ + x₁₀ − x₁₅ − x₁₆,
    L₂ = x₄ − x₇ + x₁₁ + x₁₄,
    S = L₁² + L₂² − 2.

The initial bit reports whether S ≥ 0. The trained coefficients and the rounding method are in [the experiment](experiment.md). [certify.py](certify.py) checks every matrix entry against the inverse wiring. In physical coordinates the two sums are the components of d+w, in reversed axis order. The translations, common velocities and unrelated binary cancel. This explains why rotations, reflections and swaps of the two bodies make no difference.

The identities d·w = e sin φ and ‖w‖² = 2/s−1 give the exact formula

    S = 2 e sin φ + (s−1)²(s+2)/s.

The first term is four times s times the initial half-separation rate. It changes sign with radial motion. The second is nonnegative and quadratic in s−1. It can change the reported bit on a slowly contracting binary. For e ≤ 0.0214 its size is at most 0.0214²(1+2/0.9786) < 0.0014. The two instruments can disagree, yet correctly settle the same decision when both choices of threshold work.

### Interval guarantee for the compact instrument

Use the earlier [integral bound](../unknown-model/binary.md) on the signed target reading for each phase and eccentricity box. In particular, the required lower bound on σR before the clock error is

    (0.95 h−Ut/2)/(nh) − 1/4
      − σ t³ ∫₀¹ x(1−x) F′(tx) dx / (2nh)
      − 0.001 t² ∫₀¹ |1/2−x| |F(tx)| dx / (nh).

It bounds all allowed target labels and disturbances together. The velocity and height intervals used for F and its derivative enclose the disturbed paths. See [the preceding implementation](../unknown-model/eccentric.py). A clock error Δ changes the unnormalised projection by at most

    Δ × [U + max(2.002(t+Δ)−0.999ℓ, 2.002ℓ−0.999(t−Δ))].

Indeed the derivative is v−ℓ z″ with ℓ held fixed, and the whole early acceleration lies between −2.002 and −0.999. Subtract this cost divided by nh.

For channel tolerance ν the vector of two sums has error of norm at most ρ = 4√2 ν. The resulting error on S is at most 2ρ√(S+2)+ρ². On each box keep **every** message consistent with this enlarged range, including both sides of a cut at equality. For every such threshold q, require a strictly positive lower bound on σR−σq for both signs. Split remaining parameter boxes until that holds. Failure to prove a box would leave it unresolved.

With the original cuts and threshold values this check covers the entire parameter rectangle using 135 accepted boxes at 0.0095 for a margin exceeding 0.0001 h in measurement units. It covers 0.0094 with 54 boxes. Both claims allow the clock tolerances of [the experiment](experiment.md). The continuous unrounded network has a [separate failure](experiment.md) and does not inherit this certificate.

## 3. Why one linear measurement is insufficient

Here the time is 0.0095, the target projection is fixed as in section 1 and the binary sensor is free to use any **one real affine combination** of all 16 channels. Give its decoder that combination to infinite precision, the centre report, R and even the exact terminal target state. Arbitrary subsequent processing is allowed.

### Two worlds with a common target record

Choose e = 0.0214 and the reflected phases φ₊ = π−1.937 and φ₋ = π+1.937. Use label 192 with C = z*−0.05h and label 64 with C = z*+0.05h. Both allow Ĉ = z*. Their initial heights are z* ± 0.95h and velocities ∓U. Set η = −0.001 σ sign(u−t/2) up to the observation, with u elapsed time. Use exact timing.

[mirror.py](mirror.py) checks that the two signed excesses after adverse measurement error are approximately −0.01106 and −0.01144, both strictly between −0.5 and zero. Varying that error covers a range of length 0.5 in R for each world. Thus R = 0 is possible in both. The magnitudes of d and w are identical and the dot products have opposite signs.

For completeness the later controls are verified separately. Use the [previous endpoint construction](../unknown-model/endpoint.md) with the phase-shift centre ξ = π−3.149, zero shift radius, and parameter square of radius 0.00019. This centre gives the two phases above exactly. Use the new [entry states](mirror/start.csv) and [control coefficients](mirror/fit.csv). The same real ball check gives upper bounds below 0.00001841 and 0.00000667 for the two components of the deviation of the endpoint difference from the control vector. Both are smaller than the square radius. The continuous fixed-point map from that proof therefore gives identical final states. This is a separate calculation because the reflected pair lies outside the original certified shift interval.

### Rotating away any one linear reading

Hold the unrelated binary fixed. Set c = b = 0. For each world separately the contribution of the relevant binary to any linear reading is a continuous function of the planar orientation. Rotating by π negates that contribution. At some orientation it is zero. Use such an orientation for each of the two worlds. Rotating does not affect any target measurement. The fixed bias and other binary contribute the same number, so the entire record can agree. The construction permits zero channel errors, and works even if the linear functional is selected using the common target record.

Section 2 gives a working sensor with **two** linear combinations and one bit sent to the decoder. Two is thus minimal among linear measurements followed by arbitrary processing under this observation model. A purpose-built nonlinear instrument can directly evaluate a single function. The result does not require two transmitted bits.

### Why each of the eight relevant raw channels matters

The same pair gives a second lower bound. Suppose even one velocity coordinate of one body is missing. Point d along that axis. The common tangential speed can be kept identical and only the relative velocity on that axis changes sign. Choose the two common velocities b so the other body's velocity on the axis agrees. This requires shifts of magnitude at most |e sin φ|/(2s) < 0.011.

If a position coordinate is missing, instead align w with that axis. The parallel component of d changes sign and its perpendicular component can be kept fixed, by the equal lengths and opposite dot products. Translate to match the other body's position on that axis. The needed magnitude is |e sin φ|/(2‖w‖) < 0.011. Either construction leaves every other raw coordinate unchanged. The same reasoning applies after sign changes and permutation. Hence no fixed subset omitting any one of these eight channels can suffice, even if it includes all eight unrelated ones. This is a statement about individual coordinates in arbitrary camera frames. It is consistent with using only two precomputed linear mixtures.

## 4. Why equal weights are special

Here is an independent characterisation of the compact form. Suppose a fixed sensor compares the squared length of **two affine linear outputs** with a constant. Demand that for every fixed phase with sin φ nonzero, every orientation, both handednesses, and all fixed camera shifts and unrelated readings, its sign agrees with radial motion for all sufficiently small positive eccentricities. This is an extra asymptotic requirement, stronger than succeeding at the finite decision.

Write its two-vector as A d + B w + f, with A and B real 2 by 2 matrices and f the contribution of the nuisance readings and offset. At e = 0 the same circular state is approached from both radial signs. Continuity forces squared length exactly equal to the cut C for every unit u. Write P = A + τ B J. Since ‖P u + f‖² is constant on the circle, comparison at u and −u gives Pᵀf = 0. Also PᵀP is a scalar multiple of the identity. At least one of the two P is nonzero, since the sensor must depend on the orbit, and any such P has full rank. Hence f = 0 throughout the allowed nuisance range. Both PᵀP now equal C I, with C > 0.

Averaging and differencing the two handednesses gives

    AᵀA + JᵀBᵀBJ = C I,        AᵀBJ is skew-symmetric.

In dimension two the second condition makes AᵀB a scalar matrix. Expand d and w to first order in e. The coefficient multiplying e cos φ in the squared length is

    2 uᵀ (−AᵀA + JᵀBᵀBJ) u.

If nonzero for some u, phases just on either side of zero have opposite radial signs but identical first-order classifications. It must vanish. Therefore AᵀA = BᵀB = C I/2. Both matrices are scaled orthogonal and AᵀB is scalar, so B = ±A. The required positive sign selects B = A. After rescaling and an orthogonal change of the two hidden coordinates this gives precisely **‖d+w‖²−2**. Conversely the exact expansion in section 2 proves radial agreement for each fixed nonturning phase as e tends to zero.

The conclusion is pointwise in phase. Near a turning point the second-order term can dominate. In fact no fixed sensor of this form gives the exact radial sign at all phases for every sufficiently small e. This explains the observed discrepancy and why a different threshold can be useful.
