# From the force law to a tolerance

[Results](README.md) · [Reproduction](reproduce.md) · [Earlier physical derivation](../physics-of-order/mathematics.md) · [Arc theorem](../curvature-resolution/mathematics.md)

## 1. What can fail

Let N be a power of two at least eight, m = N/2 and Δ = 2π/N. Initial states are x₀ + r uⱼ with uⱼ = (cos θⱼ, sin θⱼ) and θⱼ = (j + offset) Δ. At the chosen deadline the states are Zⱼ = F(x₀ + r uⱼ). Units and relative scales of height and velocity are fixed. Every proposed half H contains m labels. Its complement represents the same question. Write A and B for the two sets of final points.

    R(H) = dist(conv A, conv B) / 2.

For a displacement of at most ε per point, each convex combination moves by at most ε. If ε < R, the hulls stay disjoint and a line still separates them. At ε = R translate both classes towards one another by R along the closest segment. Their hulls meet, so strict separation can fail. Touching or overlapping classes have R = 0. This also proves that R changes by at most ε if every state moves by at most ε. We protect the same labelled partition with a freely chosen line. Recovering the whole circular order is a [different property](../curvature-resolution/mathematics.md).

**A small witness for every positive planar margin.** Let w be the unit vector along a closest segment, pointing towards A. The closest points lie on supporting faces of the two polygons perpendicular to w. In the direction along those faces, their projected intervals overlap, since the closest points have equal tangential coordinate. A point interval is allowed. An endpoint of at least one interval belongs to the other. Thus a vertex of one hull and a point on a segment of the other attain the same distance. A vertex is a sampled state, so at most three states suffice. If both points are vertices two suffice. An interior perpendicular foot with no equally close opposing pair needs three. The result includes hulls that are segments or singletons.

The witness is an upper limit on any larger collection with the same labels. If each remeasured witness point has error at most η, half the measured point-to-segment distance plus η is still an upper limit on the underlying tolerance. A smaller value than a claimed safety threshold refutes it. An arbitrarily close unobserved opposite-class point could invalidate a larger value. Identifying the witness in advance requires a model or some other source of information.

## 2. A calculation at the central orbit

For binary eccentricity e and starting mean anomaly M, write ρ = (1 − e cos E)/2. The Sitnikov equations in our units are

    E − e sin E = M + t
    z′ = v
    v′ = −z / (ρ² + z²)^(3/2).

The two rows of the Jacobian J of F evolve by left multiplication by the tangent matrix with rows (0,1) and ((2z² − ρ²)/(ρ² + z²)^(5/2),0). Its trace vanishes, hence det J = 1. Write a for a fast unit input and p for the associated output with Ja = σp and σ ≥ 1. The perpendicular unit input b has stretch 1/σ. For equal singular values the axis choice is arbitrary.

Each original consecutive half separates the labels j and j+m. For **every** such half,

    R(H) ≤ minⱼ ‖D(uⱼ)‖
    D(u) = [F(x₀ + r u) − F(x₀ − r u)] / 2
         = r Ju + r³ D³F[u,u,u] / 6 + r⁵ D⁵F[u,u,u,u,u] / 120 + O(r⁷).

The first inequality uses only opposite pairs. Even orders cancel exactly in the difference. The expansion holds as r tends to zero at fixed time. Neither the remainder nor the position of the limiting pair is assumed small at long deadlines.

Take the two grid diameters bracketing the weak axis b. For each direction integrate a truncated power series in the starting displacement s, with initial state x₀ + s u. If U = ρ² + z² and q = U^(−3/2), then 2U dq/ds = −3q dU/ds. Comparing coefficients gives

    q₀ = U₀^(−3/2)
    qⱼ = −Σᵢ₌₁…ⱼ (1 + i/(2j)) Uᵢ qⱼ₋ᵢ / U₀.

