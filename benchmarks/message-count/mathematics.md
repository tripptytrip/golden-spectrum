# When an additional message becomes necessary

[Overview](README.md) · [Training](experiment.md) · [All counts](data/summary.csv) · [Reproduce](reproduce.md)

These are computer-assisted working proofs. The physical arguments use outward-rounded real balls at 180-bit precision, with independent review still needed. All claims concern a **single preselected message** about a prescribed binary, a calibrated centre and a single fixed target projection. No final state, second target reading, or adaptive reply is available.

## 1. Why the gate can count

On calibration row i let Nᵢ be the largest target reading from below the centre, Pᵢ the smallest from above and [lᵢ,uᵢ] the possible reports of the orbital score. A contiguous score segment requires one threshold q that works on every row whose interval intersects it. Strict separation is equivalent to

    max Nᵢ < q < min Pᵢ.

The learned integer neuron evaluates the sign of max Nᵢ − min Pᵢ. A common positive change of scale and a common offset preserve this decision. The other coefficients vanish. This is the connection between a local split decision and an arbitrary message count.

**Finite result.** Under exact comparisons the rounded rule uses the fewest ordered score segments with a single strict threshold per segment, or detects impossibility.

Consider the first score at which extending the current group fails. Two rows force the maximum lower endpoint to reach or exceed the minimum upper endpoint. A single row can play both roles. If the two score intervals overlap, a common report already requires contradictory threshold choices. Otherwise a cut is required between them. The right-hand row enters at the failing score, since every earlier prefix was feasible. Place a cut in the last open gap between consecutive distinct score endpoints before that entry. All constraints on the finished prefix are compatible. Every row extending past the cut remains active for the next prefix.

The next conflicting pair either overlaps or forces a cut in a new gap to the right. Indeed the surviving rows end at or beyond the previous failing entry, and so do all later arrivals. The required gaps have disjoint interiors, with equality at any shared score assigned consistently to just one segment. Equivalently one can partition the ordered list of distinct score endpoints into blocks. A cut goes between two successive endpoints. The greedy procedure places one cut per forced gap. This proves minimality by induction. An unresolvable conflict may be detected on re-entry after a reset. Termination follows because every successful cut passes a new endpoint.

The [separate test](checks.py) enumerates all final blocks of every prefix on 2,048 small random instances, including ties, intervals and infeasible cases. It agrees with both the gate and a direct search for disjoint forced gaps. Floating-point computations on labelled samples propose counts. For the physical problem the next sections establish stronger bounds that allow **arbitrary decoders and arbitrary partitions** of the stated orbital information.

## 2. Physical experiment

Use the [eccentric system and camera](../discover-bit/mathematics.md). The binary has period 2π. With z* = 1/√8 and r = 10⁻⁵ let

    θⱼ = 2π(j+1/2)/256,     h = r sin(π/256),     U = r cos(π/256),
    z(0) = C + r cos θⱼ,    v(0) = r sin θⱼ,     j = 0,…,255.

Here |C−z*| ≤ h/4 and the centre report satisfies |Ĉ−C| ≤ h/20. Decide σ = sign(cos θⱼ). Eccentricity e is in [0, 0.0214] and the phase φ is unrestricted. With E the eccentric anomaly and a the half-separation,

    E(0) = φ,   E′ = 1/(1−e cos E),   a = (1−e cos E)/2,
    F = −z/(a²+z²)^(3/2),   z″ = F(1+η),   |η| ≤ δ = 0.001.

Allow piecewise continuous disturbances. Schedule the instrument at t, with actual time τ satisfying |τ−t| ≤ 3 × 10⁻¹⁰. The projection uses the scheduled tilt ℓ = t/2 and n = √(1+ℓ²) even if the clock slips. The normalised report is

    R = [z(τ)−ℓv(τ)−Ĉ]/(nh) + ε,    |ε| ≤ 1/4.

The orbital encoder sends a symbol before seeing R. The receiver knows the schedule, Ĉ, the message and R. The two main information budgets are complete knowledge of the true initial binary at the encoder, or access to just the noisy learned scalar. The latter is computed from 16 scrambled channels, numbered from 1,

    L₁ = x₃ + x₁₀ − x₁₅ − x₁₆,    L₂ = x₄ − x₇ + x₁₁ + x₁₄,
    reported score = L₁² + L₂² − 2.

