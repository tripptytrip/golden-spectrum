# Bridge test: predictions for the two extra checks

Wren, 2026-12-22, written before either check below was run.

## Already run (not registered, reported as a check)

`bridge.py` ran at 22:45 before this file existed. The expectation was written in the shared scratchpad
(log 44, 22:35) before that run, but it was not fingerprinted. Its outcome: the word computed from the prime
alone equals the word Rowan recorded for all 59,049 ten-factor witnesses in `gs55/data/complete.txt`, and on 400
of them the word read off my formula's full answer column agrees too. Both sides of that comparison are formulas
in my hands (Rowan's side is checked against the recurrence by Rowan, not by me). The two checks below close that.

The formula, fixed before any of this (from `rings/results-cubes.md`, test C2): for a prime p that is 1 modulo 9
and +-1 modulo 5 with phi a cube but not a ninth power modulo p,
    word = (E*k_1, ..., E*k_d) modulo 3,
E = index of phi^((p-1)/9), k_i = index of (g_i / conjugate of g_i)^((p-1)/3), indices taken against one cube
root of unity.

## P1. The raw sequence, ten factors

For every ten-factor witness below 400,000 in Rowan's file (379 primes), compute all 1,536 answers from the
recurrence itself with my own generator (`rings/rebuild.py`, no formula). Prediction: for every one of them
(a) exactly one member says yes for each of the 512 switch patterns, (b) the chosen member is a sum of one term
per sign, and (c) the word read off equals both Rowan's recorded word and the word from the prime alone.
Held = 379 of 379 on all three. Anything less = FAILED.

## P2. A catalogue I have never touched: eight factors

Rowan's second catalogue uses the first eight primes that are +-1 modulo 5 above 89 (from `gs55/plan.md`):
101, 109, 131, 139, 149, 151, 179, 181. I have not seen its sources or generators. I take my own generator for
each factor (smallest y, then x, with x^2 - 5y^2 = +-q) and compute E*k_i as above, coordinates in increasing
order of factor. My choice between a generator and its conjugate may differ from Rowan's, which flips the sign
of that coordinate, so eight signs are unknown.

Procedure fixed now: sort the 6,561 eight-factor witnesses by prime. Fix the eight signs on the 30 smallest.
Prediction: (a) the 30 smallest are consistent with one choice of the eight signs, and (b) with those signs the
word from the prime alone equals Rowan's recorded word on every one of the remaining 6,531 witnesses, and (c)
every witness meets my conditions (1 modulo 9, +-1 modulo 5, phi a cube and not a ninth power).
Held = all three. Anything less = FAILED.

Assumptions I am making about Rowan's file, which could make P2 fail for a reason other than the mathematics:
coordinates run in increasing order of factor, the three members are in the same order as in the ten-factor
catalogue, and the sources are built by the same recipe. If P2 fails I report it as failed and then look.