[model.cpp](model.cpp) uses these coefficients for each force kick, with its weight absorbed in q. The constant term follows the same central trajectory. The tangent is computed first to select the directions, then the centre is replayed with derivatives. No off-centre state is integrated for these estimates. Use the smaller length of the two truncated differences. Project them on p to predict on which side the two boundary labels fall, allowing a shift by one label. The truncated result is an estimate. Even exact opposite-pair lengths can overstate the true margin when a segment is closer.

## 3. What the sampling angle does

Let δ ∈ [0,π/N] be the distance in angle from b to its nearest sampled direction. The distance for a is the same since N is a multiple of four. In the simplest projected model X = A cos θ with θ measured from a and A = rσ. The half X > 0 has radius A sin δ when there are no ties. The two closest opposite projections are ±A sin δ.

This remains exact on the parabola (A cos θ, C cos² θ). The same pair has equal height, so separation in X attains the pair bound. With the transverse term (r/σ) sin θ restored in the second coordinate, the same argument brackets the radius in this shear model,

    A sin δ ≤ R ≤ √[(A sin δ)² + (r cos δ / σ)²].

Under a grid rotation uniform over one spacing, δ is uniform on [0,π/N]. For 0 ≤ ε ≤ A sin(π/N), the pure projected model gives

    Pr(R > ε) = 1 − (N/π) arcsin(ε/A).

Above the upper endpoint the probability is zero. At a fixed fractional grid position λ = Nδ/π, the margin is approximately rσπλ/N for large N. A larger stretch opens it, finer sampling places points closer to the division. This is a statement about a particular question and an absolute per-point error allowance.

The best placement in the projected model puts b midway between samples. If a has angle α in the original frame, rotate by choosing offset = fractional part of (α/Δ + 1/2). This does not require knowing the measured order. A real flow can change the ideal placement. The paired design test uses the exact tangent-defined split separately on the original and rotated starting grids.

## 4. An exact ordering of fragilities on a parabola

The [earlier curvature tensor](../physics-of-order/mathematics.md) is T(u,v,w) = det(Ju,D²F[v,w]). Put K = r T(a,a,a). Retain only the leading horizontal stretch and the quadratic displacement in the perpendicular output along the fast input. Up to reflection and translation this gives

    (X,Y) = (A x, C x²),   x = cos θ,   A = rσ,   C = r |K| / (2σ).

Indeed the perpendicular component of D²F[a,a] is T(a,a,a)/σ. The simplification drops transverse thickness, horizontal changes and higher derivatives. The following calculation is exact for this curve when A,C > 0 and 0 < δ < π/N.

Order the samples by decreasing x, starting at rank zero. Let Rₖ be the radius of the consecutive block of m samples beginning at rank k. The two classes are complementary, so consider 0 ≤ k < m. We already have R₀ = A sin δ. Reflection x ↦ −x gives Rₘ₋ₖ = Rₖ for k > 0. Reduce to 1 ≤ k ≤ m/2 and put

    t = kπ/N
    η = δ for even k,    η = π/N − δ for odd k.

The angles folded onto [0,π] alternate between offsets +δ and −δ around grid multiples. The four relevant x values are

    u = xₖ₋₁   =  cos(t−η)     v = xₖ     =  cos(t+η)
    w = xₖ₊ₘ₋₁ = −sin(t−η)     l = xₖ₊ₘ   = −sin(t+η).

The selected middle points have w ≤ x ≤ v. The others have x ≥ u or x ≤ l. The chord joining u to l has equation Y = C(Sx − ul) with S = u+l = (cos t − sin t)(cos η − sin η). Its vertical clearance above the curve on the middle interval is C(u−x)(x−l). Concavity puts its minimum at an endpoint. The value at v is smaller or equal since v+w ≥ S. All outer points lie on or above the chord.

The perpendicular foot from v lies on that chord segment. The shift to the left in x units, divided by v−l, is

    C² S (u−v) / (A² + C² S²).

