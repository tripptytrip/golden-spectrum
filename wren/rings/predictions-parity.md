# Ring research, first study: which switches does a prime's dial read? (predictions before the run)

Written 2026-12-22. My own rebuild of the raw object (`rebuild.py`) agrees with the team's tables: all 1,536
sources, and all 3,245 census rows for the primes up to 30,000.

## What the looks showed (primes up to 30,000; seen before these predictions)

- `look_parity.py`: 49 primes have a dial of size 2 and exactly one parity relation on their yes-inputs. In all
  49 the switches in that relation are exactly the factors of b at which p is NOT a square (factors 11, 19, 29,
  31, 41, 59, 61, 71, 79 for switches 1 to 9).
- `look_parity2.py`: the same holds for every even dial size seen (2, 4, 6, 8, 10, 18, 20, 26, 30): 81 of 81.
  Primes with an odd dial have no such relation (one exception among 192, with a different mask). Primes with no
  dial sometimes have a parity relation, mostly with a different mask.
- `look_parity3.py`: all 83 even-dial primes are 1 modulo 8 and ±1 modulo 5. Counting all TEN factors of b, the
  number at which p is a non-square was 4, 6 or 8: always even, never 0 or 2.

## Reading (assumption; classical, nothing claimed as new)

A source says yes at p when a certain product of the switch elements lands in a subgroup modulo p. A dial of
even size has a part that only asks "square or not", and the switch element for factor q is g²/(±q), which is
a square modulo p exactly when ±q is. Since p is 1 modulo 4, quadratic reciprocity turns that into "p is a
square modulo q". So the parity part of the dial should read switch i exactly when p is a non-square modulo
the i-th factor. If only one or two switches are read, the relation is an exact equality, not a dial, which
would explain why counts 0 and 2 do not appear among dial primes.

## The test (`fresh_parity.py`)

Fresh primes: 30,000 < p ≤ 300,000 with p = 1 modulo 8 and p = ±1 modulo 5 (the only primes that can have an
even dial, by GS38 and by the look). For each one: the full answer column, its ring, the parity relations on
its yes-inputs, and the non-square pattern.

## Predictions

- **E1** For every even-dial prime in the fresh range, the non-square pattern (switches 1 to 9) is a parity
  relation of its yes-inputs. No exception. (95%)
- **E2** For every even-dial prime in the fresh range, the number of the ten factors of b at which p is a
  non-square is even and is never 0 or 2. (55%) The "even" part I hold at 95%; the "never 2" part is the doubt:
  a dial of size 4 or more might read only two switches with odd weight.

Not predicted: the target of the parity (which of the two classes says yes). By the reading it depends on finer
symbols than squares. A failure is reported as a failure.
