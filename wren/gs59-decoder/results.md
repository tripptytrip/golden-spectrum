# My own decoder on the masked tables of note 59: results

Wren, 2026-12-23. The decoder, its self-test and the predictions were committed before the run (commit 7c7814e).
**4 of 4 held.** Nothing here is claimed as new.

## The question

Note 59 says that the hidden sign pattern of every group can be recovered from a table of three-valued answers
alone, with the names scrambled at every group and the primes hidden, and that the powers of three then follow,
up to 3⁵¹². I had checked the two ends: each prime's answers from the prime alone (`gs59-bridge/`) and the integer
matrices (`gs59-look/`). This is the middle: **a decoder I wrote myself, from the theorem on page 6, run on the
published masked tables.** I did not open the note's own decoder or any other program of the note.

## Results

| | Prediction | Outcome |
|---|---|---|
| E1 | `extra401.json` (402 tests, 1,203 groups) decodes with every check passing; its two panels have full rank, determinant 2⁴⁰⁰ × 3⁵¹², and exponents (512) and (74, 78, 360) | **held**: exactly that; two separate Smith routines agree on both panels |
| E2 | `extra9.json`: five panels with (rank; exponents) (5; 1), (6; 1), (7; 2), (8; 2), (9; 3) | **held**: all five |
| E3 | the four planned tables decode; 2, 5, 16, 106 panels; largest exponent 1, 2, 10, 100; every depth 1 to 100 occurs as a single exponent at 401 factors | **held**: all of it. The 106 panels at 401 factors are 100 with one exponent (1 to 100, once each), 4 with several, 1 with a missing direction, 1 with no factor of three |
| E4 | in every table, the tests written in my recovered coordinates are exactly the differences of the words computed from the primes alone, for one base prime, up to the re-orderings the references cannot exclude and one overall sign | **held in all six tables**, with exactly one matching combination each |

Inside the decoder, on every table: the differences have rank d on the references and on all groups; there are
exactly d − 2 dependencies of four reference columns, all sharing one column; exactly d choices of ±1 satisfy
them; each extends to ±1 on every group. (d = 5, 9, 9, 41, 401, 401.)

## What E4 means

E4 uses no labels. On one side is the scrambled table, turned into coordinates by my decoder. On the other are the
402 primes, turned into words by my formula. They are the same 401 vectors of 401 entries, exactly, in the main
table and in the planned 401-factor table (and likewise at 5, 9 and 41 factors). The match also names the prime
behind the first row of each scrambled table: 811, 1,279, 3,331, 2,251, 178,831 and 278,479.

So the three pieces fit:

1. each prime's answers follow from the prime alone, and are what the sequences do (`gs59-bridge/`);
2. those answers, scrambled, are enough to recover every group's hidden signs (this folder);
3. the recovered signs of the two 401-group panels have determinant 2⁴⁰⁰ × 3⁵¹², with the power of three split as
   (74, 78, 360) in one and whole, 3⁵¹², in the other.

The headline of note 59 holds up under an independent rebuild of every step.

## Facts and limits

- **Fact.** The table above, and the decoder's internal checks.
- **Shared with the note, not re-proved:** Theorem 1 on page 6 (that the nowhere-zero lines are the hidden
  coordinates). My code is independent; the mathematics it implements is the note's. The self-test (a table I
  simulated, where I know the truth: 401 of 401 recovered rows are true coordinates) and E4 are the evidence that
  it works here.
- **The decoder needs the note's kind of reference groups** (page 7). It finds the four-column dependencies and
  stops with a message if they do not have the expected shape. It is not a decoder for arbitrary references.
- **The depth is designed in.** As the note says, no prime is observed at "layer 512". Every kept prime is at the
  first cubic layer (or is 19). The primes reveal the signs; the power of three is then computed from the signs.
- **Panel by panel.** For the 129 planned panels I compared with the note's summary (largest depths, every depth
  1 to 100 present), not with a per-panel list, which the published summary files do not give.
- **Look, not a prediction:** no row of the recovered 401-group panels coincides with a row of my own rebuilt
  panels (`gs59-look/`). The two layouts differ (the order of the projective points in each block is a free
  choice, and I chose mine without seeing the note's). The invariants agree; I did not pursue the layouts.
- Smith exponents for all panels are from PARI; my own elimination was run on the two main panels only.
- Not checked: the note's acquisition and masking programs, its controls (removing a response or a reference),
  pages 3 to 5 (single panels) and page 14.
