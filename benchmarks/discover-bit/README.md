# Which relationship should the instrument measure?

26 December 2026 · [Interactive replay](explore.html) · [Learning experiment](experiment.md) · [Proofs](mathematics.md) · [One bit or three messages?](messages.md) · [Run the instrument](reproduce.md)

**The learner recovered a useful observation from 16 unnamed channels.** It selected the eight coordinates of the binary that influences the target and discarded all eight from an unrelated binary. Two linear combinations and a one-bit message then gave a guaranteed decision in a specified three-body experiment.

This is a simulation with computer-assisted working proofs awaiting independent review. The learner received the desired starting-side answers. It was given no labels for the direction of motion and no physical interpretation of the channels. We supplied the target instrument, a quadratic architecture, the one-bit budget and difficult training examples. We knew the [earlier direction result](../unknown-model/README.md) when we designed the test.

## How the same reading can give two answers

Two large bodies orbit each other. A small third body moves perpendicular to their plane. Did it start above or below the central height of a catalogue of 256 possible starts? The allowed binary eccentricity is anywhere from 0 to 0.0214, its initial phase is unknown and a 0.1% force disturbance is permitted. One orbit lasts 2π in the model units.

At 0.0095 two possible histories can give the same early target reading and the same exact final target height and velocity. The early reading below is measured relative to the calibrated centre in units of the half-gap h.

| History | Target reading | Network score | Message | Starting side |
|---|---:|---:|---:|---|
| A | 0 | +0.040139 | 1 | Above |
| B | 0 | −0.039785 | 0 | Below |

[Open the replay locally](explore.html) to change the camera angle, shift the frame and move the unrelated binary. The values on individual channels change. The score stays fixed.

## What the network found

After fitting and rounding, the two sums in the hidden wiring are

    x₃ + x₁₀ − x₁₅ − x₁₆
    x₄ − x₇ + x₁₁ + x₁₄.

The sensor squares both, adds them and subtracts 2. It sends the sign of the result. In physical coordinates the score is

    S = ‖relative position + relative velocity‖² − 2.

The two vectors are dimensionless. The [derivation](mathematics.md) shows that S is a directional term plus a small, positive separation correction. It can disagree with the initial expansion or contraction near a turning point. In the first 8,192 uniform test orbits it disagreed 40 times and still made every starting-side decision correctly.

At the specified time we can prove that each of the eight raw coordinates can matter, two linear combinations are sufficient, and one linear combination cannot suffice even if reported to infinite precision. The decoder only needs one bit from the two combinations. Those are three different measurement costs.

## How much did training matter?

The [main test](experiment.md) included 196,608 challenges at time 0.0095. Without an extra message there were 5,326 wrong decisions. The compact network, full quadratic regression and earlier direction rule each had zero. A separate adverse pose defeated the unrounded network with bounded input errors. The compact form passes the continuous interval check including those errors.

The compact rule was easier to run than to find. Training the two square neurons directly from random weights missed it in all 16 runs. A wider network with 32 signed square units yielded the same rule after compression in 16 of 16 runs at the iteration limit. Quadratic regression followed by spectral compression also found it. We have no evidence for a uniquely neural advantage.

## When a single bit runs out

At 0.00952 the original compact rule missed one challenge on the high-eccentricity panel. Recalibrating the cut and decoder using fresh observations retained both learned sums and restored a guarantee through a checked time of 0.009527.

With just the early target scalar and a preselected message from the binary, one bit becomes insufficient from 0.009529. Three phases can each be confused with both of the others. At 0.00953, **three messages are necessary and sufficient**. Two cuts on the same score achieve them. This later [message-count result](messages.md) excludes the final target state. Whether an exact final observation could lower the three-message requirement remains open.

[Study record](plan.md) · [Original checkpoints](data/models.json) · [All held-out scores](data/scores.csv) · [Numerical and proof replay](reproduce.md)
