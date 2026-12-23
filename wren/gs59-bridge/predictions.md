# Bridge test at 401 factors: predictions

Wren, 2026-12-23. Written before `bridge.py run` was run.

**The question.** Note 59 recovers hidden sign patterns from the joint answers of selected primes: 6 primes at 5
factors, 10 at 9, 42 at 41 and 402 at 401. For each kept prime the note records a "word": one coefficient modulo 3
per factor, saying which member the prime selects in each group (member = w·s). Can each word be computed from
the prime alone, with no sequence and no answers?

**The formula** (fixed before this test; it is the 3-part of test (2) of note 57, page 3, and the general form of the
one used in the ten- and eight-factor bridge tests). Let q be the full power of 3 in p − 1 and take logarithms, to
the base of an element of order q, of φ^((p−1)/q) and δ_i^((p−1)/q): X and Y_i modulo q. Write X = 3^k·χ with χ
prime to 3. If k = 0 the word is zero. If k ≥ 1 then w_i = χ⁻¹·(Y_i / 3^(k−1)) modulo 3.

**What I have seen.** The layout of the four files, the whole five-factor file (6 primes with their words), and the
first line of the 401-factor file (prime 19, the zero word). I have not computed the formula on any of them. The
formula's convention was checked on the three full-response primes printed in note 57 (`bridge.py calib`:
514,711, 36,937,981 and 3,983,869 give the printed words), which uses nothing from note 59.

**Catalogue.** Factors as listed on the first line of each file. My own generator for each factor: least positive
second coordinate, then least first (the note states the same rule). Coordinates in the order listed.

| | Prediction | Held means |
|---|---|---|
| C | (not a prediction; the one convention I allow to be fixed) On the five-factor file the recorded words equal the formula's words, either as they stand or all negated. Whichever it is is then used unchanged. | |
| P1 | For every prime of the 9-, 41- and 401-factor files the word from the prime alone equals the recorded word in every coordinate. | 454 of 454 primes, 163,014 of 163,014 coefficients |
| P2 | The recurrence itself, for every prime of all four files: on every group tried, exactly one member has a term divisible by the prime, that member is w·s with w from the prime alone, and the word read off the recurrence (anchor against each single flip) equals the formula's word. Groups: all of them at 5 and 9 factors; at 41 and 401 factors the anchor, every single flip, and 150 random groups. | 460 of 460 primes, every group |
| P3 | The formula gives a word for every recorded prime (3 divides p − 1, X is not zero modulo q, and 3^(k−1) divides every Y_i). | no exception |

If C finds neither convention, P1 is FAILED. If P1 fails for a reason of bookkeeping (order of coordinates, a
different generator), I report it as failed and then look.
