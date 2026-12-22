# Ring research, first study: which switches does a prime's dial read?

2026-12-22. Work in this folder is mine; the golden-spectrum folder belongs to another session and was only read.

## Step 0: the raw object, rebuilt (`rebuild.py`)

My own generator and my own way of computing answers (the orbit of the zero line modulo p; ring by Smith form).

- 1,536 sources: identical to the team's catalogue, 1,536 of 1,536 (switch pattern, member, both starts).
- Answers at the team's eleven fixed primes: identical bit strings for all 1,536 sources.
- Census of the 3,245 primes up to 30,000: every row identical to the team's (kind, number of yeses, exact
  equalities, dial sizes, first yes): 3,245 of 3,245.

## The finding

b = 11 · 19 · 29 · 31 · 41 · 59 · 61 · 71 · 79 · 89. Switch i belongs to the i-th factor.
"Pattern" of a prime p: the set of switches (1 to 9) whose factor p is NOT a square modulo.

**For a prime p that is 1 modulo 8 and ±1 modulo 5, with the golden ratio φ a square modulo p: the yes-sources
of p all have the same parity on the switches of the pattern.** For primes with a dial of even size this is
the dial's parity: the switches with odd weight are exactly the factors at which p is not a square.

So this part of a prime's rule can be written down from p alone, with no sequence computed and no examples.

## Tests (predictions and code committed before each run)

| | range | prediction | outcome |
|---|---|---|---|
| look | p ≤ 30,000 | (not a prediction) | 81 of 81 even-dial primes follow the pattern |
| E1 | 30,000 to 300,000 | every even-dial prime follows the pattern | **FAILED by one**: 643 of 644 |
| E2 | 30,000 to 300,000 | number of non-square factors (of ten) is even and never 0 or 2 | **FAILED**: even in 644 of 644, but 0 occurs once and 2 occurs 11 times |
| E3 | 300,000 to 450,000 | φ a square: the pattern is a parity relation, no exception | held: 353 of 353 |
| E4 | 300,000 to 450,000 | φ not a square: a relation in under 3% | held: 1 of 188 |

In the second range all 303 even-dial primes follow the pattern, and φ is a square for every one of them.

### The failures

- **E1's exception, p = 259,169.** This prime is a square modulo all ten factors, so its pattern is empty and
  there is nothing for the rule to say. Its dial (size 4) reads switches 1, 3, 5, 6, 8 by a deeper rule than
  "square or not". My statement did not allow for an empty pattern.
- **E2.** I had argued that a pattern of one or two switches would appear as an exact equality and never as a
  dial. The pattern does appear as an exact equality in all 11 such cases, but a dial is present as well, coming
  from elsewhere. My explanation was wrong.

### Looks after scoring (first range)

- 1,086 candidate primes with varying answers: φ a square and pattern not empty, relation in 725 of 725;
  φ not a square, relation in 3 of 360 (all three have 3 or more exact equalities, so few yes-sources).
  This look gave E3 and E4, which were then tested on primes not computed before.
- The E4 exception in the second range, p = 446,881, has a single yes-source, so every relation holds trivially.

## Facts and assumptions

- **Fact.** The table above. In all, 1,078 primes with φ a square and a non-empty pattern in the two fresh
  ranges; the pattern is a parity relation for every one.
- **Fact.** For even-dial primes the number of non-square factors among all ten is even in 947 of 947.
- **Reading (assumption, not proved here).** A source says yes at p when a product of switch elements lands in
  a subgroup modulo p. The switch element of factor q is g²/(±q), a square modulo p exactly when ±q is; p is
  1 modulo 4, so quadratic reciprocity makes that "p is a square modulo q". The condition on φ is what lets
  the square-or-not layer exist at all. This is classical (Kummer theory and quadratic reciprocity) and is
  very likely implicit in the team's proofs (GS11, GS38, GS39). I found no statement of it in their notes.
  Nothing is claimed as new.
- **Not predicted.** The target (which of the two parities says yes), and the deeper layers: fourth powers
  when the pattern is empty, cubes for the member, and dials of other sizes.
