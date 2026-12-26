# Can a network find the questions without seeing the circle?

26 December 2026 · A three-body experiment following [Which way, or how far?](../three-body-directions/README.md)

**A small network learned to ask whether two answers agree.** Combined with a search through balanced straight-line cuts and a test for new information, this recovered all 511 questions in all nine layers from every one of 576 shuffled early snapshots. The system received no starting positions, order, layer labels or doubling rule.

The surprising result came later. **Two snapshots agreed on all 511 questions, yet only one matched the starting catalogue at the same layer.** The [follow-up proof](../one-survivor/README.md) explains why. In this example nine other groupings reappeared at different layers.

[Proofs and limits](mathematics.md) · [Original plan](plan.md) · [Training revision](revision.md) · [Additional tests](followup.md) · [Results](data/summary.json) · [Replay](study.py)

## One case to see the distinction

Start a small body near height zero with speed 1.20 in the Sitnikov problem, with the two stars furthest apart and orbital eccentricity 0.35. Change its initial height and velocity by errors on a ring of radius 0.00001. Give each of 512 evenly spaced trials an identity. Trial 0 starts slightly higher and trial 256 slightly lower, both at unchanged speed.

In the true order, every question which divides the trials into consecutive halves must separate these opposite starts. At one and two orbital periods the reader gets that right. At four and eight periods it places these two trials just five steps apart. For both of those later snapshots, 510 of the 512 inferred neighbour connections are wrong.

![Centre 183. All 256 first questions separate two opposite starts at one and two periods. Five do at four and eight periods.](opposites.svg)

The [full inferred cycle](data/summary.json) is in `wrong_agreement`. The trial numbers in the diagram were restored for scoring. Discovery saw shuffled pairs of observations.

## What the network learned

1. **We supplied a way to ask the first questions.** In each cloud of 512 measured pairs, take every straight-line division into 256 and 256. Count a partition once even if yes and no swap. For a second test we bypassed this step and gave the reader only a shuffled, independently complemented bank of binary questions.
2. **The network learned a local operation.** A shared two-input network with 16 hidden units and 65 parameters trained on random binary data alone. Its objective rewards output that a linear fit to the existing answers and a constant cannot explain. We supplied neither target answers nor orbital examples.
3. **We supplied a test for keeping an answer.** Apply the frozen response to pairs of questions. A new question must split the trials equally and disagree on exactly half the trials with each previous question. Add all distinct successes together. Repeat until none qualify. The reader never tests for a particular depth or number of questions.

The initial version used a bounded output during training. Only 6 of 20 runs recovered the hierarchy on the anonymous binary test. The specified first run, seed 1601, learned AND and stopped at layer one in every early view. We [changed the objective](revision.md) before testing the physics. Training a real output on the unexplained fraction of its mean square, then taking its sign, succeeded on 20 of 20 repeated seeds and 20 of 20 fresh seeds. None of those untrained networks passed. We used the first fresh seed, 2601, throughout.

**The design strongly constrains the result.** Among all 16 binary functions of two answers, only “same” and “different” pass the full test. They describe the same partition. A hand-written comparison does just as well. We [prove why](mathematics.md) and why the layers then contain 256, 128, 64, 32, 16, 8, 4, 2 and 1 questions. The learned component is the local comparison. The system as a whole recovers the hierarchy.

## Which snapshots preserve the starting order?

A snapshot consists of a complete ensemble taken at one time. The reader gets height and velocity for Sitnikov, or a two-dimensional relative position for the equal-mass figure eight. We shuffled the states and the cases, exchanged channels and changed their signs, scales and origins. The comparison key stayed with the evaluator. A result counts as **exact** only if every partition in every layer matches the original states, allowing only question order and yes/no reversal. A **complete copy** matches after also allowing state names to change. The last column is a separate baseline that sorts the two coordinates around their centroid and assumes a cycle.

| Single snapshot | Views | Complete copies | Exact | Wrong complete copies | Exact by polar sorting |
|---|---:|---:|---:|---:|---:|
| Sitnikov at ⅛ period | 576 | 576 | 576 | 0 | 576 |
| Sitnikov at 1, 2, 4 or 8 periods | 2,304 | 1,178 | 938 | 240 | 1,008 |
| New Sitnikov centres, same four deadlines | 1,536 | 711 | 478 | 233 | 506 |
| Figure eight at ¼, ½ or 1 period | 216 | 179 | 179 | 0 | 181 |
| Early height and speed paired at random | 576 | 0 | 0 | 0 | 0 |

