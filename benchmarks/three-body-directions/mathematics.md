# What one bit can reveal about the future

[Experiment](README.md) · [Finite calculations](geometry.py) · [Independent checks](crosscheck.py)

Let U = (cos θ, sin θ) be uniform on a circle, or on N evenly spaced headings. Let Y be a vector to forecast from U, with finite second moment and positive total variance D = E‖Y − E Y‖². We use Euclidean squared error in specified coordinates. Centre Y by subtracting its mean in the calculations below.

For a question with yes set A, mass p strictly between zero and one, write b = E[Y 1_A]. The two optimal predictions of the centred response are b/p and −b/(1−p). Squaring and averaging gives the **fraction of error removed**

    V(A) = ‖b‖² / [p(1−p) D].

This follows by expanding the squared error within each group around its conditional mean. When the two groups have equal mass, code the answer S as +1 or −1. Then V = ‖E[SY]‖² / D. An uninformative or constant answer has value zero.

## 1. Linear forecasts on a continuous ring

**Claim.** If Y = J U for a fixed nonzero matrix with two columns, the best single bit among all measurable yes sets is the sign of the projection onto a leading right singular vector of J. With singular values σ₁ ≥ σ₂ ≥ 0, it removes the fraction

    V* = (8 / π²) σ₁² / (σ₁² + σ₂²).

**Proof.** Write u = E[U 1_A]. If u is nonzero, project U onto u/‖u‖. Among all sets of probability p, taking the arc with the largest projections maximises their integral. In coordinates centred on that direction the arc runs from −πp to πp. Its integral of cos θ divided by 2π is sin(πp)/π. Hence ‖u‖ ≤ sin(πp)/π. The same bound holds for u = 0. The response integral has length at most σ₁‖u‖, and D = (σ₁² + σ₂²)/2 by rotational symmetry.

Finally sin²(πp) ≤ 4p(1−p). Indeed, with x = |1−2p| in [0,1], concavity gives sin(πx/2) ≥ x. Substitution proves the upper bound. A semicircle centred on the leading singular direction has p = 1/2 and attains every inequality. This proves the claim. Randomisation cannot improve it since a random seed observed by the forecaster could only help, and each fixed seed obeys the same bound.

For a smooth flow F at x, take the offset rU. Dividing the centred forecast by r leaves V unchanged and gives JU plus a uniformly vanishing remainder, with J = DF(x). The bound applies in the small-radius limit. For example the norm of the extra centred group contrast divided by √[p(1−p)] is at most the root mean square of the remainder by Cauchy–Schwarz. This is uniform even for rare questions.

The Sitnikov state map has determinant one. Its differential equation has zero divergence in (z,v), so the variational determinant has zero time derivative and starts at one. Write σ = σ₁. Then σ₂ = 1/σ and the fraction is (8/π²) σ⁴/(1+σ⁴). It increases from 4/π² at σ = 1 towards 8/π², about 81.06%. Any scale multiplying J cancels. These numbers depend on the uniform circular input and squared-error objective. They impose no universal limit on nonlinear forecasts or other priors.

**Finite check.** For even N ≥ 4, choose a block of N/2 consecutive headings. The geometric series for these unit vectors has magnitude 1/sin(π/N). The signed mean vector therefore has length 2/[N sin(π/N)] along the arc midpoint. The best such cut has midpoint closest to a leading input direction. If the angular discrepancy is δ, its value is

    8 (σ₁² cos² δ + σ₂² sin² δ) / [(N sin(π/N))² (σ₁² + σ₂²)].

The finite claim here optimises centred cuts. The all-bits claim above is for the continuous linear problem.

## 2. What a centred sign loses under nonlinear evolution

Write Y as a sum of two orthogonal functions using opposite headings.

    O(θ) = [Y(θ) − Y(θ+π)] / 2
    P(θ) = [Y(θ) + Y(θ+π)] / 2

The inner product averages to zero because the first term changes sign under a half-turn and the second stays fixed. Every centred sign S changes sign under this rotation, up to null boundaries or a consistent split of antipodal ties. Consequently E[SY] = E[SO]. Cauchy–Schwarz gives

    V(S) ≤ E‖O‖² / D.

The ceiling holds for **any** binary partition that assigns opposite labels to each opposite pair. It can be loose because a single straight cut has to use a contiguous half-ring. Moving the line off centre changes the class of questions. The cancellation under a half-turn is related to the [kernel of the hemispherical transform, Rubin, p. 766](https://www.math.bas.bg/~fcaa/volume17/fcaa173/Abstracts-FCAA-17-3-2014.pdf#page=22).

A magnitude question on unit directions asks whether |a · U| > 1/√2 for some unit vector a. It assigns equal labels to opposite headings and opposite labels at a quarter turn. If the axis has angle α the test is equivalent to cos(2(θ−α)) > 0. It isolates a different part of the forecast. A measured value above the odd ceiling certifies a win over all centred signs for that distribution.

## 3. Successive folds of a finite ring

Take N a power of two. Each stage begins with a response list Y of even length 2m, initially the centred forecast. Replace opposite pairs by their average to make a shorter list A. Retain their half-differences B.

    Aⱼ = (Yⱼ + Yⱼ₊ₘ)/2
    Bⱼ = (Yⱼ − Yⱼ₊ₘ)/2      for 0 ≤ j < m.

The mean squared norm of the old list is the sum of the mean squared norms of A and B. Repeating on A separates the variance into log₂ N disjoint parts. At stage k, beginning with k = 0, B contains the original Fourier indices divisible by 2ᵏ but not by 2ᵏ⁺¹. To see this, a half-turn multiplies frequency ℓ by (−1) to the power ℓ. Averaging keeps even ℓ and halves their frequency index on the shorter list. Differencing keeps odd ℓ. This also proves orthogonality without an assumption about the dynamics.

The questions at stage k put +1 on m consecutive entries of the current list and −1 on the rest, repeating the labels over all original headings. As seen on the initial circle, these are rotating square waves with 2ᵏ positive sectors. The first two stages are sign and magnitude. Cauchy–Schwarz bounds each value by the stage's energy divided by the **original** D.

**Inversion from contrasts.** Let Cⱼ be the signed average response for the cut whose positive block starts at j. Moving the block one step removes Yⱼ and adds Yⱼ₊ₘ to the positive side. Hence

    Cⱼ − Cⱼ₊₁ = 2 Bⱼ / m       and       Cₘ = −C₀.

The m contrasts recover every Bⱼ. Starting with the final average (zero after centring), the two halves are A+B and A−B, which reconstructs the list recursively. Altogether the number of vector contrasts is N/2 + N/4 + … + 1 = N−1. This is minimal among linear scalar contrasts per output coordinate for arbitrary centred lists, by dimension. Neither the values V alone nor the replies to one question on one live case provide these contrasts. They require conditional means from an ensemble. The inversion can amplify measurement error because each difference is multiplied by m/2.

In the 512-heading experiment the nine levels reconstruct the centred future vectors in exact arithmetic. [The replay](study.py) measures rounding loss and [the cross-check](crosscheck.py) compares the levels with an independent discrete Fourier calculation. This is an elementary decomposition of the observation rule. It implies no arithmetic law for gravitational motion.
