# From gravitational bending to the questions that survive

[Results](README.md) · [Numerical checks](reproduce.md) · [Earlier arc theorem](../one-survivor/proof.md)

Sections 1–3 and 5 give exact statements with their assumptions. Section 4 introduces a physical approximation. The grid calculation in that section is exact within its rounding model. Section 6 is a measurement proposal with a conditional interpretation.

## 1. A finite measure of bending

Take three Sitnikov trajectories with states Xᵢ = (zᵢ,vᵢ) at the same time. The force is f(t,z) = −z/(R(t)²+z²)^(3/2), with the binary separation specified in [the earlier derivation](../physics-of-order/mathematics.md). Write fᵢ = f(t,zᵢ). Consider the signed double area

    D = det(X₂−X₁, X₃−X₁).

The two terms from differentiating the height differences cancel. Thus

    D′ = (z₂−z₁)(f₃−f₁) − (z₃−z₁)(f₂−f₁)
       = (z₂−z₁)(z₃−z₁)(z₃−z₂) f[z₁,z₂,z₃].

Here the second divided difference is the difference of slopes from z₁ to z₃ and from z₁ to z₂, divided by z₃−z₂. Use continuity at coincident heights. A force affine in height leaves every D unchanged. The actual force can accumulate area of either sign. The three height separations matter together.

On a starting circle of radius r at angles θᵢ, D(0) is 4r² times the product of sin((θⱼ−θᵢ)/2) over i < j. Divide each height difference by its own signed starting chord length 2r sin((θⱼ−θᵢ)/2) to get gᵢⱼ. Then

    D(t) / D(0) = 1 + 2r ∫ f[z₁,z₂,z₃] g₁₂ g₁₃ g₂₃ dt.

This is a finite counterpart to the earlier tangent integral. It holds at any radius. A sign reversal occurs when the accumulated term goes below −1. The initial spacing enters through each secant, the trajectory enters through the height history. Computing a final triangle already gives the net integral by subtraction. That calculation needs the endpoints. Section 4 asks what one centre can predict without them.

## 2. Growing two arcs using area signs

Write N = 2ᵈ ≥ 8, m = N/2. Let C be the order of the measured points, opened and oriented so that every proper prefix P(k) consists of k consecutive starting labels. Use zero-based ranks. Suppose the balanced straight-line questions form the whole consecutive-half bank for C. The [median chord criterion](../physics-of-order/mathematics.md) states that for a suitable direction,

    D(Cᵢ,Cⱼ,Cᵢ₊ₘ) > 0     when 0 < (j−i mod N) < m.

Use the opposite sign for the other open arc. The sign convention is available since reversing the opened list preserves connected growth. General position is assumed. Checking the inequalities suffices to certify an order.

**Construction with a proposed half.** In [fronts.py](fronts.py), propose P(m) from the fastest tangent and also try moving the boundary one label each way. Try both complements. The first state Cₘ outside this half must be one of its two neighbours on the original circle. For each possible Cₘ, a line through C₀ and Cₘ must support the two halves on opposite sides, except for the two points on the line. As seen from Cₘ, the first half must lie in a semicircle of directions and C₀ must be the extreme ray with the prescribed orientation. The mean ray gives a branch for sorting the angles. Check the signs directly.

Now P(1) and P(m+1) are known. At step i from 1 to m−1, the possible Cᵢ are the neighbours of P(i) that still lie in P(m). The possible Cᵢ₊ₘ are the neighbours outside P(i+m). Each list has one or two entries. For candidate pair u,v, any unchosen first candidate x lies later in the first half. Any unchosen second candidate y lies later in the second half. Hence

    D(u,x,v) > 0     and     D(v,y,u) > 0

whenever the respective competitor exists. If one pair passes, both next labels are forced. Repeat. Decline a seed when a choice is missing or ambiguous. Finally test all median chords. This is linear work for growth after seeding, then quadratic for certification. A wrong seed can fail. Neither uniqueness of a local choice nor closeness of the tangent seed is assumed for general flows.

The method uses labelled physical endpoints. The independent earlier reader discovers an order using only the measured coordinates. Agreement of these calculations checks an explanation of the order. It does not turn the sign tests into a prediction from one central trajectory.

## 3. The exact information carried by repeated choices

Measure angles in label spacings. When adding Cⱼ to P(j), write sⱼ = +1 for the right end, −1 for the left, for 1 ≤ j ≤ N−2. The last point closes both ends. Write Mₖ for the midpoint of P(k), unwrapped along the path. Then

    M₁ = C₀,        Mⱼ₊₁ − Mⱼ = sⱼ / 2.
    dⱼ = (sⱼ₋₁ + sⱼ)/2 = Mⱼ₊₁ − Mⱼ₋₁,     2 ≤ j ≤ N−2.

