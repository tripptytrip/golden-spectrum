# Reading the Study 276 aggregates

[Study report](../README.md) · [Methods](../method.md) · [Check arithmetic](../check.py) · [Recompute intervals](../intervals.py)

The public results are sums from the recorded evaluation. There are no individual game histories in these files. The two [offline exercises](../index.html) contain their own small score tables.

## One row per rule and sample

[by-rule.csv](by-rule.csv) contains 60 rows. The same 30 rules appear under each initial observation design. `random` starts with four randomly selected orders. `block` starts with six orders sharing the same first board. Rule numbers identify clusters for resampling. The three main strata each contain eight rules. The additional stratum has six.

| Columns | Meaning |
|---|---|
| `retained_games`, `eligible_games` | Games meeting the initial rejection condition, then those with at least one eligible view |
| `eligible`, `conflicts` | Views with a common best route at the start, then those without one after all orders |
| `conflict_games`, `conflict_tables` | Distinct games and game-condition pairs contributing such conflicts |
| `safe_cost` | Full verification cost of all eligible views with a universal route |
| `one_needed`, `minimum` | Conflicts allowing a one-test proof, and sum of minimum proof prices across all conflicts |
| `uniform` | Sum of expected bills under uniformly random order across conflicts |
| `*_alerts`, `*_captured` | Views in the top tenth and conflicts among them, with fractional weights for boundary ties |
| `*_squared_error` | Sum of squared prediction errors across eligible views |
| `*_price`, `*_first`, `*_minimum`, `*_replays` | Bill, first-test proofs, bills matching the minimum and number of tests across conflicts |
| `shuffled_*` | Bill after reassigning hidden scores among missing orders. Blank where this control was omitted |

The prefixes identify the learned investigator (`neural`), frequency tables (`counts`), neural scorer without final price division (`undivided`), preference for unfamiliar orders (`diverse`) and lowest price first (`cheapest`). The shuffled uniform column is an expectation conditional on the shuffled table.

To calculate a mean bill on conflicts, sum the policy price across rules and divide by the total conflicts. For full certification add the safe cost before comparing totals. For example, in the four-row sample the learned and frequency policies spent 7,109 and 9,466 units respectively on conflicts. Both spent 1,004,826 units checking safe views.

## One row per budget and policy

[budgets.csv](budgets.csv) has 96 rows. Each batch combines a sample, exclusion condition and repeat number. Every batch is evaluated under all four combinations of ranking and test choice. `budget` and `spend` are measured in simulated units. `probes` counts selected views. `in_pool` counts selected views containing a conflict somewhere, and `hits` counts those where the one paid test directly proved it.

The checks recalculate the report from the published summaries. The per-rule sums and budget records are experimental inputs to those checks. The checks cannot recover the source observations from these totals.