Polar sorting was at least as successful on every group. There is no evidence here that a neural approach outperforms direct geometry. The original 192 Sitnikov settings include duplicated circular cases at the two binary phases. The three radii and four times are related views, so the counts are descriptive.

On the original settings, these are the exact reconstructions out of 192 at each radius and time.

| Initial radius | ⅛ period | 1 period | 2 periods | 4 periods | 8 periods |
|---|---:|---:|---:|---:|---:|
| 0.00001 | 192 | 192 | 187 | 171 | 103 |
| 0.002 | 192 | 141 | 67 | 22 | 2 |
| 0.02 | 192 | 42 | 11 | 0 | 0 |

## Why a perfect-looking answer can be wrong

The [minimum-cut argument](mathematics.md) shows that 512 planar points in general position have at least 256 balanced straight-line cuts. **Equality alone forces some cyclic order.** The later layers follow automatically. Two states are neighbours precisely when they disagree on one first question. The binary table determines that cycle up to shift and reversal. It cannot certify that the cycle preserves the physical starting order. Even points on an open parabola give all 511 questions.

Every one of the 240 wrong complete copies in the original sample and 233 in the fresh sample shared exactly **one question at its original depth** with the correct catalogue. The [follow-up study](../one-survivor/proof.md) proves this from a property of the recorded orders. Allowing matches across layers gives between one and ten. We tried three checks.

* **Another snapshot.** Across 1,728 pairs of neighbouring deadlines on the original settings, both hierarchies were complete 627 times. They agreed on the same state identities 562 times. Of those, 561 were correct and one was the example above. All other pairs were rejected.
* **The observed polar order.** Requiring this to agree with the cycle still admitted 118 of the 240 wrong copies, then 66 of 233 in the fresh sample.
* **Two identified starting states.** Identify the trials at height offsets +r and −r with unchanged velocity. Reject a complete copy if any first question puts them together. This eliminated all 240 wrong copies in the original set. We chose the check after seeing those results, then [fixed it before drawing 128 new centres](followup.md) with varying initial height, speed, binary phase and eccentricity. It kept all 478 correct copies and rejected all 233 wrong copies. The remaining 825 views did not supply a complete copy.

The last check requires extra information. It can reject a proposed order without repairing it. Other opposite pairs sometimes passed in incorrect cases. A [counterexample](mathematics.md) shows why even the fixed pair cannot guarantee correctness in general.

## What did the extra layers buy for forecasting?

Freeze the hierarchy from each early cloud. Reveal later height and speed for 64 randomly chosen, matched trials. Choose a question from its reduction of calibration squared error and predict each answer group's mean. Test on the remaining 448 trials. Average the percentage reduction relative to predicting the calibration mean over all 2,304 comparisons. Tied calibration choices receive equal weight in scoring.

| Available question | Mean reduction in withheld squared error |
|---|---:|
| Uniformly random first question, averaged exactly | 37.65% |
| Best first question on calibration trials | 76.91% |
| Best from direction and magnitude | 77.20% |
| Best from all nine layers | 77.22% |

The full search chose a deeper question 32 times, helping 23 times and hurting nine. Just three choices went beyond the first two layers. Their incremental effect was positive twice and negative once. The [earlier selected example](../three-body-directions/README.md) at centre 184 went from −7.57% to 75.92% on withheld trials. Excluding all settings at that centre, the average gain over the first layer was still 0.245 percentage points. Across ten calibration splits the full search beat the first layer on average every time. Its gain over two layers changed sign. The splits reuse the same physical simulations.

All forecasts matched those obtained from the known catalogue on the same trials. This is a finite, fully sampled experiment. We needed the early measurements of **all 512 states**, the identities linking those trials to later observations and the 64 calibration outcomes. We did not learn a policy for a single unfamiliar trajectory or diagnose chaos.

## Missing and damaged answers

With a complete anonymous binary bank, the method recovered the expected levels on 15 sizes from 6 to 1,024, including 96 where it stops after 48, 24, 12, 6 and 3 questions. Removing a single first question from the 512-state bank left 502 correct questions. Independent random balanced columns produced no new questions in the control.

A single flipped cell stopped the uncorrected reader immediately. A separate [exact repair argument](mathematics.md) applies if we know the original first bank was complete and exactly one answer changed. We tested all 131,072 cells. There were **130,048 unique repairs** and **1,024 with exactly two possibilities**. In every ambiguous case the two repairs exchange the names of two states. The general uniquely repairable fraction is 1 − 4/N for N divisible by four and at least eight.

[How to reproduce the experiment and read the data](reproduce.md) · [Original views](data/views.csv) · [New views](data/fresh.csv) · [Forecasts](data/prediction.csv)
