# What should the next observation calibrate?

[Overview](README.md) · [Unknown-law theorem](theorem.md) · [Run the instrument](reproduce.md)

The [finite experiment](theorem.md) allows a target reading of precision h/4. Suppose the true starting centre is known only within h/4. Compare two ways to improve our information before taking that target reading.

1. Learn the entire background equation, with the starting centre still uncertain.
2. Measure the starting centre to within h/20, leaving the equation unknown.

The unpredictable residual acceleration w remains in both cases. Knowing the equation here means knowing the background force function, without a record of future disturbances.

**Result.** At time 0.0094 the second option guarantees an answer across both model classes. The first still allows two experiments with identical readings and opposite answers. Even learning the exact background function can therefore buy less guaranteed time than one independent centre reading. This is a worst-case comparison for the specified information and error budgets.

## 1. How much does knowing a constant acceleration buy?

Consider a background acceleration equal to a known nominal value −f plus a fixed unknown offset β with |β| ≤ B₀. Use f = 8/(3√3) and 0 ≤ B₀ ≤ 0.4. This is a subfamily of the rate-limited models. With small offsets in the obstruction it is also inside the local position bounds. There is still a residual |w| ≤ A = f/1000. Keep the notation D = d h and ε = k h with d,k in [0,1/4].

For a reading (z−ℓ v)/√(1+ℓ²), compare with the unit projection of the nominal centre under −f. For 0 ≤ ℓ ≤ t define

    Q = [(t−ℓ)² + ℓ²]/2,
    P(t,ℓ) = h−D−U(t−ℓ)−A Q−B₀ t |t/2−ℓ|−ε√(1+ℓ²).

This is a lower bound on the signed excess before normalising. The term in B₀ follows by integrating a constant. The term in A integrates the absolute value of the same kernel.

On 0.0066 ≤ t ≤ 0.014, P is strictly concave in ℓ and is increasing up to t/2. Its derivative at ℓ = t from the left is negative since U < At. Choose

    ℓ = t/2                     if B₀ ≥ U/t − ε/(2 n(t)),
    U + A(t−2ℓ) − B₀ t = ε ℓ / √(1+ℓ²)        otherwise, with ℓ > t/2.

Here n(t) = √(1+t²/4). In the second case the optimum decreases in value with t since the partial derivative of P is −U − (A−B₀)(t−ℓ) and B₀ < U/t < A. In the first case use the decreasing midpoint formula in the theorem. The maximum is continuous, positive at 0.0066 even at the largest errors and negative at 0.014 even for B₀ = d = k = 0. The midpoint works for earlier times as well. Let τ be the unique zero of the maximum on this interval.

### An obstruction for every later observation

Set b = min(B₀, U/τ − ε/(2 n(τ))). Take the opposite starts with centres z*∓D and the two constant backgrounds −f ± b. Let y be the half difference of target heights. Use y(0) = h−D, y′(0) = −U and

    y″ = b−A   until τ−ℓ,       y″ = b+A   from τ−ℓ to τ.

At τ this gives

    y′ = −U + bτ + A(2ℓ−τ) = −ε ℓ/√(1+ℓ²),
    y−ℓ y′ = h−D−U(τ−ℓ)−A Q−bτ(ℓ−τ/2) = ε√(1+ℓ²).

Thus the half distance of the full states is ε. Since the midpoint schedule always works strictly before its own deadline, τ > 0.00757, so b ≤ U/0.00757 < 0.001525. The continuation in [section 4 of the theorem](theorem.md) works with c = 5ℓ in the cubic. The opposite disturbances then cancel ±b and bring the targets together. Its proof only needs 0 ≤ c < 1. This excludes every later time, regardless of measurement direction or decision rule. At B₀ = 0 the two background equations are **identical and known**.

### A plateau in the value of calibration

Take d = k = 0.25. The following are numerical roots for the constant family.

| Bound on the unknown constant offset B₀ | Deadline | Velocity multiplier ℓ at contact |
|---:|---:|---:|
| 0 | 0.00911849 | 0.00780652 |
| 0.00025 | 0.00859162 | 0.00684554 |
| 0.00050 | 0.00821064 | 0.00601937 |
| 0.00100 | 0.00777681 | 0.00461012 |
| 0.00125 | 0.00770563 | 0.00397203 |
| 0.00130 | 0.00770363 | 0.00385181 |
| 0.4 | 0.00770363 | 0.00385181 |

At the unknown-constant deadline the critical bound B₀ is about 0.001298. For every larger bound, the optimum there is ℓ = τ/2. The nuisance coefficient then vanishes exactly. A calibration that leaves the uncertainty above this value gives no extra worst-case time in this family. This statement concerns a constant offset. A force change during the observation interval has a different effect.

## 2. One independent reading of the centre

A direct observation of C with error at most 0.05 h reduces the worst-case radius from 0.25 h to 0.05 h. Use the reported centre for the threshold, or intersect the prior and observed intervals and use their midpoint. The worst case remains possible when the reading is z*. For this reported value the extreme centres z* ± 0.05 h agree with all centre information in both experiments. The bounds in the main theorem apply with the reduced radius. The tube bound still uses the original prior.

| Information before the early reading | What can be guaranteed about the deadline |
|---|---|
| Neither calibration | 0.00757067206 approximately, exact rate equation |
| Entire background known, original centre uncertainty | No later than 0.00911850 in the worst case |
| Centre error reduced to 0.05 h, either law class | Between 0.00951939 and 0.00952106 |
| Exact centre, either law class | Between 0.00995647 and 0.00995828 |

The second row is an upper bound from the one known constant law. It is not asserted to be the exact worst case among all disclosed laws. The third row gives over 25.7% more guaranteed time than no calibration.

At t = 0.0094, the largest centre uncertainty still allowing a guarantee lies between **0.06332 h and 0.06351 h**. For the safe side substitute the time into both sufficient inequalities and solve for D. For the impossible side solve the position-law obstruction for D. The [interval checks](bounds.py) verify the inequalities. This is a way to specify a calibration instrument before gathering target data.

The actual target reading is still needed. The earlier construction with d = 0 and B₀ = 0 produces identical final states under the same centre and background. Merely observing the centre, even exactly, cannot settle that decision. At 0.0094, if measurement opportunities are restricted to separate centre and target readings, with only one earlier target time available, both types are necessary for the guaranteed protocol just described. This does not rule out a joint sensor or an earlier opportunity to observe the target.

## 3. A schedule with allowances

With the centre calibrated to 0.05 h and k = 0.25, take t = 0.0094. Measure

    m = (z − 0.0047 v)/√(1 + 0.0047²).

Subtract the reported centre divided by the same normalisation. A positive difference indicates an initial height above the true centre. At the worst of the two lower bounds the margin after measurement and centre errors is greater than 1.63 × 10⁻⁹. A clock error of ±10⁻⁸ costs less than 2.83 × 10⁻¹⁰ because |v| ≤ U + M(t+10⁻⁸) and the weight and threshold are held fixed. Both the centre and the target precision are required in the same physical model units. These are design specifications for a simulation.
