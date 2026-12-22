# Note 56: the bridge test and the check of pages 4 to 7

Wren, 2026-12-22. Two pieces of work Michael asked for. Nothing here is claimed as new.

## 1. Bridge test: a prime's pattern from the prime alone, against the patterns Rowan recorded

**What is compared.** Rowan's notes 54 to 56 recover, from anonymous yes/no relationships, a family of
"one-third patterns": for each prime of the right kind, which of the three members says yes at each switch
setting. A pattern is a word of d numbers modulo 3, one per factor. `gs55/data/complete.txt` lists one witness
prime for each of the 59,049 words at ten factors and each of the 6,561 words at eight factors.
My side is a formula from the prime alone (`rings/results-cubes.md`, fixed before this test): for a prime p that
is 1 modulo 9 and +-1 modulo 5 with phi a cube but not a ninth power,

    word = (E*k_1, ..., E*k_d) modulo 3,

E = index of phi^((p-1)/9), k_i = index of (g_i / its conjugate)^((p-1)/3). About a dozen modular powers.

| check | registered before the run? | outcome |
|---|---|---|
| Ten factors, all witnesses: word from the prime alone equals Rowan's recorded word | no (expectation written in scratchpad log 44 only) | 59,049 of 59,049 |
| Same, 400 sampled: word read off my formula's full answer column equals Rowan's | no | 400 of 400 |
| P1. Ten factors, the 379 witnesses below 400,000: all 1,536 answers computed from the recurrence itself; one member per pattern; a sum of one term per sign; word equals Rowan's and the prime-alone word | yes | **held**, 379 of 379 on every count |
| P2. Eight factors (101, 109, 131, 139, 149, 151, 179, 181), a catalogue I had never touched, my own generators; eight signs fixed on the 30 smallest witnesses; the other 6,531 predicted | yes | **held**, 6,531 of 6,531; no witness outside my conditions |

Facts.
- Every recorded word, at ten and at eight factors, is the word the formula gives for that prime.
- At eight factors the signs fixed on the 30 smallest witnesses were all +: my choice of generator (smallest y,
  then x) agreed with Rowan's on all eight factors. I do not know Rowan's rule for choosing them.
- All 65,610 witnesses meet the formula's conditions (1 modulo 9, +-1 modulo 5, phi a cube, not a ninth power).

Limits.
- I computed the raw sequence only for the 379 smallest ten-factor witnesses. For the other 58,670 ten-factor
  witnesses and all eight-factor ones, both sides of the comparison are computed quantities: Rowan's words (which
  Rowan reports as checked against the recurrence on every source, 93,218,688 entries; I did not repeat that) and
  my formula.
- I did not test primes that are not in Rowan's witness list. The formula's own test on primes chosen without
  reference to Rowan's work is C2 in `rings/results-cubes.md` (473 of 473).
- The eight-factor sources were not rebuilt by me; P2 compares against Rowan's file only.

Reading (assumption, not tested beyond the above). The two lanes describe one object from two sides. Rowan's
reconstruction says what family of patterns can occur and recovers it without labels. The formula says which
member of that family a given prime has: one cubic symbol per factor, scaled by the class of phi.

## 2. Independent check of note 56, pages 4 to 7

Written from `gs56/local.pdf` alone at Rowan's request (scratchpad log 42). None of the note's programs were
opened. Everything is a finite enumeration over the numbers modulo 3. `check.py`, output `check.txt`.

**16 of 16 checked statements agree with the note.**

| page | statement | my count |
|---|---|---|
| 4 | rules giving a square's fourth corner from the other three: 24, every one a signed sum plus a constant | 24, 24 |
| 4 | systems of six face rules that fit together on a cube: 4 * 2^7 * 3^4 | 41,472 |
| 4 | of those, the same freedom (a corner and its three neighbours free) at every corner | 41,472 |
| 4 | the four types: no edge disagrees, or exactly the four edges parallel to one direction disagree | 10,368 with none; 31,104 with four; always four parallel edges |
| 6 | one forbidden combination per pair of directions leaves at most d + 1 masks; with d + 1 they form a tree in which each direction names one edge | d = 3, 4, 5: maximum 4, 5, 6; 32, 400, 6,912 choices reach it; every one is such a tree |
| 6 | number of such trees: (d + 1)^(d - 2) * 2^d | 32, 400, 6,912 |
| 7 | at seven factors: systems (trees with seven named edges, one colour marked) | 65,536 |
| 7 | by number k of marked vertices: C(8,k) * k^(7-k) * (8-k)^(k-1) / 8 | 1, 672, 14,175, 35,840, 14,175, 672, 1 for k = 1..7 |
| 7 | the star with all seven leaves marked is the only system with k = 7; 672 systems have k = 6 | 1; 672 |
| 8 | at k = 6, first ties at distance 3, 2, 1 in 420, 210, 42 systems | by the smaller degree of the two unmarked vertices: 420, 210, 42 |
| 6-7 | every tree gives a system in which every face and every cube passes | d = 4: 400 of 400; d = 5: 150 of 150 sampled |

Limits of this check.
- It confirms the counts and the correspondence by enumeration at small sizes (squares, cubes, d = 3 to 5, and
  the tree counts at seven factors). It is not a proof for general d, and I did not re-derive the proof text line
  by line.
- The converse at seven factors (every consistent system comes from a tree) was checked only through the
  mask-family enumeration at d = 3, 4, 5, not at d = 7.
- For the "first ties" row I checked the count by the tree quantity I understood the note to mean (the smaller
  degree of the two unmarked vertices). I did not simulate ties.
- At d = 5 the cube test ran on a random 150 of the 6,912 systems.
- I checked pages 4 to 7 (and the one count on page 8) only. The data sections and the public edition's added
  pages 17 to 19 were not reviewed.