Without channel error this is S = ‖d+w‖² − 2 for relative position d and velocity w. For s = 1−e cos φ it equals 2e sin φ + (s−1)²(s+2)/s. The [matrix expansion](../discover-bit/certify.py) checks the recovered wiring. Independent channel errors of magnitude at most ν = 0.00001 can change each sum by up to 4ν. The two sums have disjoint inputs. With ρ = 4√2 ν the score error is bounded by 2ρ√(2+S)+ρ². Setting ν = 0 gives a clean scalar that any exact orbital observer can compute.

## 3. Why fewer messages fail

Fix e = 0.0214 and Ĉ = z*. For each sign choose C = z*−σh/20 and (z(0),v(0)) = (z*+0.95σh,−σU). These are allowed approaching labels 192 and 64. Take τ = t+σ × 3 × 10⁻¹⁰. Use η = σδ until τ−ℓ, then −σδ. Let P be the resulting positive-class reading at the adverse error and N the negative-class reading at its own adverse error. The [adverse path integrator](../discover-bit/adversary.py) bounds these particular histories. Varying ε fills the respective intervals

    [P, P+0.5]    and    [N−0.5, N].

Two orbital inputs i and j cannot receive the same message if 0 ≤ Nⱼ−Pᵢ ≤ 1. The decoder could then see the same R, the same Ĉ and the same message with opposite true signs. Different pairs can use different common readings. A set of k pairwise incompatible inputs needs at least k distinct symbols. A conflict within a single **true** binary defeats any message based on that binary, no matter how detailed.

**Complete orbital information.** The [first witness search](lower.py) uses one true phase per input and the same binary for both signs at that phase. Other orbital information, orientation and nuisance coordinates can be fixed consistently. [The checked phases](data/lower.json) give lower bounds including 3 at 0.009529, 20 at 0.00966 and single-binary impossibilities at 0.00967 and 0.00968. At a count of one the lower bound is trivial.

**Noisy score.** The [second search](noisy.py) uses one reported score per input. Two physical phases may now give the positive and negative examples for that score. For each, rotate d+w to the diagonal so that each clean sum equals √((2+S)/2). To hit a report y, adjust each channel in its sum with the appropriate sign and magnitude

    |√((2+y)/2) − √((2+S)/2)| / 4.

Each such magnitude is checked below ν. The encoder sees exactly y in both cases. The following [example](data/witnesses.json) at 0.009528 is displayed in increasing score order. All entries are rounded.

| Score | N | P |
|---:|---:|---:|
| −0.03947903 | +0.01462805 | +0.05916424 |
| +0.00159463 | −0.01420414 | +0.01459324 |
| +0.04013682 | −0.05937379 | −0.01423894 |

The first N exceeds the second P by about 0.0000348. The second N exceeds the third P by about the same amount. The first N also exceeds the third P. All differences are below one. Thus every pair requires different symbols. This holds even if the decoder is nonlinear. It does not rule out another use of the full noisy camera vector.

At 0.00966 the [23 scores](data/noisy.json) require 253 pair comparisons. All are verified. The numerical search sorts candidate threshold intervals by their upper endpoints and seeks successive disjoint intervals. Its optimality is immaterial to the physical proof. Each reported pair is rechecked with interval arithmetic. Fewer messages are impossible by the checked inequalities alone.

## 4. Why the chosen counts suffice

The upper bound gives an actual threshold per message. For each rectangular box in e and φ retain every message compatible with its noisy score interval, including both sides of a cut at equality. Check both signs for every retained message. In the separate [ideal construction](ideal.py) the exact encoder can instead select any one threshold verified for that entire box. Repeatedly subdivide boxes without a strictly positive lower margin. A failed enclosure is inconclusive.

The [original verifier](../discover-bit/certify.py) uses the [integral bound](../unknown-model/binary.md) from the equations. At nominal time integration by parts cancels constant acceleration because ℓ = t/2. For a threshold q the signed margin σ(R−q) is bounded below by

    (0.95h − Ut/2 − δt² A − σt³ B − clock)/(nh) − 1/4 − σq,
    A = ∫₀¹ |1/2−x| |F(tx)| dx,
    B = ∫₀¹ x(1−x) F′(tx)/2 dx.

