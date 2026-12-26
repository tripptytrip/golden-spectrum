# What can be recovered from a table of answers?

[Experiment](README.md) · [Previous decomposition by frequency](../three-body-directions/mathematics.md) · [Tests on finite grids](controls.py)

These are finite statements about observations. None requires a gravitational equation. The orbit counts in the [study](README.md) are numerical.

Use N = 2m equally weighted states. A question is a sign vector on those states. Reversing every sign of a question gives the same partition. A **bank** is a set of such questions. The reader receives no ordering of the states. We use an order in the proofs to describe what it recovers.

## 1. Why the local operation is forced

A two-input unit on signs a,b has just four possible input pairs. Its real response has a unique expansion

    f(a,b) = c₀ + c₁ a + c₂ b + c₃ ab.

The training design includes the constant and both inputs among its least-squares predictors. For every choice of input columns, projecting away the old predictors leaves c₃ times the residual of ab. Thus the training signal measures just one interaction. The revised loss rewards a large residual relative to the mean square of the response. Sampling fluctuations can affect its real-valued optimum. Success after thresholding is a measured result.

There is a stronger statement at deployment. Suppose the first bank has balanced distinct questions up to sign. For a pair a,b let r count the ++ states. The four joint counts are r, m−r, m−r, r, with 0 < r < m. A binary response balanced and orthogonal to both a and b must have equal positive and negative counts in each row and each column of this two-by-two table. This forces r = m/2 and opposite signs in neighbouring cells. The only possibilities are **ab and −ab**, the same/different test.

So the supplied criterion leaves only this rule and its complement. An affine threshold cannot separate the two diagonals of a square because their midpoints coincide. Direct enumeration checks all 16 Boolean tables, including all 14 affine thresholds. Writing down the product by hand yields the same partitions as any successful network.

## 2. Why the layers halve and stop

Suppose the first bank comprises the m distinct cuts into consecutive halves in some cyclic order. Write S(p,j) for the sign positive on the p/2 consecutive indices beginning at j modulo p and negative elsewhere, repeated across all N states. Take p even dividing N and 0 ≤ j < p/2. The first bank has p = N.

In each round propose products of available pairs. Keep **all** distinct balanced products orthogonal to every earlier question, adding them together at the end of the round. The supplied rule makes no test against other products from the same round.

**Claim.** If N = 2ᵃu with u odd, the successive banks have periods N, N/2, …, 2u. The output contains N−u questions. On 512 states the counts are 256, 128, 64, 32, 16, 8, 4, 2 and 1.

* The p/2 shifts span exactly the functions of period p that change sign under translation by p/2. Subtracting adjacent shifts gives twice the difference of the two opposite coordinate vectors on a period. Include the endpoint S(p,p/2) = −S(p,0) to obtain every such difference.
* Within this bank, two shifts at distance d in the given range disagree on 2d sites per period. Their product is balanced precisely when d = p/4. If 4 divides p, multiplying these quarter-period pairs yields, up to sign, every shift of S(p/2,j). If p/2 is odd there is no such pair.
* A later bank repeats over the half-period of every earlier one. A product of a question from an earlier bank with one from a later bank therefore changes sign over the earlier half-period. It belongs to the earlier span and has nonzero norm, so it cannot be orthogonal to that span.
* Each same-bank product at the new period is orthogonal to all previous banks by the same half-period cancellation. Earlier products already admitted cannot qualify again because they would have to be orthogonal to themselves.

These four observations prove the claim by induction. Summing the sizes gives N−u. The different banks have mutually orthogonal spans. Questions **within** a bank need not be orthogonal. For u = 1 the whole collection spans the centred responses. The [earlier inversion](../three-body-directions/mathematics.md) needs the signed contrasts for those questions to reconstruct a numerical response.

A single missing initial question on a power-of-two grid removes one descendant at each level. Each surviving product needs its unique quarter-period pair. The earlier span now lacks one direction, so cross-level rejection needs a separate argument. If a is an available earlier sign, b a later sign and a′ another available earlier sign, the test against a′ compares b to aa′. Taking a′ to be either adjacent shift of a makes aa′ constant except at two opposite sites. The later sign b has zero mean and agrees at the two sites, so this inner product is nonzero. At least one adjacent shift remains whenever the earlier bank originally had at least three questions. A depleted bank of original size two cannot generate a later question. This completes the single-deletion argument. On 512 states it leaves 502 answers.

## 3. How a wrong order can look perfect

**Minimum number of balanced line cuts.** Consider 2m distinct points in the plane with no three collinear. Take every straight line that splits them into equal groups, counting complementary sides once. There are at least m distinct cuts. If there are exactly m, their binary table is the complete consecutive-half bank for some cycle on the points.

