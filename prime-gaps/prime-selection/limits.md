# What can the missing positions tell us?

[Study 241](README.md) · Mathematical note · 30 December 2026

**A learner can locate the region where the selection rule acts and still be unable to say which prime pairs were consecutive.** The two questions have different evidence requirements.

## Some positions can never testify

Consider prime endpoints p and p + d in a range where every probed number exceeds 31. Each binary reading Xⱼ says whether p + j avoids divisibility by every prime through 31. A zero rules out a prime in these ranges. A one leaves both possibilities open.

When d is nonzero modulo 3, p must equal d modulo 3. Consequently every position j congruent to −d modulo 3 has a forced zero. The other endpoint has a forced one. A constant reading carries no information about selection at this separation.

For d = 4, the only even step inside is 2 and its reading is forced zero. Every such pair of primes is consecutive. Even perfect knowledge of which pairs were selected cannot distinguish keeping every pair from requiring consecutive endpoints at this separation. A nonconstant position at another separation can inform a shared predictor. A weight inferred at a constant position is extrapolation.

For d = 6, consider just the **two interior readings**.

| Prime pair | At +2 | At +4 | Readings | Consecutive? |
|---|---|---|---|---|
| 101 to 107 | 103, prime | 105 = 3 × 35 | 1, 0 | No |
| 1,367 to 1,373 | 1,369 = 37² | 1,371 = 3 × 457 | 1, 0 | Yes |

This example concerns the two interior readings alone. Other positions in a wider observation can distinguish these examples.

## What a quadratic fit estimates

Fix d. Take averages over all eligible pairs at that separation. Write μ for the mean vector of X, C for its covariance matrix and Δ for the mean among selected pairs minus μ. Assume a nonempty selection. Let r(X) be the probability of selection given X divided by the overall probability of selection. In a finite census, these probabilities are proportions.

For any vector w, expanding a square gives

    E[(r(X) − 1 − wᵀ(X − μ))²] / 2
        = constant + wᵀ C w / 2 − wᵀ Δ.

Indeed E[r(X)] = 1 and E[r(X) X] is the selected mean. Thus a quadratic objective has an exact interpretation as approximating relative enrichment by a linear score. A shared neural function of d and j restricts the possible w vectors. Ridge regularisation adds a preference for smaller weights.

The scalar score can be well determined while individual coefficients remain ambiguous. If C v = 0 then vᵀ(X − μ) has variance zero and equals zero throughout the reference data. Replacing w by w + v gives exactly the same score. Even weak variation can make a coefficient unstable. Compare performance on held-out pairs as well as the locations of large coefficients.

Exponentiating a score to obtain weights involves a separate assumption. Under the approximation that every surviving interior position independently contains a prime with probability u, the chance of retaining the pair is (1 − u) raised to the number of surviving interior positions. The **log** enrichment then has coefficient log(1 − u) at each such position up to an additive constant. That is an arithmetic benchmark under the assumption. The quadratic fit need not return those exact coefficients.

## Two mechanisms with identical evidence

Group the reference pairs by separation and **the entire observed mask**. Within each group let n pairs be available and let k satisfy the true adjacency rule. A second curator chooses exactly k of the n pairs uniformly without checking adjacency, given that count. This preserves the selected counts, every selected mask and every statistic of those masks. It also preserves the reference covariances. No rule given only those summaries can distinguish the two curators. The argument works within any additional strata included in the summaries.

A difference in actual membership is possible wherever 0 < k < n. An independent check of a randomly chosen selected record in such a group has probability (n − k)/n of revealing an intervening prime under the second curator. Under strict adjacency the probability is zero. If q distinct selected records are checked in that group, with 1 ≤ q ≤ k, the chance of missing the difference under the second curator is

    (k / n) × ((k − 1) / (n − 1)) × … × ((k − q + 1) / (n − q + 1)).

This follows by sampling without replacement. One observed intervening prime falsifies strict adjacency under reliable verification. A clean sample alone leaves the alternative open. If every group has k = 0 or k = n, the two catalogues agree exactly on those data.

This counterexample requires the rival curator to know the group counts. It establishes a limit of the information supplied, independent of training quality. Successful transfer to new ranges can support a predictive account of selection. A claim that the physical or arithmetic mechanism is uniquely identified needs more evidence.
