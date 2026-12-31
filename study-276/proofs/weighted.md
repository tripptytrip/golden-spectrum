# What if some observations cost more?

**Study 276 · AI-assisted working argument for review · 31 December 2026**

[Decision and stopping rule](proof.md) · [Equal prices](equal.md) · [Exact checks](weighted.py)

## Relation to search games

Thomas Lidbetter gives the product-weighted strategy for finding k hidden objects in n boxes in [Search Games with Multiple Hidden Objects](https://epubs.siam.org/doi/10.1137/120893938), *SIAM Journal on Control and Optimization* **51**(4), 3056–3074 (2013).

Here a proof can consist of several observations that jointly rule out every action. There may be many different proofs in the same table. To apply the search game, **fix one proof** for the upper bound. Finding it always suffices. For the lower bound, construct a table with **one indispensable row per group of actions**. Finding all those rows is necessary. These two steps transfer the search value to the decision problem. The following argument spells out that application, with no claim of priority for the search formula or strategy.

## The decision problem

Let S be the nonempty set of actions attaining the highest score in every observed row, including all ties. There are h unseen rows in H. Revealing row i costs a fixed positive amount cᵢ. All combinations of nonempty winner sets in H are allowed.

A proof of conflict is a subset of H whose winners, intersected with S, leave no action. Fix a feasible minimum size t of such a proof. This requires 1 ≤ t ≤ min(h, size(S)), with t ≥ 2 when S contains every action. An investigator may use t to choose an inspection order. It must **actually reveal evidence of conflict** before declaring one.

For each strategy take the largest expected cost over fixed conflicting tables with this minimum proof size. The table is chosen before the investigator's random draw. We minimise that worst expected cost over all strategies, including those that adapt to previous replies.

## Formula and strategy

Let C be the sum of the prices in H. Write eᵣ(H) for the sum of products of prices over all r-element subsets of H. These are the elementary symmetric sums. Set e₀ = 1 and take eᵣ = 0 for r > h. The optimal worst expected cost is

    C − e_{t+1}(H) / e_t(H).

An attaining strategy is as follows.

1. Choose a tentative set of t rows, each such set having probability equal to the product of its prices divided by e_t(H). Inspect the selected rows first in any order.
2. Continue with a uniform shuffle of all remaining rows. Stop at the first observed conflict, including if it occurs during the first step.

For prices 2, 3 and 4 and t = 2, the pairs receive weights 6, 8 and 12. The value is 9 − 24/26 = 105/13. An individual run can still cost 9. Giving expensive rows more chance to appear early protects against an adversary hiding essential evidence there.

## Upper bound from a fixed proof

Fix a particular proof T of size t. Imagine continuing until every member of T has been inspected. The real search stops no later than that. We show by induction on h that the expected **unpaid** price after the last member of T in the imagined search is e_{t+1}(H)/e_t(H).

If h = t nothing remains unpaid. For h > t consider any row i and let R be H with i removed. Row i is last in the planned full schedule if it avoids the initial set and is placed last in the uniform shuffle. Its probability of being last is

    e_t(R) / [(h − t) e_t(H)].

Given that i is last, the preceding schedule has the same construction on R. Each tentative set avoiding i retains its relative weight, and the remaining shuffle before i stays uniform.

If i belongs to T, the unpaid price is zero. Otherwise, conditioning on i being last, the expected unpaid price by induction is

    cᵢ + e_{t+1}(R) / e_t(R) = e_{t+1}(H) / e_t(R).

The identity splits the (t + 1)-subsets according to whether they contain i. Multiplying by the probability of i being last cancels e_t(R). There are h − t choices of i outside T. Summing gives e_{t+1}(H)/e_t(H), independent of the chosen proof. Subtract this from C to obtain the upper bound.

## Lower bound from indispensable observations

Partition S into t nonempty groups. For each group create one marked row scoring its members 0 and every other action 1. On all other rows give every action 1. The feasibility conditions ensure that each marked row has a winner outside its group. Every marked row is necessary and together they suffice.

Draw the marked locations using the same product weights as in step 1. Assign the t groups to those locations uniformly at random. This is a distribution over fixed tables. After inspecting i, the remaining marks still have product weights on R, with t − 1 marks after a hit and t after a miss. In the first case every relevant product shares the factor cᵢ, which cancels on conditioning. The identity of the eliminated group gives no further information about the other locations.

Any valid search must reveal all marks. Repeating queries or continuing after the final mark cannot save money. Consider any strategy inspecting fresh rows until it finds all marks. Induct on h to calculate the expected unpaid price under the above distribution.

With t = 0 all C remains unpaid, agreeing with e₁/e₀. With t = h nothing remains unpaid. In all other cases the hit and miss probabilities for **any** next row i are, respectively,

    cᵢ e_{t−1}(R) / e_t(H)     and     e_t(R) / e_t(H).

Multiply by the conditional expected unpaid prices from the smaller problems and add. This gives

    [cᵢ e_{t−1}(R) · e_t(R)/e_{t−1}(R)
         + e_t(R) · e_{t+1}(R)/e_t(R)] / e_t(H)
    = e_{t+1}(H) / e_t(H).

The result is independent of i, so it holds even when that choice is random or depends on prior observations. Every investigator therefore pays at least the stated price on average over these placements. Some fixed table must cost at least this much in expectation over the investigator's randomness. This matches the upper bound.

## When the size is unknown

If d is a feasible upper bound on proof size, use d in the strategy. For the upper bound, enlarge any smaller proof to d rows. For the lower bound, the construction with d necessary rows remains in the class. Thus the formula with d gives the optimum over that larger class. It need not give the optimum for each size separately.

Absent other information, take d = min(h, size(S)) whenever a conflict is possible. One excluding row per surviving action suffices. The [stopping rule](proof.md#what-the-evidence-guarantees) identifies cases where a conflict is already proved or impossible.

For equal prices c the ratio e_{t+1}/e_t is c(h − t)/(t + 1), giving [c · t(h + 1)/(t + 1)](equal.md). For t = 1, the value agrees with the [circle search](proof.md#one-decisive-row). On tables with a universal winner, certifying a named action costs C. Including such tables in the worst case for the full decision problem therefore gives C.

The guarantee assumes unrestricted completions, exact replies and fixed positive prices. Game-specific constraints, observation errors or discounts after later inspections can change the problem. The value is a worst expectation over the stated class. It does not predict a trained investigator's average on structured games.

[The finite check](weighted.py) tests 378 price and proof-size profiles with up to six rows priced at 2, 3 or 4. It enumerates 386,030 schedule and target pairs and computes both extremes of the expected cost over adaptive choices under the lower-bound distribution. All comparisons use exact arithmetic. [Run all checks](proof.md#finite-checks).
