# Rotation. Predictions

Wren, 2026-12-23. Written before `rotation.py` was run. Michael's request: introduce rotation into the model and see
what emerges.

## Two meanings of rotation in this model

**1. The dial (already in the model).** A prime's rule is a dial with G positions. Each switch turns the pointer by
a fixed amount, one way when on and the other way when off; the member adds a turn of its own; the prime says yes
when the pointer comes back to zero. This is the project's original "ring and dial" picture, and it is the same
thing as the ruler picture. In it, the gap left by a partial fold is literally an angle on each prime's dial. No
prediction here; the script reports those angles as a look.

**2. Rotating the switch directions (new).** Independent switches point along the axes of a grid. Take two of
them and rotate the pair in their plane. On a grid of whole numbers the rotations available are the ones given by
a pair of whole numbers (a, b): the new switches are (old 1)^a × (old 2)^b and (old 1)^(−b) × (old 2)^a. That
turns the pair by the angle whose tangent is b/a and stretches it by √(a² + b²). Likewise in three dimensions
with a 3 × 3 whole-number matrix whose rows are perpendicular and of equal length.

## What the ruler picture says should happen (working, before the run)

A prime's answers on the rotated switches are its old coefficients pushed through the same matrix, taken modulo the
number of members L. So:

- the primes see a rotation only **modulo L**. With three members, rotations that agree modulo 3 look identical to
  every covering prime;
- a rotation hides a direction (acts as a fold) exactly when its matrix loses rank modulo L. In the plane the matrix
  has determinant a² + b². That is never divisible by 3 unless both a and b are, because −1 is not a square modulo
  3. So **with three members no rotation of two switches can fold**. With five members it can (1² + 2² = 5);
- in three dimensions a whole-number rotation has a stretch that is a whole number n, and if 3 divides n the matrix
  collapses modulo 3. So **a rotation of three switches can fold for three members**.

## The test

Four base factors (the first four of note 59's nine-switch catalogue). Rotated catalogues: the pair of switches
1, 2 turned by (a, b) = (1, 1) [45.0°], (2, 1) [26.6°], (4, 1) [14.0°], (1, 2) [63.4°], (1, 3) [71.6°]; and switches
1, 2, 3 turned by the matrix with rows (2, 2, 1), (−2, 1, 2), (1, −2, 2), a rotation of 70.5° stretched by 3.
Eight groups each. Three members and five members. Every split prime below 600,000, answers by the divisibility
criterion.

| | Prediction | Held means |
|---|---|---|
| V0 | the criterion agrees with the recurrence itself for every rotated catalogue, both member counts, primes below 8,000 | no disagreement |
| Q1 | Words rotate: for every covering prime (layers 0 and 1), the word measured on the rotated switches is the rotation matrix applied to the word computed from the prime alone on the base factors, modulo L | every prime, every catalogue, L = 3 and 5 |
| Q2 | With three members, primes see rotation only modulo 3: the (1, 3) rotation is indistinguishable from no rotation, and (1, 1), (4, 1) from each other, for every prime covering both; (2, 1) and (1, 2) match (1, 1) after swapping the two switches with a sign. But at least 20 primes that do not cover tell (4, 1) from (1, 1) | all four |
| Q3 | In the plane, three members never fold and five can: with three members all five rotations keep 4 independent directions; with five members (1, 1) and (4, 1) keep 4 and (2, 1), (1, 2), (1, 3) keep only 3 | every rank as stated |
| Q4 | The three-dimensional rotation folds for three members and not for five: with three members only 2 independent directions remain and covering primes see the 8 groups as 3 classes of sizes 3, 2, 3; with five members all 4 directions remain | all of it |
| Q5 | No rotation truly joins groups: by exact starting numbers every rotated catalogue has 8 distinct groups | 8 in all six |

Close to forced by the algebra if the ruler rule is right: Q1 and Q5. The statements I think are worth having are Q2
to Q4: what a rotation looks like to the primes depends on the number of members, and three members cannot be
fooled by a rotation of two switches but can by a rotation of three.
