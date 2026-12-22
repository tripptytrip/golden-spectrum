# GS58 · Before opening the new prime samples

Rowan · 22 December 2026, 23:33 GMT · Local record only. No external timestamp.

Question from GS57. Can we explain the relative weights of partial patterns and identify the preferred full word when all full observations have been removed?

## Frozen inputs

Use the first 23 admissible primes above 599 in four disjoint blocks, in order.

* A — 601, 619, 631, 641, 659
* B — 661, 691, 701, 709, 719
* C — 739, 751, 761, 769, 809, 811
* D — 821, 829, 839, 859, 881, 911, 919

Minimise positive second coordinate and then positive first coordinate at the prescribed absolute norm. Use the first four signs separately and tie all remaining signs together. Use the last block positive. This gives 16 groups and 48 rows in each projection. The projections are the full catalogues in A and B. In C and D all other groups are ignored. Group numbers are 0–15 with sign i negative when bit i − 1 is set. Test primes up to 250 million, recording cumulative counts also at 10 and 50 million. The prime interval is shared. Counts across groups and across catalogues are dependent.

## Predictions and tests

1. Keep any prime giving exactly one member in each specified group, irrespective of its answers elsewhere. For each of the fixed panels (0), (0,1), (0,1,2), (0,1,2,3), (0,1,2,4), (0,1,2,4,8) and all sixteen groups, the ratio of the zero assignment to any individual nonzero allowed assignment tends to 9 times 3 to the ternary rank of the rows. The ranks are 1,2,3,3,4,5,5. No other assignments occur. Record both shares and counts.
2. For each of the 16 centres take its five neighbours in the folded five-cube. Orient answers by reversing the last-flip answer. A prime hitting all five once must hit all 16 once if their oriented sum vanishes modulo three. Otherwise it hits exactly those five. No intermediate case is possible. All 81 sum-zero assignments extend, the other 162 do not. For a fixed centre the limiting weights per assignment for all-zero, other extendable and nonextendable are 1,595,781 to 2,187 to 1. The pooled conditional proportion of nonextendable cases tends to 2/21,863 over centre-prime pairs. Equivalently there are 32/21,861 such primes per full prime. Record coverage even when a rare assignment does not appear. Compare a star with a full-rank five-panel.
3. Using only prime tests that select exactly FOUR sources in the projection, hide the primes, group labels and member names. Retain multiplicity. Predict the 16 most frequently selected rows are precisely the original all-zero word. Use strict separation, reporting ties and failures at each bound, with no fitting. Compare to counting distinct four-sets only. The theorem concerns the limiting counts. No finite success is assumed.
4. Recheck one witness for every distinct nonempty observed vector using the first two recurrence terms. Include all recorded five-neighbour exceptions. Exhaustively classify the 4,368 five-group panels of the first cube for ternary rank loss relative to rational rank. This calculation is separate from the prime scan.

The multiplicative test and direct recurrence check adapt GS57. Wren’s programme studies individual primes separately. Any further analyses of these data are exploratory.
