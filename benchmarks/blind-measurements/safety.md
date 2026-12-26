# How much freedom can the learner have?

[Study](README.md) · [Original 29-specimen proof](../joint-measurements/sampling.md) · [Integer checks](lean/Risk.lean) · [Python](guarantee.py)

## The guarantee

Use 100 links and inspect 51 on each fresh independent specimen. The total number M of reversals has mean one. Its parity is fixed across the population. Nothing is given about individual reversal probabilities, which can differ and can be zero. There is no independence assumption between links. Choose the entire panel before reading the specimen.

On **nine predetermined occasions** the observer may name any two distinct links using the full past history. Fill the other 49 slots uniformly without replacement from the remaining 98. On the other twenty occasions choose 51 uniformly from 100. Use fresh randomness. Our trials use rounds 2 through 10 for the nine choices.

* A multiple hit proves even parity. Stop and answer even.
* If even with all remaining specimens reporting one hit the tally cannot reach nine, stop and answer even. A later multiple hit would also give even.
* Otherwise after 29 specimens answer odd if and only if there have been at least nine single hits and no multiple hits.

The maximum odd error is at most **0.993%**. The even error is at most **0.936%**. These are rounded-up bounds. They hold even for a poorly trained or deliberately unhelpful selector. The test never reads the true rates. The [earlier lower bound](../joint-measurements/sampling.md) for 28 specimens uses populations included here, so the worst-case budget of 29 remains optimal.

## Odd populations and the tenth choice

An odd nonnegative count averaging one must always be one. On a uniform panel the probability of seeing it is 51/100. If we fix a pair of total probability p and sample half the remaining links, the chance is (1 + p)/2, at least one half. This inequality holds conditional on every history.

Compare each outcome to an independent uniform random number. A Bernoulli event with conditional probability at least one half contains the event that the number is below one half. Equivalently one can induct over the remaining rounds. Thus the error is at most the probability of fewer than nine successes in the sum of independent binomials with parameters (20, 51/100) and (9, 1/2). This is **0.992469%** to six decimal places.

For ten choices, consider an odd population with two links of probability 1/100000 each and the remaining mass equally shared among the other 98. Select those two links every time selection is permitted. Now the binomial parameters are (19, 51/100) and (10, 50001/100000). The exact error is above 1%, approximately **1.00218%**. This is a counterexample to granting a tenth unrestricted choice under the same nine-hit rule. Different thresholds, restricted policies or other ways of completing a panel are separate questions.

## Even populations with adaptive choices

For a fresh specimen with m reversals suppose a links are fixed in advance, of which b reverse. Put D = 100 − a and K = 51 − a. The probability of j observed reversals is

    choose(m − b, j − b) choose(D − m + b, K − j + b) / choose(D, K).

A binomial coefficient is zero when the selection is impossible. We need upper bounds for j = 0 and 1. Let Bₘ and Sₘ denote those probabilities with b = 0, taking both as zero if m > D. They bound the actual blank and single probabilities separately for a = 0 and a = 2, whenever m is positive and even.

To see why, a fixed reversal rules out a blank. Two rule out a single. For b = 1 and a = 2 the single numerator is choose(D − m + 1, K). For b = 0 it is m choose(D − m, K − 1). The ratio where defined is (D − m + 1)/(mK), at most one since D = 98, K = 49 and m ≥ 2. When m = 100 the entire panel reverses. [Every case](data/projection.csv) is checked with integers.

### A common bound independent of the past

Write wₘ = m Pr(M = m) for positive even m. The weights sum to one. Since a specimen is fresh, these weights do not depend on what the observer chose earlier. The empty-specimen mass is included by mixing the following pairs of bounds with weights wₘ.

    xₘ = Sₘ / m                   for a single
    zₘ = (m − 1 + Bₘ) / m         for a blank

For each of the two panel types let X and Z be the values at m = 2 and let W = 99/100, the blank probability at m = 100.

| Fixed slots | X | Z |
|---|---:|---:|
| 0 | 833/3300 | 2042/3300 |
| 2 | 49/194 | 121/194 |

For all 50 positive even values m, [exact arithmetic](lean/Risk.lean) verifies

    xₘ ≤ X,             zₘ ≤ W − (W − Z)xₘ/X.

Consequently we can bound the single and blank probabilities at **every history** by a mixture of the two columns (X,Z) and (0,W), using mixture weight sum of wₘ xₘ/X on the first one. This weight is fixed for each panel type. The data-dependent choice of the two positions cannot change the bound.

The early stops can be extended with arbitrary unused panels because they cannot change the verdict. For any specified sequence of blanks and singles, its probability is bounded by the product of the matching conditional bounds. This is true even after conditioning on each prefix of blank/single outcomes alone, by averaging over the full histories giving that prefix. Sum these bounds over sequences with at least nine singles. We have now replaced the adaptive process by independent mixtures for the purpose of bounding this event.

### All mixture weights at once

Expand the product of mixtures. Suppose i of the twenty ordinary panels take their first column and j of the nine targeted panels take theirs. The upper bound on the probability of an incorrect odd decision for that term is the sum of coefficients of degree at least nine in

    (Z₀ + X₀ t)^i (Z₂ + X₂ t)^j W^(29 − i − j).

The complete bound is a convex combination of these 21 × 10 numbers. The largest coefficient sum occurs at i = 18 and j = 9. It is **0.9350104%** rounded upward. This upper bound need not be attainable by an actual population. [All 210 numerators and denominators](data/bounds.csv) · [Separate recurrence](verify.py) · [Lean arithmetic](lean/Risk.lean)

## What happens without the aggregate assumption?

Take a uniform random binary word of length 100 conditional on even parity. In the other population condition on odd parity. Each pattern on any proper subset has equally many completions of each parity. Flip one unobserved bit to pair them. Thus any policy that sees fewer than 100 links per independent specimen gets identical transcript distributions, by induction over its choices. Even infinitely many such observations cannot distinguish the two populations.

Both populations have mean 50 reversals. Hence a guarantee covering completely unrestricted rates is impossible. This example does not imply that an exact mean of one is the only useful assumption. In the [complementary-panel task](selection.md) a persistent group can be covered without knowing its firing probability or its size.
