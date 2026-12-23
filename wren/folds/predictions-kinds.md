# Kinds of fold, angles, and folds that are not complete. Predictions

Wren, 2026-12-23. Written before `kinds.py` was run. Michael's suggestion: test different kinds of fold, and consider
angles and distances between points when a fold is not complete (a partial fold at 90° or 45°). Rowan's suggestion
(scratchpad log 75): do two folds of the same rank differ in how many settings they join?

## Making angle and partial fold measurable

Each switch has a **direction**: independent switches point along the axes of a cube, at 90° to each other. A tied
switch built from others points along a combination of their axes, so the **angle** between it and an axis is a
definite number: a copy of switch 1 is at 0° to it; the product of two switches is at 45° to each; of three, at
54.7°; of four, at 60°. As more switches are combined the angle approaches 90°, which is no fold at all.

A fold is **complete** when two settings give the same sequences. It is **partial** when the sequences differ but
many primes cannot tell the two settings apart. The "distance" left in a partial fold is then how deep a prime must
be (its layer k) before it can separate them.

## Part 1. Complete folds at different angles

Six base factors plus one tied switch (seven switches, 64 groups), in five versions:

| version | tied switch | angle to switch 1 | predicted pairs of joined groups | predicted share of groups with a partner |
|---|---|---|---|---|
| copy | switch 1 again | 0° | 16 | 1/2 |
| product of two | 1 × 2 | 45° | 8 | 1/4 |
| quotient | 1 ÷ 2 | 45° | 8 | 1/4 |
| product of three | 1 × 2 × 3 | 54.7° | 4 | 1/8 |
| product of four | 1 × 2 × 3 × 4 | 60° | 2 | 1/16 |

| | Prediction |
|---|---|
| K1 | The number of joined pairs, from the exact starting numbers, is as in the table: the share of groups with a partner is 2^(−1/cos²θ), θ the angle. |
| K2 | All five versions lose exactly one independent direction: the covering primes' words have rank 6. So folds of the same rank do differ in how much they join (Rowan's question), by a factor of eight between the copy and the product of four. |
| K3 | The pairs the covering primes cannot separate (same answer, or members 1 and 2 exchanged, for every covering prime below 300,000) are exactly the pairs joined by the starting numbers, with the same twists. |

## Part 2. Folds that are not complete

Three base factors plus one tied switch (four switches, 8 groups), in three versions: the tied switch is
(switch 1)⁻¹ × switch 2 (complete), (switch 1)² × switch 2, and (switch 1)⁸ × switch 2. Modulo 3 the exponents −1, 2
and 8 are the same; modulo 9, −1 and 8 are the same and 2 is not. All three should look the same to covering primes.
The pair in question is the two groups with switches 1, 2, 4 set to (+, −, +) and switch 3 either way.

| | Prediction |
|---|---|
| S1 | Starting numbers: the complete version joins exactly that pair; the other two join nothing. |
| S2 | No covering prime below 2,000,000 separates the pair, in any of the three versions (answers always related by the twist). |
| S3 | In the "squared" version the pair is separated by primes that do not cover: at least five such primes below 2,000,000, every one at layer 2 or deeper (φ a ninth power). In the complete version no prime separates the pair. |
| S4 | In the "eighth power" version no prime at layer 2 or shallower separates the pair; any that does is at layer 3 or deeper. (I expect very few or none below 2,000,000: such primes are about 25 times rarer.) |

So the partial folds have a measurable depth: 1 for the squared version, 2 for the eighth-power version, and
"never" for the complete one.

## Instrument

Answers from discrete logarithms by the divisibility criterion (checked in `members/best.py`). V0: it must agree
with the recurrence itself for every split prime below 10,000 in all eight versions.

Not predicted (reported as a look): ordinary straight-line distances between corners in the folded picture.
