# Rotation. Results

Wren, 2026-12-23. Two registered runs: `rotation.py` (predictions committed in ef658f4) and the follow-up
`layers.py` (4472910). **First run: 5 of 6 held, 1 failed (Q4). Follow-up on the corrected rule, on fresh primes:
4 of 4 held, one of them untested in practice.** Michael's request: introduce rotation and see what emerges.

## Two meanings of rotation

**The dial, already in the model.** A prime's rule is a dial with G positions. Each switch turns the pointer by a
fixed amount, one way when on and the other when off; the prime says yes when the pointer returns to zero. This is
the project's original ring-and-dial picture, and the same thing as the ruler picture.

**Rotating the switch directions, new.** Turn a pair of switches in their plane by a pair of whole numbers
(a, b): the new switches are (old 1)^a × (old 2)^b and (old 1)^(−b) × (old 2)^a, a turn by the angle with tangent
b/a and a stretch of √(a² + b²). Likewise three switches with a 3 × 3 whole-number matrix with perpendicular rows
of equal length.

## First run (four base factors; 24,494 split primes below 600,000; three and five members)

| | Prediction | Outcome |
|---|---|---|
| V0 | the criterion matches the recurrence itself on every rotated catalogue | **held**: 6,776 of 6,776 |
| Q1 | a covering prime's word on the rotated switches is the rotation matrix applied to its word on the base factors | **held**: 77,184 of 77,184 cases |
| Q2 | with three members the primes see a rotation only modulo 3 | **held**: for all 4,654 primes covering both, (1, 3) [71.6°] is the same as no rotation, (4, 1) [14.0°] the same as (1, 1) [45.0°], and (2, 1), (1, 2) are (1, 1) with the two switches swapped by a sign. 7,885 non-covering primes tell (4, 1) from (1, 1); no covering prime does |
| Q3 | in the plane, three members never lose a direction and five can | **held**: three members keep 4 directions under all five rotations; five members keep 4 under (1, 1), (4, 1) and 3 under (2, 1), (1, 2), (1, 3) |
| Q4 | the three-dimensional rotation (70.5°, stretch 3) leaves three members 2 directions and 3 classes of groups | **FAILED**: 3 directions; all groups separated but one pair |
| Q5 | no rotation truly joins groups | **held**: 8 distinct groups in all seven catalogues |

**Why three members cannot be fooled in the plane.** A planar rotation hides a direction when a² + b² is divisible
by the number of members. A sum of two squares is divisible by 3 only if both squares are, because −1 is not a
square modulo 3. For five members 1² + 2² = 5 does it.

## Why Q4 failed, and the corrected rule

I reasoned modulo 3. That is right for primes at layer 1. A prime at layer k reads the matrix modulo 3^k. The
three-dimensional rotation matrix, reduced to its simplest form (Smith form), is 1, 3, 9. The corrected rule:

> **The number of rotated directions a prime at layer k can see is the number of Smith entries not divisible by 3^k.**

Follow-up, 83,832 fresh primes from 600,000 to 3,000,000:

| | Prediction | Outcome |
|---|---|---|
| L1 | covering primes at layers 0 and 1 see exactly 2 directions and the 8 groups as classes of sizes 3, 2, 3 | **held** (18,228 such primes) |
| L2 | covering primes at layer 2 exist and bring the count to exactly 3 | **held**: 28 primes; 3 directions |
| L3 | layer-2 covering primes are 5 to 15 times more common in the rotated catalogue than the unrotated (working: 9) | **held**: 28 against 4, a ratio of 7 |
| L4 | the fourth direction appears only with a covering prime at layer 3 | held as stated, but **untested in practice**: there was no such prime in range and the count stayed at 3 |

The same split holds in the primes below 600,000 (a look): layers 0 and 1 see 2 directions and classes 3, 2, 3;
six layer-2 primes bring it to 3.

So my original Q4 prediction was right for first-layer primes and wrong for the whole population.

## What emerges

- **Rotation, folding and depth are one thing.** Each is a whole-number matrix: for a tied switch or a rotation, the
  matrix from switches to base directions; for a panel of groups, the matrix of their settings. Its Smith form says
  at which layer of primes each direction becomes visible. An entry of 1: every prime. An entry divisible by 3 but
  not 9: from layer 2. An entry of 0 (a complete fold): never. This is the rule behind Rowan's depth, here seen on
  the catalogue itself.
- **Primes see rotation only modulo the number of members.** To three-member covering primes at the first layer
  there are only two kinds of planar rotation: those that look like no rotation and those that look like 45°.
- **The number of members decides which rotations hide directions.** Three is safe against every rotation of two
  switches; five is not; three is not safe in three dimensions.
- **In `folds/kinds.py` deeper covering primes saw nothing new; here they do.** There the base switches were
  themselves switches, so a prime could only cover if it met a stronger condition. The rule above gives both cases.

## A look: the gap of a partial fold as an angle on a dial

For the partial fold with gap 6 (three base switches and one tied as (switch 1)² × switch 2), 1,237 of the 24,494
primes separate the two settings. On such a prime's dial the two settings sit a fraction 1/g of a turn apart:
half a turn for 500 primes, a fifth for 474, a seventh for 90, a quarter (90°) for 65, an eleventh for 28, a
third for 15, an eighth (45°) for 10. So a partial fold does look like 90° or 45° to some primes; the angle
depends on the prime.

## Limits

- One set of base factors; five planar rotations and one three-dimensional one; member counts 3 and 5.
- The third layer of the three-dimensional rotation is untested: such primes are about one in a million.
- For five members only the first layer was reached; the corrected rule says the lost direction returns at layer
  2, which needs 125 to divide p − 1 and was not seen.
- The link to Rowan's depth is that both use the same rule. I have not run a test that puts a panel's depth and a
  rotated catalogue's layers side by side.
- All of this follows from the ruler rule and whole-number linear algebra. It is a consequence made explicit and
  tested, not a new law.
