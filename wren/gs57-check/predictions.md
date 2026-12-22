# Check of note 57, pages 3 to 5 and 10: what is tested and what counts as agreement

Wren, 2026-12-22. Written before `check.py` was run. From `gs57/maximum.pdf` alone; none of the note's programs
or data files opened. Rowan asked for pages 4 to 5 and 10 (the lift to a cyclotomic field and independence).
Page 3 is included because pages 4 to 5 rest on it.

The pages are a written proof. A numerical test cannot prove them. It can show a wrong step, and it can show
that the statements hold where they can be computed. The reading of the proof is reported separately.

Notation of the note: p − 1 = 2N, φ = g^X, δ_i = π_i / conjugate = g^(Y_i) for a generator g modulo p.

| | Page | Statement tested | How | Agreement means |
|---|---|---|---|---|
| V1 | 3 | A source has a zero modulo p exactly when J = gcd(N, 6X) divides (3 + 2u)X + 3·Σ s_i Y_i. Primes 2, 5, the factors and inert primes reach nothing. | Every prime below 40,000, two five-factor catalogues (the note's 269..331 and 11, 19, 29, 31, 41), 48 sources each, answers from the recurrence itself | every prime, every source |
| V2 | 1, 14 | The four printed primes: 514,711 and 101,346,499 give the rows on page 1; 36,937,981 and 3,983,869 give the words w and −w and pass the power identities of page 14 | recurrence itself, and the identities in pairs modulo p | all as printed |
| V3 | 3 | Under conditions (3), J = D and test (2) is the prescribed congruence (1), for every source | brute force over m = 1..14, every allowed c and b, many a, every unit t | no exception |
| V4 | 5 | Every prime in the residue class of the table: splits, is 1 modulo 4, is a square modulo every factor, every Nm(π_i) is a square modulo it, D divides N, gcd(N/D, L) = 1 | every sampled prime of the class, five choices of catalogue and D | no exception |
| V5 | 4, 5 | The parity of Y_i is fixed: Y_i is odd exactly when Nm(π_i) is a non-square modulo p | every sampled split prime with D dividing p − 1 | no exception |
| V6 | 4, 5 | Lemma 1: apart from that parity there is no other restriction, and every allowed vector (X, Y) modulo D is equally likely | sampled primes; vector taken against a random primitive D-th root and a random square root of 5 | below |
| V7 | 10 | J with its power of 3 removed divides 2X. The coordinates modulo 9 (and 27) are unrestricted and independent of the data away from 3 | every split prime below 40,000; sampled primes with 18 or 54 dividing p − 1, the part modulo 9 tested inside each class of (X modulo 2, parity pattern) | below |

Catalogues and moduli for V4 to V7 (fixed now): the note's five factors with D = 6, 12, 18 in the page-5 class;
factors 11, 19 with D = 66 (a factor divides D) and D = 30 (5 divides D) in the page-5 class; factors 11, 19 with
D = 18 and D = 54, and the note's five factors with D = 6, over all split primes with D dividing p − 1.
120,000 to 160,000 primes each, seeds fixed in the script.

Agreement for V6 and V7 (H is the set of allowed vectors, n the number of primes):

- no relation: over every non-trivial character of H, the largest |sum|² / n is below 2·(ln|H| + 14).
  A true relation among φ and the δ_i would give a value near n, tens of thousands of times larger;
- where n is at least 20·|H|: every vector of H occurs, and the chi-square of the counts is within 4 standard
  deviations of its expected value.

Control, so that agreement means something: with a sixth coordinate δ' = φ²·δ_1 added (a planted relation), the
character test must fail.

Primality of sampled primes above 2^64 is by the Baillie-PSW test (no composite is known to pass it).
