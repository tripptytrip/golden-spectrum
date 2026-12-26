# When gravity changes the order we see

26 December 2026 · [Derivations](mathematics.md) · [Try the predictor](reproduce.md) · [Results](data/summary.json) · [Study decisions](plan.md)

**A ring can bend so far that a complete set of observations tells a convincing story in the wrong order.** In one three-body simulation, 512 starts gave a complete reconstruction. So did 1,024. At 2,048 the extra states exposed an inconsistency. The actual trajectories stayed distinct throughout.

Our longer-term goal is a tool that finds relationships, checks which survive distortion, measures their value for a decision and requests the least extra evidence that can change that decision. Here we test those jobs separately. The measurements are simulated. We reuse the [earlier reader](../hidden-directions/README.md) and supply the physical equations to the predictor.

![The original ring and its bent image at centre 183, with outcomes at three sampling resolutions](sampling.svg)

## What the observer can see

Two equal masses orbit one another. A third body of negligible mass moves along a line through their centre, perpendicular to the orbit. We vary its initial height and velocity around a small circle. At a later time we know each trial's height and velocity. Imagine losing the labels that give their starting order.

The reader finds every straight line division that puts half the measured points on each side. If these divisions fit a circle it builds successive layers of yes-or-no questions, down to alternating points. A complete 512-state hierarchy has 511 questions. An **original** order agrees up to rotation and reversal. A **wrong complete** order supplies every question in a different arrangement. An **incomplete** view fails the circle test.

## Where the growing arc comes from

Any invertible linear stretch preserves every line division. Even a very thin ellipse works. Gravity also bends the ring. We derived an [exact expression for the local bending](mathematics.md) from the variation of gravitational acceleration along one central trajectory. It weights the amplified height response three times. Contributions at different times can cancel.

When one direction dominates that bending, a simplified model slides points up by an amount proportional to the square of their horizontal position. Both sides of the ring then follow a similar parabola. There are two distinct thresholds in this model.

* The original order fails near a dimensionless bend of two.
* At a larger bend, depending on sample count and alignment, the cuts give the order of horizontal position. Beginning at one extreme, the next point comes from one side of the original circle, then the other. The visited points grow as a single arc. The [earlier theorem](../one-survivor/proof.md) then gives exactly one question at its original depth.

Intermediate bends allow several outcomes. All 240 wrong complete orders on the new 512-state sample met the earlier arc and step conditions. Only 30 had this perfect alternating form. The model explains one route to arc growth. We still need an explanation for the less regular orders.

## Predicting the loss of order

The full quadratic approximation gives a score ρ using the centre trajectory, its tangent and the sampling grid. Below one it predicts the original order. Above one it predicts disruption. The boundary is exact for the quadratic map, subject to ties. For the physical flow this is a forecast.

| Test | Earlier 3,840 views | New 1,536 views |
|---|---:|---:|
| Original or disrupted, quadratic model | 3,836 | 1,536 |
| All three categories, quadratic model | 3,559 | 1,345 |
| All three categories, one-direction model | 3,649 | 1,433 |
| Exact changed cycle, one-direction model | 174 of 473 | 42 of 240 |

These are counts of correct predictions. We specified both maps ahead of the new sample. We derived the shortcut for ρ afterwards and checked that it reproduced the quadratic map's binary answer. The one-direction model flagged 297 new views as wrong complete. Of those, 218 were wrong complete and 79 were incomplete.

Sampling matters even with the same physics. From 128 to 512 starts, 152 wrong complete views became incomplete and six changed in the other direction. The same 485 were original throughout. With a wider range of starting conditions the one-direction model got only 420 of 768 categories right. Always guessing incomplete would score 597.

**Four complete reconstructions in that harder sample shared no question at any depth.** Following the original neighbours crossed every gap of the inferred circle, removing the opening used by our proof. Every proposed half changed sides at least six times around the true circle. A real half changes twice. An independent solver reproduced all four failures. At 512 starts all four views were incomplete.

## What two observations buy

**To predict a boundary**, estimate the fastest stretching direction, then compare two opposite trajectories nearest the perpendicular direction. Their difference cancels even-order bending. Among wrong complete views the tangent alone found the surviving half in 469 of 473 earlier cases and 237 of 240 new ones. Two trajectories raised those to 473 and 239. One trajectory compared with the centre managed only 283 and 153. The remaining new miss was one position out and repeated with a second solver. These scores assume we already know which views are wrong complete.

**To reject a proposed half**, first use measured distances to select it from the anonymous rows. Ask which rows came from the two opposite starts above. If they sit on the same side, reject the proposal. With no prior correspondence, [two identities are the minimum for a possible refutation](mathematics.md). Correct separation leaves the other rows unverified.

On a separate 1,536-view test the reader made 355 proposals. This check rejected all six invalid ones and kept 349 valid ones. A fixed height pair caught four of the six. The remaining 1,181 views were incomplete and supplied no proposal. Six failures give limited evidence about future detection rates.

## Would the surviving question help a forecast?

We used one bit per state to predict height and velocity at twice the observation time. On 81 new wrong complete views with later outcomes, the surviving half removed **50.92%** of withheld squared error relative to predicting the calibration mean. A median split along the cloud's widest direction removed **51.99%**. Across all 1,152 new forecast settings that simple split removed 74.79%. Choosing between the two splits on calibration outcomes gave 74.83%.

The surviving half answers a question about origin. For this forecasting task a simpler measurement was competitive. A useful next test is whether the tool can anticipate when acquiring a reference will change a specific physical decision, with the cost of that reference included.

[Replay and data guide](reproduce.md) · [Five exceptions](crosscheck.py) · [Comparison by physical setting](data/predictions.csv) · [Two-identity checks](data/anchors.csv) · [Forecast scores](data/value.csv)
