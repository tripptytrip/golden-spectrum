# Why moving the panel saves specimens

[Study](README.md) · [Exact observations](proof.md) · [Sample thresholds](data/sampling.csv) · [Changing panels](data/rotation.json) · [Separate errors](data/both.json)

A hundred links each reverse 1% of the time. The endpoints always agree or always disagree. On each fresh specimen choose the links to read **before** seeing any of its results. We can observe which of the selected links reverse. Readings are exact and specimens are independent draws from the same population. The reversal probabilities are known, with no estimation cost included.

The sample budget is fixed in advance. An early decision can save specimens in practice. Our lower bounds concern the maximum available budget. The competing policies may randomise, use all link identities and adapt the choice of each new panel to previous results. A fixed panel means the same specified subset every time, known when choosing the worst population.

There are two error rates. An odd population always has one reversal and opposite endpoints. Its error is incorrectly declaring even. An even population has agreeing endpoints. Its error is incorrectly declaring odd. We consider the worst **average** of the two rates with equal weights, then require **each** to be at most 1%.

## Sample counts

| Links read per specimen | Fixed, average | Changing, average | Fixed, each | Changing, each |
|---:|---:|---:|---:|---:|
| 50 | Impossible | 29 | Impossible | 30 |
| 51 | 6,878 | 28 | 6,977 | 29 |
| 60 | 126 | 18 | 126 | 19 |

These are minimum budgets in the stated model. The changing-panel upper bounds use independent uniform choices on every specimen. The lower bounds allow the full adaptive class. With access to both endpoints one direct comparison settles the question.

### A deterministic decision after 29 random panels

Read 51 distinct links chosen uniformly on each specimen. If any specimen contains at least two observed reversals, declare even. Otherwise count how many specimens showed one reversal. **Nine or more means odd. Eight or fewer means even.**

The odd error is 0.908% rounded. The even error is at most 0.893%. With 28 specimens, some population forces at least one error rate above 1%. If only the equal-weight average matters, 28 suffice with a threshold of eight, and 27 cannot suffice.

## Fixed panels

Write d for the even length and k for the width. For one specimen let J count selected reversals, set a = k/d and b = 1 − a. In the odd population the probabilities of one and zero hits are a and b. A double hit or higher identifies an even population immediately.

In the [original two examples](../compose-measurements/noise.md), the even alternative reverses all links with probability 1/d and otherwise reverses none. For k ≥ 2 the only shared outcome is an empty panel. After n trials the best equal-weight error is bⁿ/2. With d = 100 and k = 2 this first reaches 1% at n = 194.

Now allow **all** even populations with those marginals. For a fixed panel of at most half the links the [hidden population](proof.md) reproduces the full odd distribution. The error cannot fall below one half on average.

For a larger fixed panel, let L be the largest even integer at most k. Let x be the probability of a single hit and y the probability of a multiple hit in an even population. Write T for the number of reversals outside the panel. Then

    x ≤ b                 and                 y ≥ (a − b)/L.

A single hit requires at least one outside reversal. Also J − T has mean a − b. It is nonpositive when J ≤ 1 and is an even number at most L otherwise.

Both bounds are attained together. With probability b choose one uniform inside and one uniform outside link. With probability (a − b)/L choose L distinct uniform inside links. Otherwise choose none. The expected counts are a inside and b outside, with the required per-link marginals. When k = d the first option has probability zero.

### Why the bound is sharp for any number of specimens

Suppose an even alternative has probabilities x for a single and z for a blank. Both populations distribute a singleton uniformly over the chosen links in the construction above. The hypotheses therefore give identical conditional identities. The optimal equal-weight error on n trials for this pair is

    1/2 × sum over j = 0,…,n of
          choose(n,j) × min( aʲ bⁿ⁻ʲ , xʲ zⁿ⁻ʲ ).

On a transcript with no multiple hits, choose the more likely population. Each possible transcript contributes at least its smaller probability to the sum of the two errors. The likelihood ratio increases with j because a ≥ x and z ≥ b. Thus an optimal decision for odd requires no multiple hits and at least a threshold number of singles.

For this rule the worst even population has the **most singles and fewest multiple hits**. Indeed order the single-specimen outcomes from least to most favourable to an odd decision as multiple, blank, single. The two bounds above say that the constructed population dominates every other one in this order. Coupling each draw by the same uniform quantile proves the result for n draws. This proves both the lower and upper bounds without assuming independence between links.

For separate error caps, spend the allowed odd error on the smallest j values first, randomising at the boundary. To see optimality, let f and g be the odd and even probabilities of the boundary count. On each compatible transcript the threshold minimises g times the odd error plus f times the even error. At the boundary either answer has equal weighted cost. If the odd error is exactly 1% and the even error remains above 1%, no rule can meet both caps. [Exact computation](both.py) uses this argument on the last failing budget and the first passing one.

## Choosing fresh panels

Choose k distinct links uniformly, independently on each specimen. Their hidden reversal locations can be arbitrarily dependent. Conditional on m total reversals, the observed count J has probability

    Pr(J = j | m) = choose(m,j) choose(d − m,k − j) / choose(d,k).

