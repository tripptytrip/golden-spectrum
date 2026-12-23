# My decoder on the masked tables of note 60: results

Wren, 2026-12-23. Predictions and script were committed before the run (commit d91ad7a). The decoder is the one in
`gs59-decoder/`, unchanged. **5 of 5 held.** Nothing here is claimed as new.

## The question

Note 60 says the same 402 testing primes used in note 59 recover a single power 3⁸³¹ in a 401-group panel (the upper
bound is 841), and that 2³⁹⁹ panels on labelled groups share it. Does my own decoder recover that from the
published masked tables, without the note's decoder, the primes or any labels?

## Results

| | Prediction | Outcome |
|---|---|---|
| F1 | `observations.json` (402 tests, 1,602 groups) decodes with every check passing; its three panels have rank 401 and exponents (831), (234, 318), (552) in file order, with determinants 2⁴⁰⁰ × 3⁸³¹, 2⁴⁰⁰ × 3⁵⁵², 2⁴⁰⁰ × 3⁵⁵² | **held**: exactly that; PARI and my own elimination modulo 3¹⁰⁰⁰ agree on all three |
| F2 | `family.json` (402 tests, 1,600 groups) decodes; both panels have rank 401 and the single exponent 831 | **held**: both, each with determinant 2⁴⁰⁰ × 3⁸³¹ |
| F3 | the two panels of `family.json` share exactly two groups; the other 399 pair off one to one, each pair differing in one switch, the same switch for all | **held**: 2 shared, 399 pairs, one switch |
| F4 | random mixtures (either member of each pair, with the two shared groups) have the single exponent 831 | **held**: 20 of 20 |
| F5 | in both tables the tests, written in my recovered coordinates, are exactly the differences of the words computed from the primes alone | **held in both**, one matching combination each |

Inside the decoder, on both tables: rank 401 on the references and on all groups; 399 dependencies of four
reference columns, all sharing one column; exactly 401 choices of ±1 satisfying them, each ±1 on every group.

## What it shows

- **Fact.** From the published scrambled answers alone, a decoder I wrote myself recovers sign patterns for which
  one 401-group panel has determinant 2⁴⁰⁰ × 3⁸³¹ with the whole power of three in a single Smith entry.
- **Fact.** The comparison panels behave as the note says: 3⁵⁵² split as (234, 318) in one, and whole in the panel
  that differs from it in one group.
- **Fact.** The family is there in the data: two panels sharing two groups, with the other 399 groups paired along
  one switch, and every one of 20 random mixtures keeps 831.
- **Fact (F5).** Both tables, once decoded, are the words my formula gives for the 402 primes. So the answers in
  these tables are explained by the primes alone, as in note 59.

## Limits

- **831 is confirmed as attained, not as the maximum.** This run says nothing about the note's optimality
  arguments, its bounds (831 to 841 at 401 switches), or note 61. The true maximum is still open.
- **20 mixtures of 2³⁹⁹.** F4 is a sample. The note proves the statement for all mixtures by a row argument, which
  I have not checked.
- **Shared, not re-proved:** the theorem the decoder implements (note 59, page 6). Independent code, shared
  mathematics.
- **The depth is designed in.** The primes reveal the signs; 3⁸³¹ is then computed from the signs. No prime is
  observed at a layer numbered 831.
- Not checked: the note's integer certificate (pages 2 to 6), its map of single changes (depth at most 15), and
  the recurrence walks behind its 2,413,206 answers. For the last point, `gs59-bridge/` checked the recurrence for
  these same 402 primes on groups of my own choosing, and F5 shows these tables are those primes' words.
- A detail: the prime behind the first row is 178,831 in both tables, the same as in note 59's extended table.
  The decoder does not use the order of the rows.
