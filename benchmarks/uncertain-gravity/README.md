# Two possible histories, one observation

26 December 2026 · [Interactive example](explore.html) · [Proof](theorem.md) · [Wider experiment](experiment.md) · [Run the tool](reproduce.md) · [Study record](plan.md)

**A perfect final observation can be insufficient when the force law is uncertain. One reference reading can restore the answer.** We prove both statements for a particular family of three-body experiments. In a wider numerical study we test how to choose the reference, when to rely on it and when to withhold a forecast.

The [previous study](../predicting-robustness/README.md) asked how far each observation could move before a particular division of the starting states was lost. All those simulations used the same gravity model. Here the observer knows the starting grid, the time and a nominal equation. The actual force can differ slightly. We keep the question fixed throughout each test.

## A decision that really needs one more reading

Two bodies travel in a circle around their common centre. A small third body moves along the perpendicular axis through that centre. Its starting height and velocity are one of 256 possibilities. **Did it start above or below the orbital plane?**

Consider two possibilities for what happened over one binary orbit. Under the first force law the body starts at label 63, just above the plane. Under the other it starts at label 64, just below. Each force differs from the nominal one by less than 0.028% in this example.

| What we observe | First possibility | Second possibility |
|---|---:|---:|
| Final height | −0.00004716603145 | −0.00004716603145 |
| Final velocity | 0.00007163269559 | 0.00007163269559 |
| Extra reading from known start 63, in units of nominal tolerance | −0.00014 | 1.99985 |
| Decision after calibration | Above | Below |

The first two rows agree exactly in the construction. The table rounds the numerical illustration. Any decision based only on that final state has to give the same answer in both situations. At least one answer would be wrong.

Now make a separate run from known start 63 under the **same unknown force law** as the target. At the same deadline read one particular linear combination of its height and velocity. Subtract about 0.934 times that reading from the equivalent target reading and restore the known initial offset. This cancels enough of the motion that the two trajectories have in common.

[Open the offline example](explore.html) in a browser. Move through the orbit, select **Take one reading**, then increase the measurement error to see when the two decisions become ambiguous.

### What is proved

For the circular case just described, one such extra scalar is sufficient for **every** allowed force correction and every start. Each measurement may independently have error up to a quarter of the nominal tolerance. The unknown fractional correction can vary in time. Its magnitude is at most 0.1% in the 256-label example, and its rate of change with height is bounded. The two possible histories establish necessity even if the target measurement is exact.

The [proof](theorem.md) controls the nonlinear equation directly. It covers every multiple of four from 256 onwards with the stated joint scaling of the force uncertainty and starting radius. The allowable force error then scales inversely with the number of labels. These are sufficient conditions. We have no sharp general threshold for other orbits. The proof is a working result awaiting independent review.

## How far does it travel?

We tried 1,536 fresh settings from 128 centres, with different eccentricities, starting rings and deadlines. Each setting used 256 or 512 possible starts. The proposed half was separable in 1,263 nominal settings. We required each instrument to tolerate independent error up to one quarter of that setting's nominal radius. The cases with no nominal gap count as withheld.

At 0.1% force uncertainty, the 11 models used for planning made a striking distinction. In **1,239** settings, each model individually had a separating line that met the required precision. Only **25** had a single oriented line that worked across them all. A change in the best line can look like lost information.

For each proposed rule we tested every label against the planned models, 12 unseen smooth variations and two deliberately difficult histories. The same history acts on the target and on its calibration run. A single bad label in one trial counts as a failed forecast. The second rule uses the equations to anticipate force errors that can change every quarter of an orbit.

| Force allowance | Planning method | Issued | Withheld | Passed every test | False assurances |
|---|---|---:|---:|---:|---:|
| 0.01% | Eleven possible models | 1,203 | 333 | 1,049 | 154 |
| 0.01% | Also account for changes over time | 1,155 | 381 | **1,155** | **0** |
| 0.1% | Eleven possible models | 1,030 | 506 | 576 | 454 |
| 0.1% | Also account for changes over time | 685 | 851 | **666** | **19** |

The two allowances reuse the same settings. Counts describe numerical tests, with several views per centre. A zero in this table gives no universal guarantee.

**What failed in the 19?** In each case the two classes still admitted an adequate line under each tested law. Our rule placed it incorrectly in at least one trial. In two cases even noiseless readings could defeat the rule. An independent integration confirmed the limiting trial in all 19. Faster periodic variation and a different dependence on height exposed failures that a collection of simpler force laws missed.

Of the 666 successful decisions at 0.1%, 649 used an extra projected reading. For 646 of those 649 the tested states already ruled out any single fixed oriented line with the requested tolerance. This lower bound concerns straight lines. The circular proof makes a stronger statement about every decision rule on the target state.

### The original surviving relationships

The earlier [arc conditions](../one-survivor/proof.md) held in 332 nominal reconstructions with the wrong complete order. The ten-start proposal identified 331 of their original halves. It withheld the other case, where the nominated division had zero nominal margin. With the additional time check, at 0.01% the tool issued 269 decisions in this subset and all passed. At 0.1% it issued 108 and 107 passed. These outcomes protect a particular grouping. They do not require the entire order to survive.

## Practical scope

The tool needs a repeatable reference with known initial conditions and the same unknown dynamics, or a simultaneous reference exposed to them. One scalar means a projection in state space. A device may need separate position and velocity channels to construct it. The calculation uses many simulated trajectories. The observation count concerns subsequent physical readings.

The new result gives a reason to measure a reference even when the instruments themselves are excellent. Its value comes from revealing the shared physical error that would otherwise be confounded with the starting state. The next test is to give the reference and target **slightly different** force histories and determine how closely matched they need to be. The time test offers a warning. None of the 681 projected reference rules that cleared the 0.1% budget when the histories were shared still passed the same first-order test when the two histories could vary independently. This comparison keeps the chosen rules fixed. All evidence here is mathematical or simulated.
