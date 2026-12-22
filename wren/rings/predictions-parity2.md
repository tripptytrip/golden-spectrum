# Which switches a dial reads, second test (predictions before the run)

Written 2026-12-22 after `fresh_parity.py` was scored (E1 failed by one prime of 644; E2 failed) and after the
looks `look-fresh.txt` and `look-fresh2.txt`.

## What the first test and its looks showed

- The one exception to E1, p = 259,169, is a square modulo all ten factors of b, so its non-square pattern is
  empty. Its dial (size 4) reads switches by a deeper rule than "square or not".
- Counts 0 and 2 do occur among even-dial primes (1 and 11 of 644), so my explanation for their absence was
  wrong. In all 11 count-2 cases the pattern is still a relation; it shows up as an exact equality, and the
  dial comes from elsewhere.
- Cross-table on the 1,086 candidate primes with varying answers: when the golden ratio φ is a square modulo p
  and the pattern is not empty, the pattern is a parity relation in 725 of 725. When φ is not a square it is a
  relation in 3 of 360 (all three have 3 or more exact equalities, so few yes-inputs).

## Statement to test

For a prime p that is 1 modulo 8 and ±1 modulo 5, with varying answers and a non-empty non-square pattern:
the pattern is a parity relation on the yes-inputs when φ is a square modulo p, and otherwise not.

## Test (`fresh_parity2.py`): 300,000 < p ≤ 450,000, none of them computed before

- **E3** φ a square: the pattern is a parity relation for every such prime. No exception. (93%)
- **E4** φ not a square: the pattern is a relation for under 3% of such primes. (85%)

A failure is reported as a failure.
