# The smallest exact joint observations

[Study](README.md) · [Sampling individual specimens](sampling.md) · [Fitted weights](data/model.json) · [Checks in Lean](lean/checks.txt)

## What the observer can ask

A specimen has d links. Link i either preserves or reverses a sign. Let F be the set of reversals and let pᵢ be the known probability that i belongs to F. We assume

* each pᵢ is positive, the probabilities sum to one and none exceeds one half,
* the parity of the number of reversals is fixed across specimens,
* a panel reports the **exact joint distribution** of reversal indicators on its chosen links. Distinct panels have no shared specimen identifiers.

Even means the endpoints always agree. Odd means they always disagree. The readings themselves, including an endpoint comparison, are unavailable. A reference sign may be taken fair and independent. This gives the earlier example with identical distributions for each neighbouring pair of signs. The panel model exposes only the indicators.

We count a panel once regardless of how hard it is to obtain those probabilities. [Individual specimens](sampling.md) have a different cost.

**The odd population is unique.** The expected number of reversals is one. In an odd population there is always at least one, so there is exactly one, with location distributed as p.

An even population gives precisely the odd answer on a panel if and only if two reversals never occur together there. Indeed, once double hits are excluded the singleton probabilities are the known pᵢ and the remaining mass is on the empty pattern. Thus the only new information needed per panel for exact identification is one bit, whether any double hit has positive probability.

## How a population can stay hidden

Make a graph H on the links. Two distinct links are adjacent in H when no panel has examined them together. A hidden even population exists exactly when there is a nonnegative table M supported on the directed edges of H with both row and column sums equal to p.

To get the table, partition the reversals of each even specimen into disjoint pairs. Put half the probability of the specimen on each orientation of each pair. Each marginal then contributes pᵢ/2 to the row and the column. Double the table. Conversely, sample an ordered pair from M with probability one half and reverse both links. Otherwise reverse none. Endpoint parity is even, the marginals are p and every queried panel has the odd distribution.

Here is a self-contained feasibility criterion. Write p(A) for the total weight of a set and N(A) for its neighbours in H. A feasible table exists if and only if

    p(A) ≤ p(N(A))   for every A.

Necessity follows by adding the rows. For sufficiency, maximise the total table mass subject to the row and column upper bounds p. A maximum exists by compactness. If a row is underfilled, start there. Travel from reached rows to all allowed columns, and from reached columns back to rows sending positive mass to them. An underfilled reached column would permit a small increase along an alternating path. Increase forward entries and decrease backwards entries, choosing an amount no larger than the two deficits or any decreased entry. This contradicts maximality.

So every reached column is full. The reached rows A supply all their mass and one such row is underfilled. Those columns are exactly N(A). Hence p(N(A)) < p(A). This proves the criterion. When the counts are integers the same path updates can be made in whole units from zero, justifying the token-matching training labels.

We can take a violating set to be independent in H. From A remove A ∩ N(A). The remaining set S has no neighbour in A because H is undirected. Its neighbours lie in N(A) outside A. The same weight was removed on both sides, or more on the neighbour side, so the strict inequality survives.

In the absence of panels the graph is complete. The only nonempty independent sets are singletons, and our assumption pᵢ ≤ 1/2 makes a hidden even population possible.

**Adaptive lower bounds follow the odd transcript.** Every strategy that always settles parity must exclude all even populations on that transcript. If an even population fits every panel so far, it gives exactly the same history, including the numerical probabilities. A fixed family that excludes all such populations works on every input. Adaptation can stop early on an observed double hit.

## One panel

A panel S works precisely when p(S) > 1/2. In the graph of unexamined pairs its vertices are independent. Every nontrivial independent set is contained in S and has neighbour set the complement of S. Singletons outside S cannot violate the criterion. Equality at one half permits a hidden population.

So sort the probabilities in descending order and take the shortest prefix with mass **strictly above half**. For 100 links of equal weight, 51 suffice and 50 can fail. For 50, pair each inspected link with a different uninspected one. Choose a uniform pair on half the specimens and reverse neither on the rest. Inside the panel this looks exactly like one uniformly located reversal among 100.

## The least number of two-link requests for arbitrary probabilities

For any successful design take an independent witness S as above. Call its neighbours O and the remaining vertices P. Write s, t and u for the sizes of S, O and P. Every pair inside S and every pair from S to P must have been examined. That costs at least

    s(s − 1)/2 + su.

Conversely these pairs alone work whenever p(S) > p(O). For given sizes the easiest way to force this inequality puts the s largest weights in S and the t smallest in O. With H(j) the sum of the j largest probabilities, the exact optimum is therefore

    minimum of s(s − 1)/2 + su
    over 1 ≤ s ≤ d, 0 ≤ u ≤ d − s, with H(s) + H(s + u) > 1.