A nonzero dⱼ marks a repeat. Its sign gives the side. Thus every change of midpoint over two steps is a displacement of one label or zero.

Assume also the short-step and three-label conditions of the [earlier theorem](../one-survivor/proof.md). That theorem leaves one same-layer match, P(m), and at most one candidate from each other shift of scale. Width w means w equal answers followed by w opposite answers, repeated. A move 2h → h can only occur at reconstructed phase h. Here h = 1,2,4,…,N/4. It occurs precisely when all the midpoints M(h), M(3h), …, M(N−h) coincide. In fact the next 2h labels must add h to each end to produce runs of width h. Conversely these equal additions build the required runs.

**Signed sum rule.** The move occurs exactly when, for every k = h,3h,…,N−3h,

    dₖ₊₁ + dₖ₊₃ + … + dₖ₊₂ₕ₋₁ = 0.

The sum telescopes to Mₖ₊₂ₕ − Mₖ. The original phase is the first label of P(h) modulo h. This proof includes opposing repeats that cancel.

**Single-direction case.** If all nonzero odd-indexed dⱼ have the same sign, let L be the largest min(j,N−j) at such indices, or zero when there are none. For h ≥ 2 the sums cover every odd index strictly between h and N−h exactly once. No cancellation is possible, so the move survives precisely for **h > L**. For h = 1 every even repeat must vanish. This separation of even and odd positions explains why moving one repeat by one label can change many matches.

**The final alternating question.** For any connected growth, it moves to original width v ≥ 2 exactly when the repeats are at all positive multiples of 2v below N and nowhere else. For v = m this list is empty.

To prove it, ranks zero and one are original neighbours with opposite colours. They straddle a boundary between two runs. The original colours at equal distances outward from that boundary are opposite. Suppose j labels have been used on each side. The next two available points have opposite colours and the first must have the colour of rank zero. The second must extend the other arm. Indeed taking the same arm twice would require a colour change there and would leave both available next colours equal to the second one, as v ≥ 2. The next even rank would be impossible. The closing pair is forced by the two remaining labels. Induction gives one extension on each arm in every pair. The arm chosen first flips after every v pairs, giving exactly the stated repeats. Conversely that repeat list forces those same pairs and flips, hence runs of length v. This finishes the full classification under the stated conditions.

The code in [survival.py](survival.py) checks every predicted phase and width against direct binary equality, allowing complements. [small.py](small.py) enumerates the growth words for N = 8 and 16 independently of the simulations.

## 4. A forecast from one central trajectory

Take the unit input a of largest linear stretch, b its positive perpendicular and Δ = 2π/N. Use the [previous symmetric tensor](../physics-of-order/mathematics.md) T(u,v,w) = det(Ju,H[v,w]) for the time map with derivative J and second derivative H. Orient a so that K = r T(a,a,a) is negative. Put B = −r T(a,b,b). The sign convention chooses which end of the bent ring opens first.

After removing the linear part, the first coordinate has a mixed term Bxy in the quadratic approximation. It shifts the two arms horizontally relative to each other. A useful reduced model for a very bent image is

    X = x + Bxy,      Y = y + (K/2)X²,       (x,y) = (cos θ,sin θ).

We retain the most amplified bend, with both arms following it in the displaced coordinate. This is a modelling choice. Other quadratic terms and higher derivatives of the true flow can matter. Even a very accurate central tangent does not bound this error.

Consider the two possible next points when the new prefix would have length k. Their starting angles are u ± α, where u is the previous midpoint relative to a and α = πk/N. The horizontal difference is

    2 sin α [−sin u + B cos(2u) cos α].

The point one half-order away is near horizontal coordinate y₀ = cos β, with β = π((k + m) mod N)/N. This is the opposite *rank*, usually a different label from the opposite start. At small u, B, the oriented area in section 2 has a contribution 2 sin α (cos α − y₀) from the unbent circle. The parabolic term is exactly (K/2) times the product of the three horizontal differences in the order of section 1. Substituting the leading horizontal gap gives the approximate zero of the area,

    uₖ ≈ B cos α + 2 / [K (cos α − cos β)].

This keeps terms of first order in B and 1/K for a near tie, taking the opposite point at its leading position. At the middle k = m the choice of opposite extreme changes. We use the average of the two limiting corrections, zero. The estimate extrapolates to the first point too. These prescriptions need testing against the full motion.