To prove it, rotate a projection direction through a half-turn from a generic starting angle. The top m points change only at a crossing of the middle two ranks. One point enters as another leaves. Equal projections elsewhere do not change the split. Simultaneous exchanges at the median would require a tie of more than two points there. At the end every point has switched sides an odd number of times, so there were at least m exchanges.

A fixed oriented split can occur only on one interval of directions, because it requires all pairwise projected differences across the split to be positive. This is an intersection of open half-planes through the origin in the space of directions, restricted to the unit circle. Opposite directions exchange the two groups. Identifying opposite directions makes each unoriented split one connected interval on the projective circle. Hence the number of exchanges equals the number of distinct splits over a full traversal of that circle.

If equality holds, each point switches exactly once. Write a₁,…,aₘ for the original upper group in order of departure and b₁,…,bₘ for the lower group in order of arrival. After i exchanges the top group is

    aᵢ₊₁,…,aₘ, b₁,…,bᵢ.

These are consecutive halves of the cyclic list a₁,…,aₘ,b₁,…,bₘ. This proves the claim. It is the **first** count m that matters here. A total of N−1 by itself is not a general certificate.

**Convex position suffices.** For the vertices of a strictly convex polygon, a line cuts off a contiguous block in boundary order. Conversely a chord joining interior points of the two edges at a block's ends gives a separating line. Every balanced cut is therefore a consecutive half, and every consecutive half occurs. In particular 512 points (t,t²) at distinct increasing t have exactly the same binary structure as a regular 512-gon. Each point is exposed by its tangent and the increasing order closes along the chord between the endpoints. The observations cannot distinguish these shapes.

**The cycle is recoverable.** In the complete first bank each edge of the cycle is a boundary of exactly one partition. Along a shortest arc no boundary of the same partition is crossed twice. Thus the number of first answers on which two states differ equals their shorter distance in edges. Distance one recovers the neighbours. Choosing a starting point and either neighbour fixes the order, up to a shift and reversal. The evaluator uses this order to check every single partition on every level.

This establishes which order the **observed** answers describe. Matching it to the physical order of the **starting** states needs further information. The same table can be paired with different initial labels. Permuting state names everywhere leaves all internal relationships unchanged. Even a perfect match to the abstract hierarchy cannot settle that correspondence from those relationships alone.

**One known pair.** If two trials truly started opposite one another, every first question must separate them in a correct reconstruction. Knowing only their two identities lets us reject a proposed cycle if even one first question puts them together. The test is necessary. For a counterexample to sufficiency, start with a 512-gon, hold states 0 and 256 fixed and exchange names 1 and 2 throughout its table. The pair still passes, yet the physical neighbours of 0 are wrong. This is an ambiguity of the observation model, without a claim that this particular permutation occurs in the dynamics.

## 4. An exact limit on single-error repair

Assume a complete consecutive-half bank on N divisible by four, N ≥ 8, with one flipped binary cell. State and question names are arbitrary and every question may be complemented. The following decoder uses these stronger assumptions explicitly. It is separate from training.

1. Only the damaged question is unbalanced. Remove it. Hamming distance on the undamaged bank identifies exactly two pairs of identical state records. They straddle the two lost boundaries. Every other record is a singleton with a unique complementary singleton. This follows from the distance formula above. Removing a single coordinate can merge only neighbours. The two merged pairs are complementary to each other.
2. If two complete damaged records are identical, the flip occurred at one of that pair's two endpoints. Either repair works because the two original states differ only in that question. The two repairs exchange their names. No other repair can separate the duplicate.
3. Otherwise one pair of complementary singleton records now has equal answers on the damaged question. Both possible repairs must come from this pair. To choose, match the intact questions by zero inner product. Before the error each had one quarter-period partner. Exactly one intact question is now unmatched. The restored question must have zero inner product with it.
4. The two candidates have the same damaged sign and **opposite** signs on that unmatched partner. Flipping one or the other changes the inner product by opposite nonzero amounts. The actual repair gives zero, so the other cannot.

There are exactly four ambiguous endpoints per question. Of N²/2 possible single flips, 2N have exactly two repairs and the remaining fraction **1 − 4/N** have a unique repair. For N = 512 these are 1,024 ambiguous and 130,048 unique. The [decoder](repair.py) checks every cell on each tested admissible size up to 512. At N = 8 a second check compares every possible repair with every cyclic order.

An uncorrected flip is consequential. A balanced proposal has even weight, the damaged question has odd weight, and their Hamming distance is odd. It cannot equal N/2, which is even. Thus the exact novelty test halts before creating the second bank. Multiple corruptions and missing states require different arguments.
