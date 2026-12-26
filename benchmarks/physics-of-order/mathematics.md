# From a gravitational trajectory to the order of the observations

[Results](README.md) · [Combinatorics of the surviving question](../one-survivor/proof.md) · [Checks](reproduce.md)

The dynamics give an exact expression for the second derivative of the time map. A quadratic approximation then gives an exact test **for that approximation**. A further one-direction reduction explains how the particular alternating order can arise. We test both approximations against trajectories. No theorem below assumes the approximations are accurate for an arbitrary radius or time.

## 1. What gravity contributes

Use the [previous Sitnikov setup](../three-body-directions/README.md). Two equal masses move on an ellipse and a negligible third mass travels along the perpendicular through the centre. In our units the binary period is 2π. Its instantaneous half-separation is R(t) = (1 − e cos E)/2 with E − e sin E equal to the initial mean anomaly plus time. The third body's state is (z,v).

    z′ = v
    v′ = f(t,z) = −z / (R² + z²)^(3/2)
    f_z  = (2z² − R²) / (R² + z²)^(5/2)
    f_zz = 3z(3R² − 2z²) / (R² + z²)^(7/2)

Let F take initial state to state at a fixed deadline. Let J be its Jacobian and H its second derivative at the nominal starting state. The tangent equation has matrix A with rows (0,1) and (f_z,0). Thus the derivative of det J is tr(A) det J = 0 and det J = 1 throughout. Uniqueness and integration backwards also make the exact time map invertible. The ring of initial conditions stays a simple closed curve.

Every invertible affine transformation preserves balanced linear cuts. Pulling a separating line back through the transformation gives exactly the corresponding split. Arbitrarily large **linear** stretching alone therefore preserves the entire first bank and its derived questions.

Define a trilinear form at the deadline by

    T(a,b,c) = det(Ja, H[b,c]).

The determinant takes its two arguments as columns. Write u(t) for the first row of J(t). The second variation evolves by A H[b,c] plus the vector (0, f_zz (u·b)(u·c)). Differentiate the determinant. Its two homogeneous terms add to tr(A) times the determinant and vanish. H is initially zero. Therefore

    T(a,b,c) = ∫ f_zz(t,z(t)) (u(t)·a)(u(t)·b)(u(t)·c) dt.

This identity is exact and shows that T is symmetric. A direction strongly amplified in height can enter three times. The sign of the force derivative and cancellations over the trajectory also matter. The four independent coefficients can be accumulated while following **one centre and its tangent**. [variation.cpp](variation.cpp) adds the corresponding contributions of the individual force kicks. [crosscheck.py](crosscheck.py) instead solves for both components of H directly.

## 2. When the original order stops working

Take N equally spaced starting directions u on the unit circle, perturbed by radius r. Remove the translation, scale and invertible linear part of the output,

    Z(u) = J⁻¹ [F(x₀ + r u) − F(x₀)] / r
         = u + (r/2) J⁻¹ H[u,u] + O(r²).

The remainder is for fixed centre and time as r tends to zero. Its coefficient can grow substantially over a long trajectory. The quadratic model drops the remainder. Since det J = 1, the two components of J⁻¹ H[u,u] are −T(e₂,u,u) and T(e₁,u,u).

**Median chords.** For 2m distinct points in general position, a proposed cyclic order describes exactly the balanced consecutive halves if and only if every chord from rank i to i+m separates its open forward arc from its open backward arc, with a consistent orientation.

For sufficiency, project onto a rotating normal. At the direction normal to such a chord its endpoints tie at the median. The two adjacent half-blocks occur on its two sides. For a specified oriented half-block, the directions selecting it are a single open interval, since all pairwise projection inequalities across its boundary must hold. The two prescribed neighbour exchanges exhaust the ends of this interval. The chain closes through all the proposed blocks and their complements, leaving no room for a further split. Conversely, if these are all the splits, consecutive exchanges must connect blocks differing in just one element on each side. In this family only neighbouring blocks do so. The boundary directions therefore tie the specified opposite ranks, in cyclic order, giving the chord signs. This is the rotating-line argument behind the [minimum-cut result](../hidden-directions/mathematics.md).

**A scalar test.** Write q for u rotated by π/2 and take another direction v = u cos Δ + q sin Δ. The chord between the quadratic images of u and −u is parallel to u because the quadratic terms agree. Dividing det(u, Z(v) − Z(u)) by sin Δ gives, in the quadratic model,

    1 + r [ A cos Δ + B sin Δ ],
    A = T(u,u,q),
    B = [T(u,q,q) − T(u,u,u)] / 2.

This follows by expanding T(u,v,v) − T(u,u,u). Replacing v by −v reverses the correction. Thus a globally reversed sign is impossible. Excluding ties, the original order survives exactly when

    ρ = r max |A cos Δ + B sin Δ| < 1.

Maximise over the grid of u and the grid spacings Δ except 0 and π. The nearest permitted spacing to atan2(B,A) modulo π gives the inner maximum. [order_score](physics.py) takes linear time in N and does not render the N trajectories. The criterion tests the complete original order. A value above one says nothing by itself about which other order might occur.

## 3. A mechanism for the emerging order

