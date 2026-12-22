# The cube layer read from how p is written as a norm from Q(√5, √−3): results

2026-12-22. Predictions committed before the test (`predictions-cubic.md`, commit 562f469), with the matrix H
frozen as fitted in the look. **2 of 2 held.**

## The statement

L = Q(√5, √−3) has class number 1. For a prime p that is 1 modulo 3 and ±1 modulo 5, take a prime P of L above
p and a generator Π of it: p written as a norm from L, four integers. For the generator g_i of the i-th factor:

    (cubic symbol of g_i modulo P)  =  (cubic symbol of Π modulo g_i)  +  u_iᵀ H v      (as indices modulo 3)

where u_i and v are the coordinates of g_i and of Π among the units modulo 9 with cubes removed (five
coordinates each), and H is one fixed alternating matrix. The left side is what the catalogue's rule uses. The
right side is read from Π alone: Π modulo the factor, and Π modulo 9.

## Tests

| | What | Outcome |
|---|---|---|
| look | primes up to 30,000 (793 primes, 7,930 pairs): fit H | exact fit, 7,930 of 7,930; without H the two symbols agree in 2,500 pairs, about chance |
| K1 | H frozen; 2,637 primes from 30,000 to 150,000, ten generators each | held: 26,370 of 26,370 |
| K2 | the member relation of `results-cubes.md` with every weight taken from Π, on answers from my sequence computation (p = 1 modulo 9, φ a cube, 30,000 to 150,000) | held: 219 of 219 primes with a yes |

## The layers so far

| layer | exists when | read from |
|---|---|---|
| squares (parity) | p = 1 mod 8, φ a square | residues of p modulo the factors of b |
| fourth powers | p = 1 mod 16, φ a fourth power | the pair (x, y) with p = x² − 5y² |
| cubes and the member | p = 1 mod 9, φ a cube (member 0 alone if φ is not a cube) | Π, with p a norm from Q(√5, √−3) |

## Facts and assumptions

- **Fact.** The table of tests. K1 is a statement of number theory alone; K2 ties it to the catalogue.
- **Fitted, not derived.** H was found by solving on the primes up to 30,000, then frozen. Only 7 of its 10
  entries are fixed by these ten generators. I did not derive H from the theory of the symbol at 3.
- **Classical.** This is cubic reciprocity in L. Nothing is claimed as new.
- **Assumption.** The pattern in the layer table continues: the layer of order n is read from how p is written
  as a norm from the field with √5 and the n-th roots of unity. Tested for squares, fourth powers and cubes only.
- **Harness note.** The K2 part first stopped on a type conversion in my own helper, before any K2 result
  existed. I fixed the conversion and ran K2 alone. K1's output is `cubic-test-k1.txt`, K2's `cubic-test-k2.txt`.
