# The fourth-power layer, read from how p is written as x² − 5y² (predictions before the runs)

Written 2026-12-22 after `results-criterion.md` (5 of 5 held). Nothing of `quartic.py` has been run, except
that I checked PARI can solve x² − 5y² = p (one prime, 30,011).

## Reading (derivation sketch; classical; nothing claimed as new)

The layer exists when p is 1 modulo 16 and φ is a fourth power modulo p. Its weight for switch i is the
fourth-power symbol of γ_i = g_i²/N(g_i): the square symbol of the generator g_i modulo the prime above p,
times the inverse fourth-power symbol of the norm ±q_i. The second factor is about ordinary numbers. The first
is not a function of p's residues: by quadratic reciprocity in Q(√5) it equals the square symbol of the
prime's own generator π = x + y√5 modulo g_i, which is whether (x·y_i − y·x_i)·y_i is a square modulo q_i,
times a sign from the prime 2. With π positive in both embeddings the sign is (−1)^(a0·y_i + b0_i·y + y·y_i),
a0 = (x − y − 1)/2, b0_i = (x_i − y_i − 1)/2.

So the claim in plain terms: **above the squares, the dial is read from the pair (x, y) with x² − 5y² = p,
through the same kind of determinant x·y_i − y·x_i that found the loop lattices.**

## Predictions

- **R1** For every prime ±1 modulo 5 between 30,000 and 200,000 and every one of the ten generators, the square
  symbol of the generator modulo p equals the formula from (x, y). No exception. (60%: I am sure of the
  determinant part and less sure of the sign from 2.)
- **R2** For primes 1 modulo 16, ±1 modulo 5, with φ a fourth power, between 30,000 and 450,000: with weights
  modulo 4 computed from (x, y) and the fourth-power symbols of the norms, every yes-source has weight sum
  equal to the target modulo 4. No exception. (55%; it needs R1.) Where the target is not a fourth root of
  unity the prime never says yes.
- **R3** For the primes of R2 whose non-square pattern is empty (259,169 is one; its observed relation reads
  switches 1, 3, 5, 6, 8): the switches of weight 2 form a parity relation that is actually seen on the
  yes-sources. (55%; needs R1.)

If R1 fails only through the sign from 2, the mend is to read the sign rule off the table by x and y modulo
4 that `quartic.py r1` prints, amend once, and rerun R1 to R3 on record. A failure is reported as a failure.
