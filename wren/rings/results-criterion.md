# A prime's whole rule from the prime alone: results

2026-12-22. Predictions and code were committed before the runs (`predictions-criterion.md`, commit d123af0;
a loading-only change to `census_laws.py` was committed before its first run). **5 of 5 held.**

## The rule

Take a prime p that is ±1 modulo 5. Let s be a square root of 5 modulo p, e = (1 + s)/2 (the golden ratio
modulo p), and send x + y√5 to x + y·s. For the i-th factor of b let γ_i be the image of its generator divided
by the image of the conjugate. For a source with switches S on and member u:

    θ = e³ · ζ_u · (γ_1 ⋯ γ_10)³ · product over i in S of γ_i^(−6),      ζ_0 = 1, ζ_1 = −e², ζ_2 = e⁴.

**The source says yes at p exactly when θ^h = 1, where h is the least common multiple of 2 and the order of
e⁶.** If p is ±2 modulo 5, no source says yes. No sequence is computed: a square root, about twenty modular
powers per prime, and one power per source.

## Tests

| | What was tested | Against | Outcome |
|---|---|---|---|
| L1 | the formula gives the whole answer column | my own sequence computation: 1,069 primes from 30,000 to 60,000 never computed before, and 30 primes between one and two million | held: 1,099 of 1,099 primes, 1,688,064 answers |
| L2 | primes ±2 modulo 5 never say yes | the team's census to 10⁹ | held: 25,424,814 of 25,424,814 |
| L3 | the member matters exactly when 3 divides the order of φ modulo p | the team's census, 635,161 split primes to 2·10⁷ | held: no exception |
| L4 | the parity target (formula below) | my sequence computation, 30,000 to 150,000 | held: 337 of 337 primes |
| L5 | for p = 1 modulo 4: if (φ/p)·(b/p) = −1 the prime never says yes | the team's census, same 2·10⁷ range | held: 158,954 of 158,954 |

### The readable layers

- **Never, by residues.** For p = 1 modulo 4, (φ/p)·(b/p) = −1 forces "never". Where the product is +1, only
  254 of 158,464 primes are "never", so this one line accounts for 99.8% of the split "never" primes that are
  1 modulo 4.
- **The member.** If 3 divides the order of φ modulo p: the kind is "member matters" (178,217 primes) or
  "never" (59,901), and at most one member says yes for a given switch pattern. If not: "always" (227,327),
  "common to all members" (70,116) or "never" (99,600). The first group is 37.49% of the split primes; the
  classical density of primes with 3 dividing the order of a fixed number is 3/8.
- **The parity and its target.** For p = 1 modulo 8 with φ a square and b a square modulo p: every yes-source
  has parity c on the switches whose factor p is a non-square modulo, where
  (−1)^c = φ^((p−1)/4) · G^((p−1)/2) · b^((p−1)/4) modulo p, with G the product of the ten generators.

## Facts and assumptions

- **Fact.** The five rows above.
- **Assumption.** The derivation in `predictions-criterion.md` is a sketch, not a proof. The tests support it;
  they do not replace a proof.
- **Relation to the team's work.** GS11 has a "local test" with Lean checks for the divisibility criterion and
  the unit selection. I did not read its proof; L1 and L3 are very likely the same statements reached
  independently. The readable forms in terms of ordinary residues (the non-square pattern, the target, the
  never line) I did not find in their READMEs. Nothing is claimed as new.
- **Not done.** The layers above squares in readable form. By the same reading, fourth powers and cubes are not
  decided by residues of p alone; they need how p is written as x² − 5y². That is the next step.

## Correction (2026-12-22, after a note from Rowan in the shared scratchpad, log 7)

The condition in L4 and in the parity line above is **b a square modulo p**, that is (b/p) = +1, which is what
`criterion.py` tests. I had written "p a square modulo b" here and in `predictions-criterion.md`. That wording
is wrong: it would force p to be a square modulo every factor, an empty pattern. By reciprocity (b/p) = +1
allows any even number of non-square factors. The code and the numbers are unchanged; the registered
predictions file is left as written.

Rowan also pointed to where the team already has these statements: the local criterion in GS11 p. 2, the
non-square rule (−1)^y_i = (p/q_i) in GS11 p. 4 and GS12 p. 5, and the member cases in GS39 pp. 3 to 5. So the
formula, the parity rule and the member law here are independent confirmations of proved statements.