The proof starts from an unrestricted strategy. Thus restricting the search to these designs loses nothing. A direct search takes at most a quadratic number of size choices after sorting. Since H is increasing, the least u for a fixed s can also be found by binary search.

### Why the fitted network recovers this result

For a particular design let C be the total count in S, B the count of one partner in P, R the total of the other partners and O the omitted count. The [learned units](data/model.json) accept if either

    C > O                or                C + B > R + O.

The second test is repeated across partners, using B = R = 0 for an empty P. The strongest choice of B is the largest partner. These are exactly the two ways the design can win.

* The vertices in S have precisely the omitted vertices as neighbours. Any nonempty subset of S can be enlarged to S without changing its neighbour set.
* A partner can join S in an independent set. Two partners cannot, since their pair is unexamined. The neighbours of S plus one partner are all remaining vertices. This gives the second test. An omitted vertex can only appear alone, and cannot win alone.

The second unit is essential for recognising every successful *proposal* in the fitted class. It can be dropped for finding an optimal *schedule*. When it fires, testing the complete group consisting of S and that partner also works, at a cost of s(s − 1)/2 + s. This is no greater than the original cost. The first unit finds such complete groups during search. This explains why the best single unit for classification and the best unit to keep for planning differ.

The learned order places the largest weights in S, the next in P and the rest outside. It maximises both tests at fixed sizes. The network was given the candidate shapes and trained with the yes/no labels. The proof establishes the reduction from arbitrary designs.

### A deliberately uneven example

Use two counts of 2,200, twenty counts of 70 and a thousand counts of 4. The total is 9,800. Choose the two large links as S and fifteen of the medium links as P. There are **31 pairs**. The core has 4,400 counts and the omitted set has 4,350. With fourteen partners the omitted count is 4,420 and the inequality fails.

The best complete group has ten links and costs 45 pairs. The best single anchor needs 472 partners. [Selector.lean](lean/Selector.lean) checks all three minima after the prefix reduction, including all choices of core size for the 31-pair bound. [Results](data/evaluation.json)

## Uniform weights and a width limit

Let d be even and at least two. Each panel may read at most k links, with 2 ≤ k ≤ d. Then the minimum worst-case number of exact panels is

| Allowed width | Minimum |
|---|---:|
| k > d/2 | 1 |
| 2 ≤ k ≤ d/2 | ceiling of (d − 1)/(k − 1) |

The single-panel result gives the first row. For the second, always include the same anchor and cover the other d − 1 links in batches of k − 1. With no double hit, the anchor could never reverse in an even population. Its positive marginal rules this out.

To prove optimality, take a witness S with s > t. In the uniform case this is exactly the weight inequality. Since s + t + u = d, we have t ≤ d/2 − 1. For k = 2, the pair cost above is at least d − 1. Indeed for s ≥ 4 we have s(s − 1)/2 ≥ 2s − 2 and d ≤ 2s − 1 + u. For s = 1 the claim is immediate. For s = 2 or 3 the same bound can miss by one only when t = s − 1 and u = 0, which makes d odd.

Suppose now k ≥ 3 and k ≤ d/2. One panel is impossible. Assume q ≥ 2 panels succeed with q(k − 1) ≤ d − 2. Each vertex of S must be seen together with at least d − 1 − t other vertices.

**If s ≤ k**, even q − 1 appearances cover at most d − k − 1 partners. The requirement is at least d − s, so every panel contains all s vertices. That leaves room for at most

    q(k − s) = q(k − 1) − q(s − 1) ≤ d − 2s

additional vertices. But u ≥ d − 2s + 1 must appear. This is impossible.

**If s > k**, every core vertex and every partner needs at least two appearances to meet the core. The total number of slots is therefore at least 2(d − t) ≥ d + 2. Since qk ≤ d − 2 + q, we have q ≥ 4. It follows that d ≥ 4(k − 1) + 2. Now every core vertex needs at least d/2 distinct neighbours in the panels, more than two appearances can cover. Hence

    qk ≥ 3s + 2u = 2d + s − 2t > 3d/2.

But k ≥ 3 gives qk ≤ 3q(k − 1)/2 ≤ 3(d − 2)/2. This is again impossible.

In particular the optimum jumps directly from three panels to one between widths 50 and 51 on 100 links. Two is never optimal for an even uniform chain.

[Width.lean](lean/Width.lean) checks the arithmetic implications of the stated incidence bounds. [Exhaustive search](evaluate.py) checks 2,143,502 panel families through eight links. It treats all panels as full width because adding observations cannot hurt. With equal weights the token table can be a permutation without fixed points. The search checks whether any such permutation avoids every tested pair. The reduction to a table, the witness argument and the incidence bounds are proved in prose above.
