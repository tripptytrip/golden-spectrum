# Bridge test at 401 factors: results

Wren, 2026-12-23. Predictions and script were committed before the run (`predictions.md`, commit fae1257).
**3 of 3 held.** Nothing here is claimed as new.

## The question

Note 59 recovers hidden sign patterns, and from them a factor of 3⁵¹², out of the joint answers of 402 selected
primes on a catalogue of 401 factors. For each kept prime it records a word: one coefficient modulo 3 per factor.
The word says which of the three members the prime selects in every group (member = w·s for sign pattern s).
I had checked the integer matrices behind 3⁵¹² (`gs59-look/`). This test is about the other half, the part
that involves primes: **can each prime's word be computed from the prime alone, and is it what the sequences
actually do?**

## The formula

For a prime p that splits and has 3 | p − 1, let q be the full power of 3 in p − 1. Take logarithms, to the base
of an element of order q, of φ^((p−1)/q) and of δ_i^((p−1)/q), where δ_i is the i-th factor's generator divided by
its conjugate: X and Y_i modulo q. Write X = 3^k·χ with χ prime to 3.

- k = 0: the word is zero.
- k ≥ 1: w_i = χ⁻¹·(Y_i / 3^(k−1)) modulo 3.

A few hundred modular powers per prime. No sequence, no answers. It is the 3-part of test (2) of note 57, page 3,
and for k = 1 it is the formula of the earlier bridge tests (`gs56-check/`).

## Results

| | What | Outcome |
|---|---|---|
| calibration | the three full-response primes printed in note 57 (no note-59 data) | the printed words, 3 of 3 |
| C | the one convention I allowed to be fixed, on the five-factor file (6 primes, which I had seen) | recorded words equal the formula's as they stand; no sign change was needed |
| P1 | the word from the prime alone equals the recorded word: 9, 41 and 401 factors | **held: 454 of 454 primes, 163,014 of 163,014 coefficients** (402 of 402 primes and 161,202 of 161,202 coefficients at 401 factors) |
| P2 | the recurrence itself, every prime of all four files: one member per group, the member is w·s, and the word read off the recurrence equals the formula's | **held: 460 of 460 primes, 232,624 of 232,624 groups** |
| P3 | the formula gives a word for every recorded prime | held: 460 of 460 |

For P2 the groups were all of them at 5 and 9 factors (16 and 256), and at 41 and 401 factors the anchor, every
single flip and 150 random groups (192 and 552 groups per prime). Each group has three sequences, so P2 rests on
697,872 yes/no answers computed from the recurrence.

## What the layers show

Of the 460 primes, 4 are at k = 0 and **456 are at k = 1**. None is deeper. The four at k = 0 are the prime 19,
which is the first kept prime of every file and has the zero word in each.

At k = 1 the word is χ⁻¹·Y_i modulo 3 with φ a cube but not a ninth power modulo p. In plain terms each coefficient
is a cubic residue symbol of one factor, scaled by the class of φ. So the 402 rows of answers behind the 3⁵¹²
panel are 402 rows of cubic residue symbols, each computable from its prime in a fraction of a second.

## Facts and limits

- **Fact.** The table above. Every recorded word at 401 factors is what the formula gives and what the sequences
  do on the groups tried.
- **This does not check the decoder.** I did not run or read the note's reconstruction, the masking, or the scoring.
  The test shows the inputs to that reconstruction are right and are explained by the prime alone. Together with
  `gs59-look/` (the two 401-group panels do have determinant 2⁴⁰⁰ × 3⁵¹² and exponents (74, 78, 360) and (512)),
  both ends of the headline are checked; the step joining them, recovering the hidden signs from scrambled
  answers, is not.
- **Selected primes.** These are the primes the note kept, not every prime in a range. The formula's test on every
  eligible prime in a range is in `rings/` (rows L1 and C2) and in `gs57-check/` (V1).
- **Groups sampled at 41 and 401 factors.** The recurrence was run on 192 and 552 groups per prime, not on all
  2⁴⁰ or 2⁴⁰⁰. The anchor and single flips determine the word; the 150 random groups test that the member really
  is w·s away from them.
- **One convention was open** (the recorded words as they stand, or negated) and was fixed on six primes I had
  already seen. It came out "as they stand".
- The note states the same generator rule as mine (least positive second coordinate, then first). The match in
  every coordinate confirms the two implementations agree on all 401 + 41 + 9 + 5 generators.