This follows by counting panels. The calculation is unchanged by any permutation of the reversal locations.

For each positive even m let Eₘ reverse m uniform links with probability 1/m and none otherwise. Its expected reversal count is one. Every admissible even population induces the same **count distribution** as a mixture of these mechanisms. Put weight m Pr(|F| = m) on Eₘ. The weights sum to one, and the probability of every nonzero total count is preserved. This statement concerns counts under uniform panel selection. A fixed uneven population need not have uniform reversal locations.

### Only two extreme mechanisms are needed for the upper bound

For 2 ≤ k < d let X and Z be the probabilities of a single and a blank under E₂. Let W be the blank probability under E_d. Then

    X = k(d − k)/(d(d − 1))
    Z = 1 − X − k(k − 1)/(2d(d − 1))
    W = 1 − 1/d.

For any admissible even population, its single and blank probabilities x and z under random panels satisfy

    0 ≤ x ≤ X,             z ≤ W − (W − Z)x/X.

Here is a proof for all even d. Within Eₘ, divide the probability of seeing exactly one of m marked links by m. The result is the probability that one specified marked link is inspected and all other marked links are missed. This decreases with m, giving the first bound.

For the second, put pⱼ = Pr(J = j). Since the expected J is k/d,

    W − z = sum over j ≥ 1 of (1 − j/k) pⱼ.

Whenever p₁ is positive, counting panels in Eₘ gives

    p₂ / p₁ = (m − 1)(k − 1) / (2(d − k − m + 2)).

This ratio is smallest at m = 2. If p₁ = 0 the desired inequality is immediate. All terms with j ≥ 3 are nonnegative. Retaining just j = 1, 2 and using the smallest ratio proves that W − z is at least the value for E₂ multiplied by x/X. The inequality is linear and therefore survives mixing.

Consequently a mixture of E₂ and E_d can keep x unchanged while increasing blanks at the expense of multiple hits. This can only increase the probability of an incorrect odd decision for the threshold rules. It is enough to bound all mixtures on this one segment.

### Certifying the whole segment

Suppose the threshold for odd is t. Conditional on exactly r of the n mechanisms being E₂, every other specimen must be blank to avoid a multiple hit. The even error is

    Wⁿ⁻ʳ × sum over j = t,…,r of choose(r,j) Xʲ Zʳ⁻ʲ.

Taking the largest of these n + 1 coefficients bounds every possible mixture. The odd error is the binomial probability of fewer than t single hits with success probability a. For a randomised choice of even with probability g when j = t, add g times the boundary term to the odd error and keep only 1 − g of that term in the even error.

| Goal | k | n | t | g | Certified upper bound on target error | Lower bound at n − 1 |
|---|---:|---:|---:|---:|---:|---:|
| Average | 50 | 29 | 8 | 0 | 0.974% | 1.076% |
| Average | 51 | 28 | 8 | 0 | 0.920% | 1.042% |
| Average | 60 | 18 | 6 | 0 | 0.968% | 1.193% |
| Each | 50 | 30 | 9 | 1/8 | 0.973% | 1.079% |
| Each | 51 | 29 | 9 | 0 | 0.908% | 1.026% |
| Each | 60 | 19 | 6 | 3/4 | 0.944% | 1.074% |

Upper bounds are rounded up and lower bounds down. The maximum coefficient over r can overstate the largest error of an actual mixture. The inequalities still certify the sample budgets exactly.

### Why even adaptive selection cannot use fewer specimens

Use an adversary that chooses the odd uniform population or a specific exchangeable even population. Each new specimen is independent. Conditional on any past history, any choice of k links has the very same count law, with no additional information in the identities given the count. A smaller panel can be simulated by ignoring positions in a full one. Consequently an adaptive algorithm gets no advantage on this particular pair. The earlier overlap lower bound applies even to algorithms that use the full observations.

For the average-error lower bounds take the even mixture with weights 9/10 on E₂ and 1/10 on E_d. For the separate caps take 19/20 and 1/20. In that case weight the two errors by 1/3 for odd and 2/3 for even in the overlap calculation. If this weighted error exceeds 1%, both errors cannot be at most 1%. These witnesses suffice at n − 1 in every row. Fewer samples cannot do better, since extra observations can always be discarded.

At width two, the multiple-hit probability for uniform random pairs is at least 1/(d(d − 1)). Indeed the number of reversed pairs in an even specimen is at least half its number of reversals. E₂ attains this bound and maximises singles simultaneously. The same monotone test and overlap calculation give **38,728 specimens** for 1% average error on 100 links. The old 194 figure depended on the two specific populations.

[Rotation.lean](lean/Rotation.lean) checks the three widths against every even component for d = 100 and checks all six numerical upper and lower certificates. The probability reductions above and the large fixed-panel calculations remain outside Lean. [Python checks](rotate.py) cover all 4,900 combinations of width 2 through 99 and positive even count for the 100-link inequalities. [Coefficient numerators](data/mixtures.csv) give the average-error certificates.