Here F′ is taken along the actual disturbed path. The clock allowance is a bound on |τ−t| times the supremum of |v−ℓz″| over the clock range. The [tube calculation](../unknown-model/eccentric.py) gives 1 < |F| < 2 on all these early paths.

### A sharper enclosure for small gaps

[The second verifier](tight.py) first deals with every label except the two closest approaching starts. Relative to the bound above they have at least the following extra initial contribution in units of h, using x = π/256,

    min(sin(3x)/sin(x)−1, Ut/h) / n.

The first term handles more distant labels. The second handles the nearest receding labels. The verifier uses broad enclosures of A and B for this step. For the two remaining labels it can confine the initial height to z* ± 1.25h and, where needed, use the velocity −σU and height z*+σh ± h/4 separately. It encloses acceleration along the tube and refines it with the integrated displacement. With I an interval for z″, the clock derivative is enclosed by [−U,U] + [t−Δ,t+Δ]I − ℓI for Δ = 3 × 10⁻¹⁰. The two occurrences of I allow independent values.

The [weighted integral calculation](moments.py) avoids replacing a whole time strip by its worst endpoint. Set D = a²+z² and H = 3ze sin E/4 + (2z²−a²)v. Then

    F′ = H D^(−5/2),             D′ = e sin E/2 + 2zv,
    H′ = ve sin E/4 + 3ze cos E/(8a) + 4zv² + (2z²−a²)z″,
    F″ = [H′ − 5H D′/(2D)] D^(−5/2).

No derivative of the disturbance is needed. For either integrand g = |F| or F′ on a strip [a₀,b₀] with midpoint m and nonnegative weight w, enclose g(tm) and bound its time derivative in J over the strip. The integral belongs to

    g(tm) ∫ w + t J ∫[a₀,m] w(x)(x−m) dx + t J ∫[m,b₀] w(x)(x−m) dx.

Use independent interval slopes on the two halves. This follows by integrating the derivative bound from m on each side. Piecewise continuity suffices. The weights are polynomial on each strip because the grid splits at 1/2. Their signed moments are integrated exactly up to outward rounding.

[The stored thresholds](data/policies.json) work at 25 numerical schedules. For 0.00966 substitute the [corrected thresholds](data/stress.json). [Clean scalar fits](data/precision.json) achieve the lower exact counts at the five schedules where the noisy score costs more. At the other feasible schedules the noisy certificate already covers clean readings. Thus the clean scalar matches the full-information lower bound at every tested schedule. [The controller](controller.py) rechecks both bounds before using a policy.

## 5. The two deadlines

The extra noisy calibration works at 0.0095278. The clean scalar gives two messages at 0.0095285. [The window calculation](window.py) verifies the three-message noisy policy from 0.009528 and the two-message clean policy from 0.0095285 on the **entire closed interval [0.0095279, 0.0095285]**, with ℓ following the schedule. A two-phase conflict supplies the lower bound of two there.

To prove three-way conflicts over time intervals, switch the disturbance at τ/2 in the witness histories. This is another admissible choice. The earlier integral calculation gives the signed margin M at the actual tilt τ/2 and the average acceleration, hence v(τ). Writing nᵤ = √(1+u²/4), convert back to the scheduled tilt with

    R = σ[(M+1/4)nτ/nt − 1/4] + (τ−t)v(τ)/(2h nt).

[All three inequalities](data/window.json) hold for the noisy reports on [0.0095279, 0.009529]. Three fixed true phases 1.2158, 0.0047 and −1.1912 give the same obstruction for any exact encoder on [0.0095286, 0.009529]. The [previous three-phase calculation](../discover-bit/messages.py) covers [0.009529, 0.011491] at zero clock offset, an allowed special case. The [circular impossibility](../latest-reading/finite.md) continues through the end of the experiment at one binary period.

Consequently the supremum of times at which one bit can guarantee the decision lies in

| Encoder input | Lower endpoint with a working policy | Upper endpoint with an obstruction |
|---|---:|---:|
| Noisy learned score | 0.0095278 | 0.0095279 |
| Clean learned score or exact binary | 0.0095285 | 0.0095286 |

These bounds do not require monotonicity. They leave the exact switching times open. The individual larger counts in the sweep make no assertion about untested intervening times.