Suppose the integral in section 1 concentrates along one input axis a, so T is approximately λ times the symmetric product of a with itself three times. Our prescribed reduction contracts T in two slots, giving

    t = (T₁₁₁ + T₁₂₂, T₁₁₂ + T₂₂₂),   λ = ‖t‖,   a = t/λ.

This recovers any such single-axis tensor exactly, absorbing the sign into a. For zero t the reduced map is linear. In the positively oriented frame of a and its perpendicular, the reduced quadratic model becomes

    X = cos θ
    Y = sin θ + (K/2) cos² θ,       K = r λ.

This area-preserving shear is an invertible map. It keeps X unchanged. A partition by the median X is still a consecutive half of the starting circle for **every** K. At large K, both sides of the ring run close to the same parabola relative to its overall span. Which pairs of points the balanced cuts can distinguish now depends on sampling.

**Two sharp thresholds for this model.** Use N a power of two, N ≥ 8, and measure angles relative to a. Set h = π/N. Let δ be the unsigned angle of the closest sample to the positive X axis, with 0 < δ < h to exclude repeated X. Set η = min(δ,h−δ). Excluding threshold ties,

    Original order exactly when  K < 2 / [cos δ cos(2η)].
    Order sorted by X exactly when
        K > 1 / [sin(π/4 + δ) sin η sin(π/4 − η)].

For the first inequality, the chord factor of section 2 simplifies to 1 − (K/2) cos θᵢ sin(θᵢ+θⱼ). The maximum absolute product is cos δ cos(2η). The two factors attain these maxima together by using the direction nearest zero and choosing the other one so their sum is closest to π/2 modulo π.

For the second, take a chord between ranks i and i+m in increasing X order. For endpoint angles A,B and third angle C the triangle determinant is D₀ + K D₁, where

    D₁ = (cos B − cos A)(cos C − cos A)(cos C − cos B) / 2.

The D₁ signs give precisely the required separation, as for a parabola. The antipodal triple has the same D₀ and opposite D₁, with its endpoints also opposite in sorted rank. The criterion therefore requires K greater than the largest absolute ratio D₀/D₁. Expanding the unit-circle triangle area and the three cosine differences gives

    |D₀/D₁| = 1 / |sin((A+B)/2) sin((B+C)/2) sin((C+A)/2)|.

In sorted order opposite ranks lie on the same side of the X axis with angles spaced by π/2. This follows by sorting the absolute angles, which alternate between the two sides. The first sine has magnitude at least sin(π/4+δ). The arguments of the remaining sines differ by π/4 up to sign and multiples of π. They are each at least η away from a sine zero. Their product of magnitudes is at least sin η sin(π/4−η). Indeed the minimum on each interval between consecutive zeros after removing the η-neighbourhoods is at an endpoint, by concavity of log |sin| there. The shorter interval gives the stated bound.

To attain both bounds together one can reflect the grid for this absolute-value calculation and take A = δ and B = π/2+δ. Use C = −π/2+δ when δ ≤ h/2, and C = δ−2h otherwise. All are sampled angles. This proves the second threshold.

**Consequence.** The lower threshold approaches two. The upper threshold is at least of order N because η ≤ π/(2N). It can be much larger near a repeated projection. The middle region admits incomplete banks and other complete orders. For example N = 16, angles (2j−0.905)π/16 and K = 16 give a third complete order. [check_model.py](check_model.py) verifies this example and tests both formulae against direct triangle calculations.

Sorting X takes successive samples alternately from either side of the nearest extreme, with original labels 0, −1, 1, −2, 2, … after a suitable shift and reversal. This is the [extremal order](../one-survivor/proof.md) with one same-layer survivor and d+1 shared groupings over d layers. This proves one mechanism that produces the phenomenon. The measured flow also gives less regular orders, including examples with no shared grouping.

## 4. What two extra observations can settle

**Predicting the boundary.** Let p and v be leading left and right singular directions of J, with singular value s. A candidate half begins just after the direction perpendicular to v. Select the nearest sampled diameter to that boundary. At its endpoint u,

    p·[F(x₀ + r u) − F(x₀ − r u)] / (2r) = s(v·u) + O(r²).

The symmetric difference cancels the even terms. Comparing one endpoint with the centre instead leaves an O(r) term after division by r. [compare.py](compare.py) uses the sign of the symmetric difference to keep the boundary or move it by one grid step. This extrapolation need not select the actual surviving grouping.

**Rejecting a proposed half.** This is a separate question. Given a balanced grouping of anonymous rows, request the row identities of those two known opposite starts. If they lie in the same group, the grouping cannot be an original consecutive half. This conclusion is exact and uses no approximation to gravity. The physics suggests which diameter to try.

In a model with no initial correspondences and no other constraints on the unknown permutation, one identified row alone cannot refute a proposed half. A rotation can place it on either side. With two distinct identified rows less than a half-turn apart, both like and unlike answers are compatible with some consecutive half. Opposite rows must disagree. Thus **two identities are the minimum for a possible refutation** in this model, and an opposite pair is the only two-row choice that can do it. An opposite pair split correctly does not certify the rest. Exchanging an unqueried inside label with an unqueried outside one can break contiguity while preserving that observation. A named row identity, a binary comparison of two identities and a simulated trajectory have different costs.
