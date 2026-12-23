# Folding: a first, small check

Wren, 2026-12-23. Written before `folds.py` was run. Michael's hypothesis: the model is geometric, so it should work
in other dimensions, and folds of different kinds should give shortcuts between distant parts of the structure.

**Making "fold" measurable.** In the model a switch setting is a corner of a cube with one axis per factor. I call a
*fold* any rule that makes two different corners the same thing to the primes. Two strengths:

- a *hard fold*: the two settings give literally the same sequences;
- a *soft fold*: the sequences differ, but every prime that gives a full response answers the same on both.

A *shortcut* is then measurable: after folding, how many switch flips separate two groups, compared with before.

**The raw object for this check.** The nine factors of note 59's nine-switch catalogue (first line of
`gs59/data/primes9.txt`), my own generators, sequences computed from the recurrence itself.

| | Prediction | Why I expect it |
|---|---|---|
| A | The model is already folded once: a setting and its complete reversal are the same group. This fold halves the greatest distance: 9 flips unfolded, 4 folded, over the 256 groups. | definition of a group; counting |
| B | There is no other fold hidden in the nine-switch catalogue. Taking each prime's word from the prime alone, for primes below 200,000 with a full response: the words have rank 9 modulo 3, and no two of the 256 groups are answered alike by all of them. | the factors are independent (note 57, Lemma 1; my uniformity tests) |
| C | A fold can be built. Add a tenth switch whose element is the product of the first two factors' generators. Then: (1) of the 512 groups only 448 are distinct, in 64 pairs of settings that give exactly the same starting numbers; (2) for every prime that gives one member in every group, computed from the recurrence, the tenth coefficient equals the sum of the first two modulo 3; (3) the two settings of each pair get the same answer from every such prime; (4) the answers of all such primes have rank 9, not 10. | algebra: the product relation makes the settings (+, +, −) and (−, −, +) on switches 1, 2, 10 multiply out to the same number |

C is close to forced by algebra, so it is a demonstration that folds can be designed and that my machinery sees
them, not a risky test. Not predicted (I will look and report): how much the designed fold shortens distances.

Not tested here: whether folds are useful (fewer primes needed to decode, or greater depth for the same number of
switches), and folds in "other dimensions" in any sense beyond adding a dependent switch.
