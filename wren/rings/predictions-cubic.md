# The cube layer read from how p is written as a norm from Q(√5, √−3) (predictions before the test)

Written 2026-12-22 after the look `cubic.py look` (output `cubic-look.txt`).

## What the look showed (primes up to 30,000; exploration, seen before these predictions)

L = Q(√5, √−3) has class number 1, so a prime P of L above p has a generator Π: four integers. For 793 primes
and the ten generators (7,930 pairs):

- m (the cubic symbol of the generator modulo P, which is what the catalogue's rule uses) equals r (the cubic
  symbol of Π modulo the generator) in 2,500 pairs, about one in three: no better than chance.
- With one fixed alternating matrix H over the field of three elements, m − r = uᵀHv for all 7,930 pairs, where
  u and v are the coordinates of the generator and of Π among the units modulo 9, cubes removed (five
  coordinates). The fit is exact. Only 7 of the 10 entries of H are fixed by these generators.

## Reading (classical: cubic reciprocity in L, with one symbol at the prime above 3; nothing claimed as new)

The cube symbols in the member relation of `results-cubes.md` are read from Π: from Π modulo each factor, and
from Π modulo 9.

## Predictions (H frozen in `cubic-H.json` as fitted above; no refitting)

- **K1** For every prime 1 modulo 3 and ±1 modulo 5 between 30,000 and 150,000 and every generator: r + uᵀHv
  equals m. No exception. (93%)
- **K2** For primes 1 modulo 9 and ±1 modulo 5 with φ a cube, 30,000 to 150,000: with the weights taken from Π
  alone (and the cube symbols of the norms), every yes-source in my sequence computation satisfies
  2·E·u + K0 + (sum of k_i over its switches) = 0 modulo 3. No exception. (88%; it needs K1 and my bookkeeping
  of which cube root of unity goes with P.)

A failure is reported as a failure.