A right extension raises the midpoint by half a spacing. A left extension lowers it by the same amount. We model the resulting midpoint by rounding the axis angle plus uₖ to the nearest allowed midpoint. Odd k require a starting label and even k a gap between two labels. Sometimes these rounded values fail to form a path of half steps. The code counts that as a failed prediction of the full profile. Individual width comparisons still make sense in the rounding model.

**Grid rotation law.** For a candidate move 2h → h, the relevant k are the odd multiples of h. They have the same parity. Let Wₕ be the range of the predicted angular offsets at those k. If the sampling origin is uniform over one spacing, the chance of a common rounded midpoint is exactly

    max(0, 1 − Wₕ / Δ).

Indeed the interval from the smallest to the largest offset must miss the boundaries between rounding cells. It spans a fraction Wₕ/Δ of the spacing until that fraction reaches one. With eight equally spaced rotations the discrepancy from this continuous prediction is at most 1/8 in the rounding model, excluding ties. Larger errors are evidence against the model for that setting. A uniform phase law need not apply after selecting only the phases at which a particular kind of reconstruction occurred. We separately tabulate settings eligible on all eight grids.

## 5. A sharp measurement tolerance

Allow an arbitrary displacement of each measured point by at most ε, in the Euclidean height and velocity coordinates of the experiment.

**Whole order.** For every median chord and third point let D be its signed double area and L the longest side of that triangle. The distance to the first possible failure of the strict median tests is

    ε_order = min |D| / (2L).

A triangle can be made collinear within ε exactly when its vertices fit in a strip of width 2ε. The narrowest strip for a triangle has width equal to its shortest altitude. To see this, rotate its normal. While the two extreme vertices stay fixed, the width is their positive projected difference. Its second angular derivative equals minus that width, so its minimum is at the end of such an interval. There two vertices tie, making the strip parallel to a side. Taking the longest side gives the shortest altitude. At equality move the vertices to the centre line. Just beyond, a strict sign can reverse, with a disjoint median test left untouched. This excludes even a global reversal. Below the minimum, every required sign stays fixed. Collinearities away from the median do not affect this argument.

**One given half.** Let A and B now denote the convex hulls of its two groups of measured points. This half can be separated strictly until the first possible contact at

    ε_half = distance(A,B) / 2.

Each convex combination moves by at most ε. Conversely, translate the two entire groups towards each other along the segment between the closest hull points. At the threshold their hulls meet. The code checks both the vertex-to-edge distance and the gap along a supporting direction. It ranks the selected half against the others, excluding a competitor early only when a pair of points it separates gives an upper bound too small to win.

These two radii protect different properties. The first protects every sign specifying the order. The second protects the availability of a particular line division. A robust half can remain available after the observed bank ceases to be a circle. Units and relative scaling of the two coordinates affect the numbers.

## 6. Asking about one move

For h = N/4 the only two midpoint sizes are h and 3h. The four endpoints to compare are near angles ±π/4 and ±3π/4 from the fast axis. Start at the nearest grid label k to that axis, and take the two pairs of measured positions pᵢ⁻,pᵢ⁺ at these offsets. Denote their two midpoints by mᵢ and their differences by dᵢ. If one line contains all four endpoints, both residuals

    det(dᵢ, m₂−m₁)

vanish. Approximate the change of each endpoint with grid position using its next positive neighbour, four further identities. Estimate a separate translation of each pair by a single Newton step on the two residuals. In [probes.py](probes.py) the diagonal contribution to the Jacobian differentiates dᵢ. The other term differentiates the line between the two midpoints. A common floor for the two estimated label positions selects the same half-integer midpoint. Subtract (h−1)/2 to obtain the starting label modulo h. This estimates the original question. The four-point comparison only checks opposite signs of the residuals. It can miss different cells lying on the same side of the tested grid line.

**Matching the measurement.** With the rows shuffled, first recover a cycle or decline. Ask which rows correspond to the eight specified starting labels. If their ranks still agree up to rotation and reflection with the original circle, decline to infer a move. Otherwise test the predicted original question on the eight labels against every measured consecutive half, identifying complements. If none agree, reject the proposal. If several agree, ask for the predicted original side of a measured row on which the remaining candidates divide as evenly as possible. Repeat until one remains.

This method can refute a proposal with inconsistent revealed rows. Uniqueness among the compatible candidates is conclusive **conditional on the predicted question truly occurring**. Unqueried row identities could otherwise be interchanged across the boundary while preserving the known answers. With q remaining candidates and only binary replies on individual rows, even in the presence of a correct candidate the worst case needs at least ceiling(log₂ q) more replies. We make no minimality claim for the eight initial identities or for the full procedure.
