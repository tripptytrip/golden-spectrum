# The last useful reading

26 December 2026 · [Interactive timing tool](explore.html) · [Instrument and bounds](finite.md) · [Exact equation](contact.md) · [General timing law](law.md) · [Experiments](experiment.md) · [Reproduce](reproduce.md)

**A single measurement can have a deadline.** In a specified three-body experiment we can calculate when to take it, which combination of height and velocity to read, and how accurate it must be. Two opposite starts can produce exactly the same later motion. Once that happens, waiting for better data at the end cannot recover the starting side.

These are working proofs awaiting independent review and tests on simulated trajectories. We assume a known catalogue of possible starts and a bound on the error in the force. No actual instrument data were used.

## A concrete answer

Two bodies move in a prescribed circle. A small third body moves along the axis through their centre. Its initial height and velocity form one of 256 pairs on a ring of radius 0.00001 centred at height 1/√8 and velocity zero. Did the body start **above or below that central height**? This experiment asks about the centre of the starts. Every start lies above the orbital plane.

Keep the final state after one binary orbit and the possibility of separate reference observations from the [previous study](../reference-mismatch/README.md). The target's acceleration can differ from nominal by up to 0.1% at each instant. The reference can remain nominal throughout. Set the extra reading's error allowance to one quarter of h, where h is half the minimum starting height gap between classes.

| Single earlier measurement | A time that works | Impossible from |
|---|---:|---:|
| Height alone | 0.006223005 | 0.006223009 |
| Optimised combination, same error allowance | **0.01149076** | **0.01149077** |
| Optimised combination, perfect accuracy | 0.01358479 | 0.01358480 |

One period is 2π in these units. Combining the two quantities buys **84.65% more time** at the stated precision. The first two bounds on the combined reading enclose a deadline at about 0.18288% of a period.

The [exact contact equations](contact.md) give a unique deadline. Solving them numerically gives approximately **0.01149076535**. The [independent bounds](finite.md) certify the interval in the table. At contact the two sets of possible readings touch. A reliable instrument must act before then.

## A schedule with room for clock error

Use the following settings in the dimensionless model. The schedule leaves a margin for timing error.

| Setting | Value |
|---|---|
| Observation time | 0.011 ± 0.0000001 |
| Velocity coefficient ℓ | 0.008747260331195893 |
| Single reading | (height − ℓ × velocity) / √(1 + ℓ²) |
| Maximum absolute error, rounded down | 0.00000003067884 |
| Compare the reading with | 0.35359485760059284 |

A larger reading means the body began above the central height. A smaller one means below. Equality is excluded by the model and the error budget. The [calculator](instrument.py) also supplies a setting at 0.01149076 with exact timing. Use the coefficient and threshold from the same schedule. A single projection is one scalar in this model. A physical instrument might require two sensor channels to form it.

[Open the offline tool](explore.html) to move the time and precision controls. The two converging paths show how even an exact reading can eventually fail.

## Why velocity buys time

An uncertain acceleration affects both height and velocity. Its effect on height grows with the time remaining after the disturbance. Subtracting a multiple of velocity changes which part of the earlier force history matters most. The best multiple balances the possible errors.

For this particular ring the two hardest force histories each reverse their correction once before the reading. Their switch times and the direction of the reading satisfy four equations. The proof checks them against every allowed history, including ones with more switches. At the deadline the two hardest starts can share the same noisy earlier state. The histories can then be made to meet exactly before the final observation. Even the full earlier state at the same Euclidean error radius cannot extend the deadline.

## What generalises?

In the [moving-centre limit](law.md) we obtain two timing laws. The useful window scales with a square root when the central acceleration is initially nonzero and with a cube root when the centre starts on the orbital plane with nonzero velocity. The leading combinations are height minus half the elapsed time times velocity, and height minus about 0.293 times the elapsed time times velocity, respectively. Those are limiting coefficients for a different scaling. They do not replace the finite instrument settings.

There is an important exception. A more precise extra instrument can sometimes be used arbitrarily close to the final observation. The general calculation first tests whether an earlier deadline applies.

On 64 fresh settings across 16 flights, the proposed projection separated both tested boundary pairs in every setting at 2% before the predicted contact. At 2% after it, opposite starts could produce overlapping early and final measurements in all 64 settings. The [numerical study](experiment.md) checks selected difficult pairs. Its local predictions carry no guarantee for every history.

The next question is how to choose a useful time when the observer has uncertainty about the central trajectory itself. A good test would let the instrument choose between an early reading that identifies the centre and one that protects the decision directly.
