# The fourth-power layer, read from how p is written as x² − 5y²: results

2026-12-22. Predictions and code were committed before the runs (`predictions-quartic.md`, commit ed9b0b3).
**3 of 3 held.**

## The statement

Write the prime as p = x² − 5y² with x > 0. For the i-th factor of b, with generator x_i + y_i√5 and norm N_i:

- whether the generator is a square modulo p is decided by whether (x·y_i − y·x_i)·y_i is a square modulo q_i,
  times the sign (−1)^(a0·y_i + b0_i·y + y·y_i), a0 = (x − y − 1)/2, b0_i = (x_i − y_i − 1)/2;
- the weight of switch i in the fourth-power layer (a number modulo 4) is that sign combined with the
  fourth-power symbol of N_i modulo p.

The layer exists when p is 1 modulo 16 and φ is a fourth power modulo p. Every yes-source then has weight
sum equal to a target modulo 4.

So the squares layer is read from residues of p, and the layer above it from the pair (x, y), through the
determinant x·y_i − y·x_i. That is the same kind of determinant that found the loop lattices in `loop-net`.

## Tests

| | What | Outcome |
|---|---|---|
| R1 | the generator's square symbol equals the formula from (x, y): 7,352 primes from 30,000 to 200,000, ten generators each | held: 73,520 of 73,520 |
| R2 | every yes-source satisfies the weight sum modulo 4: primes 1 modulo 16 with φ a fourth power, 30,000 to 450,000, answers from my own sequence computation | held: 268 of 268 primes with a yes; the 244 primes predicted "never" are all "never" |
| R3 | primes with an empty non-square pattern: the switches of weight 2 are the parity relation actually seen | held: 1 of 1 |

R3's one prime is 259,169, the exception of the parity study. It is a square modulo all ten factors, and its
dial of size 4 was seen to read switches 1, 3, 5, 6, 8. From 259,169 = x² − 5y² the formula gives weight 2 at
exactly switches 1, 3, 5, 6, 8.

## Facts and assumptions

- **Fact.** The three rows above. R3 rests on a single prime in this range.
- **Assumption.** The derivation (quadratic reciprocity in Q(√5), with the sign coming from the prime 2) is a
  sketch. I was least sure of the sign; it held in all eight classes of (x mod 4, y mod 4).
- R1 is a statement of classical number theory and does not involve the catalogue. Nothing is claimed as new.
- **Not done.** Readable targets for this layer; the cube layer.
