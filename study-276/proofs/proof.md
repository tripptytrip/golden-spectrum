# When do the observations settle a decision?

**Study 276 · AI-assisted working argument for review · 31 December 2026**

[Study overview](../README.md) · [Equal prices](equal.md) · [Unequal prices](weighted.md) · [Run the checks](#finite-checks)

Suppose there are exactly two routes. They tie in every observation so far and only one row remains hidden. At least one route must still win on the complete table. Can we name it? Either route could be the sole winner of that final row. This example separates two kinds of guarantee.

## What the evidence guarantees

There are at least two actions. Each row gives a score for every action under one possible future. Keep **all** actions tied for the highest score. A universal winner belongs to the winner set of every row. Let S be the intersection of the winner sets seen so far. If nothing has been seen, S contains every action.

Let H be the set of hidden rows and h its size. A test reveals one whole row exactly. We allow every possible combination of nonempty winner sets in H. Assigning score 1 to winners and 0 to the others suffices. This is an assumption about which tables are allowed. We have made no assumption about their probabilities.

| Evidence so far | Does a universal winner exist? | Can we name one? |
|---|---|---|
| S is empty | No | No |
| S is nonempty and h = 0 | Yes | Any member of S |
| S contains every action and h = 1 | Yes | No |
| All remaining cases | Undetermined | No |

**Proof.** Further rows can only shrink the intersection. If S is nonempty, a continuation consisting entirely of ties preserves it. Yet with even one row hidden, any proposed winner could lose on that row to some other action.

To eliminate every member of S with one row, make an action outside S the unique winner. If S contains every action, there is no such outsider. Two rows can then require distinct unique winners. One row cannot, since a finite row always has a winner. These possibilities exhaust the cases.

In Study 276 the investigator must either exhibit a conflict or name a universal winner with certainty. It can stop at the first empty intersection. On a table with a universal winner it has to inspect every hidden row. This remains true if it chooses the order at random. Extra constraints on which rows can occur might allow earlier certification.

## A limit on prediction

For an undetermined history, take one completion preserving S and one eliminating it. Give them equal probability. An investigator seeing only that history must give the same distribution of predictions in both cases. If it predicts a conflict with probability p, the probability of a correct binary prediction is (p + 1 − p)/2 = 1/2. If it reports p as its probability estimate, its mean squared error on the pair is

    [p² + (1 − p)²] / 2 = 1/4 + (p − 1/2)².

This bound applies to the equally weighted pair. Frequencies in a game population can favour one answer. The [matched examples](../README.md) show that identical starting evidence can occur even under the game's constraints.

## The cheapest proof in hindsight

Suppose S is nonempty and no action survives the complete table. Each hidden row excludes some subset of S. An additional proof of conflict is a collection of rows whose exclusions cover S.

Select one excluding row for each action. This takes at most one row per member of S. Moreover, in **any** proof from which no row can be removed, each row must be the sole exclusion of some action. These actions are distinct, so every such proof has the same size bound. In particular, a lowest-price proof satisfies the bound when all prices are positive.

Keep the cheaper row whenever two have identical exclusions on S. Try every remaining subset up to the size bound and minimise row count and total price separately. A single expensive row can cost more than two cheap rows. These minima describe a searcher who already knows where to look.

## One decisive row

Suppose S is nonempty and leaves out at least one action. Consider only conflicting tables where a single additional row can eliminate S. We still require actual observations proving conflict. The search can stop on a different proof if it finds one first.

Hidden row i costs a fixed positive amount cᵢ. Let C be the total of all hidden prices. First fix the table, then let the investigator draw random choices. Among all strategies, the smallest possible **worst expected charge** for finding proof on this class is

    M = (C² + Σᵢ cᵢ²) / (2C).

**Lower bound.** Put the only decisive row at i with a sole winner outside S. Every other hidden row ties all actions. Until it reaches i, the investigator receives identical replies. With any fixed random seed, its first visits along this all-ties history define an order. Repeats cannot reduce the charge. Let Tᵢ denote the cumulative cost through i in this order. Then

    Σᵢ cᵢ Tᵢ = Σᵢ cᵢ² + Σ over unordered pairs {i,j} of cᵢ cⱼ = C M.

Each pair contributes once, whichever row comes first. Averaging over random seeds preserves the identity. At least one fixed target has expected cost at least M, the average weighted by cᵢ/C.

**Matching strategy.** Arrange the rows in any circle. Start at i with probability cᵢ/C. Follow the circle, stopping on a proof. In the planned full sweep, consider consecutive rows j then i. The difference Tᵢ − Tⱼ is cᵢ unless the sweep starts at i, when it is cᵢ − C. Its expectation is zero. Thus every target has the same expected charge, which must be M by the preceding identity. With only one row, the same result follows by paying its price. If several proofs exist, stopping at the first completed one can only reduce the charge.

For prices 2, 3 and 4, this strategy starts at the three rows with probabilities 2/9, 3/9 and 4/9. Every target costs 55/9 units in expectation. A uniform shuffle gives a worst expected charge of 6.5. This simple circle construction attains the one-target case of the [general search bound](weighted.md#relation-to-search-games).

## What a uniform shuffle costs

In the games a test costs four minus the number of leading boards it shares with its closest **initially** observed order. Distinct permutations of four boards can share at most two leading boards, so the possible prices are 2, 3 and 4. Later observations leave the prices fixed.

For a particular completed table, shuffle H uniformly and stop on an empty intersection or exhaustion. A row i is reached if at least one member of S survives all earlier rows. For each nonempty subset J of S, let E(J) be the set of hidden rows excluding at least one member of J.

To have every action in J still alive just before i, row i must precede all rows of E(J) other than itself. In a uniform shuffle each of those rows and i is equally likely to be first among them. Inclusion–exclusion over the actions gives

    P(reaching i) = Σ over nonempty J ⊆ S of
                      (−1)^(size(J) + 1) / [1 + size(E(J) excluding i)].

Multiply each reach probability by its row price and sum. Equivalently, for each J with q rows in E(J), add the signed contribution

    (−1)^(size(J) + 1) × [sum of prices in E(J) / q
                         + sum of prices outside E(J) / (q + 1)].

Take the first quotient as zero when q = 0. This is the expected price for a uniform order on the given table. The worst expected charge in the preceding section optimises the search over a whole class of possible tables.

## Finite checks

From this folder run the following with Python 3.10 or later. All checks use the standard library and exact arithmetic.

~~~sh
python3 -I -B verify.py
~~~

- [Stopping and uniform shuffles](selfcheck.py) checks 6,753 completions across 63 partial states, plus 37 boundary cases. It compares both proof minima and the uniform price with direct enumeration of all search orders.
- [Circle search](mixed.py) checks 83 price profiles, 23,115 orders and 3,983 circles.
- [Equal prices](equal.py) checks 13,453 labelled placements and the eighteen-row example.
- [Unequal prices](weighted.py) checks 386,030 schedule and target pairs and 434 adaptive subproblems.

These finite tests check examples of the arguments. The proofs supply the general statements. No model or game data are needed.
