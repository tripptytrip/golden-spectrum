# When can one observation settle the question?

[Study 242](README.md) · Mathematical note · 30 December 2026

One observation means one reliable yes-or-no answer at a chosen offset from the first prime of **one hidden record**. The observer knows the separation and the coarse readings. The identity of the record is hidden. Asking for a count across the gap would be a different experiment.

## Two specified records

The [Study 241 examples](../prime-selection/evidence/challenge.json) have separation 42 and the same 48 divisibility readings. Six interior offsets survive the coarse test.

| First prime of the possible record | +4 | +10 | +22 | +24 | +30 | +34 |
|---|---|---|---|---|---|---|
| 349,518,276,529 | No | No | No | No | No | No |
| 349,095,574,249 | Yes | Yes | No | No | Yes | No |

If these are the only two possibilities and their predictions are known, **ask at +4, +10 or +30**. Either reply identifies the record. The remaining locations give the same answer under both possibilities. With equal prior probabilities, a uniformly random choice among the six separates the records half the time. Optimal decoding then gives average accuracy 3/4, including guesses when the answers coincide.

This table gives the answer key. A learner choosing a location from the coarse readings alone must commit before seeing the table. Its success at landing on a separating position is distinct from knowing how to interpret both replies.

## A broader alternative

Suppose H₀ says the primes are consecutive. H₁ says at least one of the m surviving interior locations contains a prime. Write qⱼ for the chance of a prime at location j under H₁, conditional on all the visible information. A yes refutes H₀. A no leaves both explanations possible whenever qⱼ < 1.

With **equal priors**, the best decision after a yes is H₁ and after a no is H₀. These decisions are correct on all H₀ cases and a fraction qⱼ of H₁ cases. Hence

    accuracy = (1 + qⱼ) / 2
    gain over guessing = qⱼ / 2
    probability of H₁ after a no = (1 − qⱼ) / (2 − qⱼ).

For a reward of one per correct answer and zero otherwise, the check is worth buying when its cost is below qⱼ / 2. Picking the largest qⱼ maximises accuracy at equal cost. Proving the answer from either reply requires the rival to predict a prime there with certainty.

**Sharp limit without a model of the rival.** Allow any nonempty subset of the m positions, including every singleton. Suppose the rival chooses its subset before seeing our random draw. If we check j with probability wⱼ, the rival can place its sole prime at the least likely location. Detection is then at most min wⱼ ≤ 1/m. Uniform choice achieves at least 1/m against every nonempty subset. For m = 6 this guarantees detection in one sixth of rival cases, or 7/12 accuracy with equal priors. A fixed location has zero worst-case detection when m > 1. These bounds concern the allowed subsets. Arithmetic or verified records may restrict them further.

If m = 0 the coarse readings already prove adjacency. If m = 1 a single check decides it. For m > 1 the all-negative path requires all m checks to prove adjacency against the unrestricted alternative. Any unchecked position could still hold the lone prime.

## A rival catalogue

In the example group nine records share the readings. Two are consecutive. Let cⱼ be the number of the nine with an interior prime at j. A uniform draw from the seven nonconsecutive records has detection probability cⱼ/7.

Under [shuffled retention](../prime-selection/limits.md), a rival curator instead keeps two of the nine uniformly, then we inspect one uniformly chosen retained record. Each original record has probability (2/9) × (1/2) = 1/9 of being inspected. Detection against this curator is **cⱼ/9**, at most 7/9 even if one offset catches every nonconsecutive record. Knowing only how many records are consecutive does not identify which cⱼ is largest. A positive reply disproves strict retention. A negative reply can occur under either curator.
