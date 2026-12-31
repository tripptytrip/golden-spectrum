# How Study 276 was evaluated

[Study](README.md) · [Public data](evidence/README.md) · [Example checker](check.py)

## What counts as a decision?

The four later boards have 24 orders. Fix an opening action, the feedback it produces and the continuation policy. The score in each order is the total number of levels cleared, from zero to five. The task is to decide whether some opening maximises this score for every order. Keep all ties.

The first board has two to four eligible routes drawn from an equal-cost group. We analyse starts where **all** these submissions fail. Feedback from a rejection can still affect later play. In one condition only the attempted route is removed. In the other the whole eligible group is removed. These are paired observations on the same game. A route number denotes an option in that game's menu. The investigator sees scores and order labels, without the board geometry or game identity.

Each observation obtains the scores for all openings under one chosen order. The price is four minus the longest prefix it shares with any initially visible order. Two different permutations can agree on at most the first two boards. Prices are therefore two, three or four units. The initial cache remains fixed even after additional observations. These prices represent assumed replay effort, independent of time or money.

## Samples and comparisons

A separate local generator produced 40 games for each of 30 rules. Printed boards excluded earlier exact matches up to rotation, reflection and endpoint reversal. Of 6,000 numbered boards, 5,463 reused an earlier layout if the printed numbers were removed. This tests new instances of familiar rules. In the original environment a second local implementation replayed the 157,152 scores on the retained games.

The earlier training and development games were separate. The evaluation procedure and fitted models were fixed before opening the fresh panel. Each retained game contributes eight four-row views per condition, drawn without replacement within a view. The same masks apply to both conditions. An additional comparison uses all six orders sharing the first board, once for each possible first board. Views with no shared winner at the start are removed before scoring. There were 1,043 games with eligible four-row views and 1,044 with eligible six-row views.

The risk network estimates the chance of hidden conflict from visible scores, ties, frequencies of wins and relationships among orders. A second network ranks unobserved orders by expected loss of currently surviving options and the chance of immediate resolution. The search recomputes its preferences after each answer. The importance of a location can be learned because future orders with a common prefix or similar arrangement often produce related scores. The networks were supplied a representation of those relationships. They never see hidden scores before a paid test.

The frequency controls use smoothed historical counts of agreement patterns for risk, and of option elimination by prefix similarity for test choice. The diverse rule favours orders with little prefix overlap and then large minimum inversion distance. The undivided control still sees price as a feature. It omits only the final division by price. The upper limit on search performance uses advance knowledge of the actual hidden table to find the cheapest proof. Each recorded policy stops only on an empty intersection or complete enumeration.

The two matched pairs were chosen **after** the main experiment. We looked for pairs under the same rule, condition and action count that agreed on many complete rows but had opposite conclusions. The ten-row example requires a single shared best opening. The sixteen-row pair begins with three tied choices. A separate four-row example was selected during development. These examples illustrate a logical distinction and cannot establish its prevalence.

## Risk, cost and uncertainty

For the top tenth, take the integer part of one tenth of eligible views. Split the remaining share evenly across equal scores at the cutoff. Capture is the fraction of all hidden conflicts in that group. Brier score is the mean squared error against the binary conflict label. In the main comparison the capture difference was +9.4 percentage points, with a descriptive interval of +2.7 to +15.4. The Brier difference of +0.00043 had an interval of −0.00106 to +0.00183.

For a limited audit, treat each condition and draw as a separate batch. Rank eligible views by risk with ties broken by a fixed case hash. Each batch has an integer budget equal to the floor of 0.4 times its eligible count. Buy at most one test per selected view. Stop before the next unaffordable choice. The total cap is 6,565 units in the main comparison and 3,322 units for the six-row design. No observations are carried between batches.

For uncertainty, resample entire rules with replacement within the original four strata of 8, 8, 8 and 6. Keep all games, modes and views for a sampled rule together. The [interval script](intervals.py) uses 10,000 paired draws, seed 276, and reports the 2.5th and 97.5th percentiles, omitting draws with a zero denominator. Ranking cutoffs and fractional tie weights are fixed at their observed values. These intervals describe variation across the sampled rules at one fit. They do not capture new training runs or new domains.

| Initial information | Rules | Eligible views | Conflicts | Games with conflicts | Learned mean cost | Frequency mean cost |
|---|---:|---:|---:|---:|---:|---:|
| Four random orders | Main 24 | 13,172 | 524 | 72 | 12.81 | 16.61 |
| Four random orders | Additional 6 | 3,261 | 53 | 6 | 7.51 | 14.38 |
| Six orders sharing the first board | Main 24 | 6,676 | 352 | 73 | 15.28 | 16.80 |
| Six orders sharing the first board | Additional 6 | 1,639 | 35 | 6 | 11.77 | 14.97 |

Costs here are conditional on a hidden conflict. In the additional stratum just six games account for all conflict views. Treat comparisons there as exploratory.

## When location carries no information

Fix the multiset of unobserved replies and uniformly permute it across the unobserved orders. At any stage, conditional on past replies, the next unseen reply has the same distribution at every remaining position. We can therefore give every policy the same shuffled sequence of replies, whatever positions it chooses. If all stop on the first conflict or exhaustion, each stops after the same number of draws in this comparison. For any such number of draws, taking the cheapest remaining position at each step minimises the total bill.

The reported shuffle assigns the hidden scores once per conflicting view. The exact uniform-order control instead averages over all test orders on each realised table. The [blind search theorem](proofs/weighted.md) considers yet another question, where a fixed adversarial placement is chosen before the investigator draws its random choices. The three comparisons have different assumptions.
