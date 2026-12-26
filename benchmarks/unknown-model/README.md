# One bit from the binary

26 December 2026 · [Interactive replay](explore.html) · [Three-body proof](binary.md) · [Exact endpoints](endpoint.md) · [Unknown force laws](theorem.md) · [When to decline](refusal.md) · [Experiments](experiment.md) · [Reproduce](reproduce.md)

**We can predict the loss of a guaranteed decision even when the physical model is uncertain.** In one idealised three-body experiment, a target can start above or below its reference height and give the same noisy early reading and exactly the same final state. One bit from the two larger bodies restores the decision. Were they moving apart or together at the start?

These are AI-assisted working proofs, including a computer-assisted existence argument, awaiting independent review. The experiments are simulated. The bounds depend on the stated model families, error limits and available measurements.

## How long can a single target reading wait?

Two massive bodies orbit each other. A small body moves along the perpendicular axis through their centre. It starts at one of 256 points on a tiny ring of possible heights and velocities. We know the centre approximately. We want to tell which side of the actual central height the target started on. One orbit lasts 2π model time units.

The [earlier study](../latest-reading/README.md) assumed a circular binary and known centre. Here the eccentricity can be anywhere from 0 to 0.0214, the starting phase can be anything, and the target force can differ by 0.1% at each instant. We have an independent calibration of the starting centre to within h/20. The early target error is h/4, where h is half the smallest starting height gap. No separate reference flight constrains the phase.

| Time | What can be guaranteed |
|---:|---|
| 0.0093996 | One combination of height and velocity suffices for every allowed start, phase and disturbance. |
| 0.0094000 and later | Even a full early state with the same error radius and an exact final target state can agree for opposite starts. |
| 0.0094, 0.0095 and 0.00952 | One target projection works again with a bit reporting the initial direction of change of the binary separation. |

The first two times enclose the deadline within 0.0000004 model time units. The last row gives three verified schedules with different clock and rate tolerances. The optimal deadline with the bit is open. At each of those times zero additional bits fail and one is sufficient. This counts information supplied to the decision rule. A rate sensor could need more than one raw sample.

[Try the replay](explore.html) locally. Keep the target number fixed and switch the binary direction. At 0.0094, the reading 0.3535494856836552 in the example indicates an **above** start with an expanding binary and a **below** start with a contracting one. The two thresholds differ by just 0.024 h. A measurement from elsewhere in the system changes what the target number means.

## Does this require a known equation?

The key observation is that height minus half the elapsed time times velocity cancels any constant background acceleration. What remains depends on how the acceleration changes during the flight. The [three-body proof](binary.md) bounds that change directly for the unknown orbit. A [separate proof](endpoint.md) shows that permitted later corrections can make the final states exactly identical.

In a second experiment we leave the force function itself unknown. We permit either a limit on how fast its value changes along the path or a fixed function of height with bounded slope. We change the disturbance model to a bounded **additive** acceleration error. These are different assumptions from the eccentric binary.

* With centre error h/4 the [unknown-law deadline](theorem.md) is about 0.00757067206. Calibrating just the centre to h/20 extends the guaranteed time by over 25.7%, to 0.00951939. Even learning the entire background law can buy less time if the centre remains uncertain. [Calibration comparison](calibration.md)
* At 0.0094 a [refusal rule](refusal.md) can always decide under the ordinary bounds and avoid wrong answers within a wider family by declining borderline readings. There is also a limit to this safeguard. Some ordinary and unexpected flights have identical evidence and opposite answers.

## What was checked?

The [numerical work](experiment.md) includes 294,912 gravitational tests across 2,048 new binaries, 138 explicit pairs for the broader models and a separate test of the refusal rule. The refusal test removed all 91 wrong decisions in the specified wider class by declining 198 of 101,376 readings. Six errors survived on faster fields outside the promise. The uniform statements come from the arguments and interval checks.

[Run the calculators or replay the work](reproduce.md) · [Study record and exploratory choices](plan.md)

A natural next question is how to find the most useful bit automatically. For example, allow the investigator to choose between the sign of separation change, a coarse separation estimate or a second target reading. Require a proposed measurement to separate all consequential pairs in the stated family, including any new ones its selection may have missed.