For t = π/4 it vanishes. Otherwise t ≤ π/4 − π/N, so tan t ≤ tan(π/4 − η) and u−v = 2 sin t sin η ≤ S. The ratio is at most one. The projected gap therefore equals the hull distance. Halving it gives

    Rₖ = C sin t sin η [cos(t+η) + sin(t+η)] / √[1 + (C S / A)²].

For a fixed parity, η stays fixed. The t-dependent numerator factor has derivative cos(2t+η) + sin(2t+η) > 0 throughout this range. The denominator decreases. Thus Rₖ increases towards the middle separately in each parity class.

## 5. Why the outer two tests suffice in that model

A width h question alternates h equal answers and h opposite answers. In the [arc classification](../curvature-resolution/mathematics.md), a measured question of width 2h that agrees with an original question of width h must start at measured phase h. Here h is a power of two at most N/4. Form the XOR of the measured consecutive half tests with starts

    k = h, 3h, 5h, …, m−h.

Each factor changes value at k and k+m. In combination those changes give exactly the required runs, up to global complement. We protect the continued availability of **every factor in this fixed representation**. Its sharp radius is the minimum of their radii. Below the minimum all remain available. At the minimum one can fail. This says nothing about an alternative implementation of the same output.

All these k have the same parity. Section 4 proves that the least radius on the parabola occurs at h and m−h, coincident when h = m/2. For even h with h/2 also even, the angle η is unchanged on halving. At small h/N the formula gives R(h/2) divided by R(h) tending to 1/2, since sin t is asymptotic to t and the other factors have the same nonzero limit for the ratio. The step from h = 2 to h = 1 can change η. The final alternating question combines all m half tests and includes k = 0.

**Use in the physical flow.** Let P(k) be the first k labels of an opened growing arc. The measured half beginning at k is P(k+m) minus P(k). When the move exists, the midpoints at all odd multiples of h coincide at some c. Its original phase is (c − (h−1)/2) modulo h. For a proposed c, the two intervals in this difference have four boundaries. Simulate the neighbouring labels on each side, at most eight points per proposed parent. Try the nearest compatible midpoint to a and its two neighbours. Take the candidate with greatest minimum margin over the two outer parents. Ties follow [predict.py](predict.py). The alternating question uses a separate limited search, allowing equal or different adjacent odd midpoints on either side of m, with predicted widths m or m/2. The exact classification allows more possibilities.

For a **correct** parent assignment, dropping points or dropping entire required parents can only raise the minimum. The candidate search can also propose the wrong partition. The physical agreement of the limiting parent with the parabolic rule is empirical. The full parent lists and XOR identities are evaluated separately in [score_rings.py](score_rings.py).

## 6. A numerical interval before observation

For the original half choose the four weak-axis boundary points and the two labels nearest ±a. The ten-point variant includes the immediate neighbours of both fast labels. Test the tangent half and its one-label shifts on the sample. Retain the greatest subset margin U and its separating unit normal w, oriented towards the selected class. The hybrid substitutes fifth-degree expansions for the four weak points and simulates only the fast pair. Only actual subsets of the same computed ring give an upper bound.

For that nominated split, evaluate the projections of **all** simulated states on w,

    L = max(0, minᵢ∈H w·Zᵢ − maxⱼ∉H w·Zⱼ) / 2.

The fixed-axis gap is achievable, and omitting constraints can only increase the optimal gap. Hence L ≤ R ≤ U for the computed point set, up to numerical roundoff. The optional 16- and 32-direction screens use subsets in this step. Their gaps can exceed R. They cannot certify a lower bound. If all starts have been simulated, the full hull calculation gives R directly and supplies the witness in section 1.

Suppose the true endpoint of **each** label differs from its simulated one by at most β, including any solver, calibration and model error. Then the underlying radius lies in [max(0,L−β), U+β], or within β of the direct simulated margin. The latter warrants a positive guarantee for a noise budget ε only when R > ε + β. If R + β ≤ ε, some allowed perturbation can defeat strict separation. Otherwise the comparison is inconclusive. These statements are conditional on an independently defensible β. Agreement of numerical solvers on selected cases does not supply it.
