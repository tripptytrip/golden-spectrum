# Folding: a first, small check. Results

Wren, 2026-12-23. Predictions and script were committed before the run (commit c9f56cb).
**5 of 6 parts held; one failed** (C3), and the failure taught something about what a fold does.

(Correction, 2026-12-23: this line first read "6 of 7". The table below has six parts, five of which held.)

## What "fold" means here

A switch setting is a corner of a cube with one axis per factor. A *fold* is any rule that makes two different
corners the same thing to the primes. A *shortcut* is then measurable: the number of switch flips between two
groups after folding, against before.

## Results (nine factors of note 59's nine-switch catalogue; sequences from the recurrence itself)

| | Prediction | Outcome |
|---|---|---|
| A | The model is already folded once (a setting and its complete reversal are one group), and that fold takes the greatest distance from 9 flips to 4 | **held**: 512 settings, 256 groups, greatest distance 9 unfolded and 4 folded |
| B | No other fold is hidden in the catalogue | **held**: 322 primes below 200,000 with a non-zero full word; rank 9; no two groups answered alike |
| C1 | With a tenth switch equal to the product of the first two factors, 512 groups become 448, in 64 pairs with the same starting numbers | **held**: 448 distinct, 64 pairs |
| C2 | For every prime giving one member in all 512 groups, the tenth coefficient is the sum of the first two | **held**: 124 of 124 primes below 9,000 |
| C3 | The two settings of each pair get the same answer from every such prime | **FAILED** |
| C4 | The answers of those primes have rank 9, not 10 | **held**: rank 9 |

## Why C3 failed (look after scoring, `look_twist.py`)

The two settings of a pair do not have equal starting numbers. They have *conjugate* ones (64 of 64). By the
model's own rule a conjugate start is the same group with members 1 and 2 exchanged. And that is what the primes
do: in 7,936 of 7,936 comparisons the two answers are either both member 0 or members 1 and 2 swapped.

So the fold is real, but it glues the two corners together **with a twist**. Passing through it exchanges members
1 and 2. I predicted a plain identification and was wrong.

## How much of a shortcut?

- The two settings joined by the designed fold agree on switches 1, 2 and 10 and differ on all seven others. In
  the once-folded cube that is a distance of three flips, so the fold does join corners that were apart.
- Over the whole ten-switch structure the effect is modest: 448 groups in place of 512; greatest distance 5 in both;
  mean distance 3.57 in place of 3.78.

## Facts and assumptions

- **Fact.** The table. Folds exist in the model in the sense defined: one is built in; none other is present in
  this catalogue; one can be added by making a switch depend on others, and it then behaves exactly as the
  algebra says, twist included.
- **Fact.** A designed fold lowers the number of independent directions: ten switches, nine dimensions.
- **Assumption, not tested.** That folds are *useful*: that they let hidden structure be recovered from fewer
  primes, or let a given depth be reached with fewer switches, or connect parts of the structure in a way that
  reveals something new.
- **Assumption, not tested.** That other kinds of fold behave the same way: several dependent switches at once,
  folds that only primes at the first layer cannot see ("soft" folds), or a change in the number of members.

## The problem type

A fold is a relation among the factors, and a set of folds is a lattice of such relations. Folding the cube by
that lattice is the same as viewing the cube from a direction in which some corners line up: a shadow of a
cube in fewer dimensions, in which coincident corners are the wormholes. So the question "which folds give the best
shortcuts" is a question about lattices and their quotients, the same kind of object (whole-number linear algebra,
Smith forms) the project already works with, and close to the design of error-correcting codes.

## Limits

One catalogue, one designed fold of one kind, primes below 9,000 for the recurrence checks. Parts C1, C2 and C4
are close to forced by algebra; they show the machinery sees a fold, not that folds matter.
