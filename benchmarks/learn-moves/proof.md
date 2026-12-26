# What sole hits reveal

[Study](README.md) · [Experimental record](methods.md) · [Finite checks](exact.py) · [Lean](lean/)

## Setup and scope

There are n links and two specimens A and B. Each of the 2n buttons corresponds to one specimen and one link. Their order is hidden and fixed. A fresh episode chooses an unordered pair of distinct links uniformly. With probability p the two links reverse together or stay quiet, with equal probability on each specimen. With probability 1 − p, just one of the two reverses on each specimen, uniformly. The two coins are independent given the mechanism and the link pair.

We plan both masks without seeing either outcome. The objective is the probability of at least one visible reversal minus the number of presses divided by 3n. The [earlier optimum calculation](../learn-panels/proof.md#why-the-total-number-of-readings-is-n) shows that for p in {1/4, 1/2, 3/4} and n ≥ 3 every optimum reads exactly one button of each link. Of these masks, concentration wins at 1/4, all tie at 1/2 and near equality wins at 3/4.

Below we derive the relationships from the data available to the fit. Identifiability concerns the population law. The stopping result applies to a fitted model once the stated conditions hold. We use exact arithmetic in the arguments.

## How a sole hit estimates an interaction

During training the press indicators Xᵢ are independent fair bits. Write xᵢ = 2Xᵢ − 1. Let G be the indicator of any visible reversal. Let Yᵢ be the indicator that button i supplies the only visible reversal. The learner can compute every Yᵢ given the sole-hit identity or an empty response.

Hold the underlying specimen outcomes and the other presses fixed. Pressing i can change G only if i would fire and all other pressed buttons are clear. In that case both Gxᵢ and Yᵢ have conditional mean 1/2. In every other case they both have conditional mean zero. Multiplying by any function of the other presses preserves the equality of means. In particular, for i ≠ j,

```text
E[G xᵢ]    = E[Yᵢ]
E[G xᵢ xⱼ] = E[Yᵢ xⱼ] = E[Yⱼ xᵢ].
```

Products of distinct fair signs are orthogonal under uniform masks. Hence these moments are exactly the first and second order coefficients of the least-squares projection of G. The price is linear and subtracts 1/(6n) per sign. Drop the constant term and write the predictor as

```text
Q(x) = Σᵢ μᵢ xᵢ − Σᵢ<ⱼ Hᵢⱼ xᵢ xⱼ
μᵢ = E[Yᵢ] − 1/(6n)
Hᵢⱼ = −E[Yᵢ xⱼ].
```

The two empirical estimates of each interaction are averaged. The predictor lacks the higher-order terms of the full score. It will nevertheless give the **exact differences on complementary masks** in the population limit.

## Three kinds of relationship

Let D = n(n − 1). Fix the first button i and condition on its link being among the two true links. Call the other link j. Order the four potential readings as iA, jA, iB, jB with iA the fixed button. For each mechanism there are four equiprobable signal masks and sixteen equally likely press masks restricted to these four positions.

| Conditional totals out of 64 | Sole iA | Suppression of jA | Suppression of iB | Suppression of jB |
|---|---:|---:|---:|---:|
| Together | 5 | 5 | 1 | 1 |
| One at a time | 8 | 0 | 4 | 4 |

Suppression is the sum of Yᵢ(1 − 2Xⱼ) over the 64 cases. When a second button would fire in the underlying specimen, its press must be off for i to be the only hit. When it would stay clear, its two possible press states cancel. [Lean verifies the table](lean/Signal.lean).

The fixed link is in the pair with probability 2/n. Its other button is always present in this four-position description. Each specific other link is its partner with probability 1/(n − 1) given inclusion. It follows that the population coefficients are

| Quantity | Exact value |
|---|---|
| Common linear coefficient μ | (8 − 3p)/(32n) − 1/(6n) |
| τ, same link on different specimens | (4 − 3p)/(32n) |
| s, different links on the same specimen | 5p/(32D) |
| c, different links on different specimens | (4 − 3p)/(32D) |

Thus τ = (n − 1)c. For n ≥ 6 and 0 < p < 1, τ strictly exceeds both s and c. Every row has one strongest neighbour. The remaining population contrast is

```text
C = s − c = (2p − 1)/(8D).
```

At n = 100 and p = 3/4 the same-link coefficient is about 0.000547. The difference between the two other coefficients is about 0.00000631. This scale separation helps explain why the pairing becomes visible earlier. The table itself gives no finite-sample success probability.

## Why the latent division is recoverable

Assign a hidden sign σᵢ = +1 for specimen A and −1 for B. Write T for the permutation matrix exchanging the two buttons on every link. Each row has n − 1 ordinary entries of each kind. Remove the exceptional edges, subtract the ordinary mean (s + c)/2 on the remaining off-diagonal entries and set the diagonal to zero. The residual matrix is exactly

```text
R = (C/2) (σσᵀ − I + T).
```

Indeed, the two buttons of one link have opposite signs, so the T term cancels their entry. On σ, the eigenvalue is (n − 1)C. On vectors constant within each link it is zero. On vectors opposite within each link and perpendicular to σ it is −C. These spaces exhaust all 2n dimensions. For n > 2 and C ≠ 0 the eigenvalue with largest absolute value therefore determines σ up to overall sign.

This explains the supplied model form. The fitting code never supplies σ, T or their relationship. It takes mutually strongest empirical neighbours, centres the other interactions, fits one signed factor and pools by the signs it found. If the true contrast is negative, the leading eigenvalue is negative too. Choosing by magnitude matters.

## The exact blind point

At p = 1/2, conditional on the two drawn links, the four underlying bits are uniform over the eight patterns having even total parity. The together mechanism gives the empty set, the full set and the two single-specimen pairs. The other mechanism gives the four pairs with one reading on each specimen. Each has probability 1/8.

Exchange the two buttons on **any one link**. If the link is absent, both positions stay clear. If present, this is a permutation of the four bits and preserves the uniform even law. Lean checks the two possible endpoint exchanges on the eight masks. The whole underlying distribution is therefore invariant under independently reversing the orientation of any subset of links.

The law for every masked observation follows by restriction. The invariance also holds for adaptive choices across independent episodes by conditioning on the transcript so far. Even if the pairings are known and all button outcomes are available, no such observations distinguish the 2ⁿ⁻¹ possible specimen divisions up to a common swap. Under a uniform prior on these divisions the probability of guessing the whole division stays 2¹⁻ⁿ.

This statement concerns anonymous buttons in this single population with no external specimen labels, wiring metadata or data from a different mixture on the same layout. The experimental arms never share fitted information. The link pairing remains identifiable from τ.

## The score seen by the learner

For a mask let a and b be its panel sizes. Let r count repeated links and z count omitted ones. Define

```text
m = a + b − n = r − z        excess readings
d = a − b                    difference of panel sizes
l = r + z                    links with zero or two readings.
```

Suppose the pairing and division are correct. For any pooled coefficients μ, τ, s, c, the predictor then depends only on these three numbers. Summing all button signs gives 2m. Summing signs weighted by specimen gives 2d. The sum of sign products across the n matched pairs is 2l − n. Expanding the square of each of the first two sums and removing the diagonal and matched terms gives, up to a constant,

```text
Q = A m − B m² − C d² − E l
A = 2μ,     B = s + c,     C = s − c,     E = 2(τ − c).
```

The simpler model drops the division by pooling all ordinary interactions, so s = c. Its formula holds for the correct pairing alone.

On a complementary mask m = l = 0 and ab = (n² − d²)/4. The true signal probability is

```text
1 − p/2 + (2p − 1)ab/(2D)
  = constant − (2p − 1)d²/(8D).
```

The price is constant on these masks. Thus the population quadratic and the actual net objective agree on **every change within this family**, including the direction of a one-link exchange. The very coefficient that identifies the specimen division controls the value of using it. Both effects vanish at p = 1/2.

## Why local search can finish

**Conditional result.** Suppose the fitted pairing and division agree with the wiring, up to specimen exchange, B ≥ 0 and E > |A| + B + C. Search permits any single or two button flips and stops only if there is no strict improvement in the fitted quadratic. Then every stopping point covers all links exactly once. For C positive it divides them as evenly as possible. For C negative it concentrates them on one specimen. For C zero every complementary mask ties. With the correct sign for the mixture these are global optima of the true objective for the three tested mixtures. The same coverage conclusion for the simpler model needs only the pairing.

**Proof.** Suppose l > 0. If m ≤ 0 there is an omitted link. Add either of its readings. If m > 0 there is a repeated link. Remove either reading. In either case l falls by one. Choose i = +1 on addition or −1 on removal, so mi ≤ 0. The two possible changes take d to d + 1 and d − 1. Their *mean* improvement is

```text
E + Ai − B(2mi + 1) − C  ≥  E − |A| − B − C  > 0.
```

At least one single move improves the predictor. Thus every local maximum must have l = 0. Now flipping both buttons of a link transfers one reading between specimens and changes d by two while preserving m = l = 0. If C > 0 and |d| > 1, transfer a reading from the larger panel to the smaller. If C < 0 and both panels are nonempty, transfer from the smaller to the larger, choosing either direction on a tie. Both operations strictly improve Q. This leaves only the stated optima. The mask set is finite, so a strict ascent cannot cycle.

For p = q/4 with q equal to 1, 2 or 3, multiplying the population coefficients (A,B,C,E) by 192D gives

```text
((32 − 9q)(n − 1), 24 + 3q, 12(q − 2), (48 − 9q)(n − 2)).
```

The inequalities above hold for every n ≥ 6. The learned rule estimates these quantities without using this formula. [Lean](lean/Moves.lean) checks the inequalities, the local comparisons on counts and the matching of the two differences after reduction. The earlier [probability argument](../learn-panels/proof.md) establishes the unrestricted optima. [Direct enumeration](exact.py) independently verifies the local and global optima including n = 4 and 5.

**Finite fits.** The empirical veto uses the slightly stronger bound E > |A| + B + |C|. The [offline checker](gate.py) also compares the inferred partition, pairing and sign with ground truth, using exact rationals for the pooled coefficients. These checks justify a conclusion about exact ascent on each certified quadratic, for every start. The actual program uses floating-point gains and a small tie tolerance. It verifies each reported endpoint by exact evaluation. An internal consistency test alone cannot certify that the inferred layout is right.
