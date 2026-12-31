# How many observations can a short proof take to find?

**Study 276 · AI-assisted working argument for review · 31 December 2026**

[Decision and stopping rule](proof.md) · [General price formula](weighted.md) · [Relation to search games](weighted.md#relation-to-search-games) · [Exact checks](equal.py)

If a single decisive observation is hidden among eighteen equally priced possibilities, a uniform shuffle needs 9½ observations on average to find that particular one. What if the shortest proof requires two observations? In the hardest case the average rises to 12⅔. The second figure counts from the start of the search.

## The guarantee

Let S be the nonempty set of actions that are best on every visible row, including ties. Each of h hidden rows costs c > 0 to inspect. A **proof** is a set of inspected rows whose winners, intersected with S, leave no action. The hidden table is fixed before play. The investigator can randomise and can choose each row using all replies so far.

Consider conflicting tables whose smallest additional proof contains t rows. Each hidden row can have any nonempty winner set. We need 1 ≤ t ≤ min(h, size(S)). If S contains every action, t must be at least 2 because every row has a winner.

For any such t the minimum over investigators of the largest expected price is

    c · t(h + 1) / (t + 1).

The expectation is over the investigator's own random choices. It must actually observe the proof. The same uniform shuffle attains the guarantee for every feasible t, so the investigator need not know t in advance.

## Why a uniform shuffle suffices

Fix one particular proof of t rows in the completed table. Shuffle all h hidden rows uniformly and stop at the first empty intersection. The investigator must finish by the time it sees the last member of this proof. Another proof might appear sooner.

The positions of the t proof rows form a uniformly chosen t-element subset of the h positions. The other h − t rows fall into t + 1 gaps before, between and after those positions. Every ordered list of nonnegative gap lengths summing to h − t corresponds to exactly one such subset. All gaps therefore have the same mean length, (h − t)/(t + 1). Subtract the mean length of the final gap from h to get t(h + 1)/(t + 1) observations.

## Why an adaptive search cannot improve the guarantee

Partition S into t nonempty groups. For each group make one necessary row. Every member of the group scores 0, and all actions outside it score 1. Give every action score 1 on the other rows. The feasibility conditions ensure that each row has a winner, including when t = 1. Until all t necessary rows appear, at least one whole group survives.

Place the t labelled rows uniformly at distinct hidden locations. After any history, the remaining locations are still exchangeable, even if the investigator uses the identities of the groups eliminated so far. With r necessary rows among m unobserved locations, every new choice has probability r/m of finding one. Repeating an inspection cannot help. Thus the discovery positions have the same distribution as the marked positions in a uniform shuffle.

Averaged over these placements, every investigator pays at least the stated price. At least one fixed placement must cost that much in expectation over the investigator's random choices. This matches the upper bound.

## Six visible orders beginning with the same board

The study's second starting condition reveals all six orders beginning with one board. Every other order begins differently, leaving h = 18 and c = 4. Inspecting everything would cost 72 units.

| Smallest additional proof t | Price if its location is known | Optimal worst expected inspections | Optimal worst expected price |
|---:|---:|---:|---:|
| 1 | 4 | 9½ | 38 |
| 2 | 8 | 12⅔ | 50⅔ |
| 3 | 12 | 14¼ | 57 |
| 4 | 16 | 15⅕ | 60⅘ |

Only rows compatible with S apply. For example, among four actions, a four-row proof requires all four to survive initially.

The worst-case construction allows unrestricted hidden scores. Games can have several short proofs, correlated scores and recognisable patterns. On a table with a universal winner, naming one with certainty still requires inspecting all hidden rows under the unrestricted model.

[The exact check](equal.py) enumerates 13,453 labelled placements over 34 profiles through h = 10 and t ≤ 4, replaying winner intersections. For h = 18 it checks the last-discovery distribution and a recursion conditioning on each hit or miss. [Run all checks](proof.md#finite-checks).
