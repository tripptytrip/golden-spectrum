# Predicting how much error a surviving relationship can withstand

26 December 2026 · [Interactive noise test](explore.html) · [Derivations](mathematics.md) · [Run the predictor and reproduce the tests](reproduce.md) · [Decisions in sequence](plan.md) · [Earlier study](../curvature-resolution/README.md)

**Gravity can tell us which starts are most likely to limit a measurement.** In the Sitnikov three-body model, two masses orbit one another and a small third body moves along the axis through their centre. Take a ring of 256 or 512 possible initial heights and velocities. After one to eight orbits, a line through the resulting observations may still separate one half of the original ring from the other, even when the inferred ordering is wrong.

How accurately must we measure those states to keep that question answerable? We know the equations, nominal initial state, ring size, grid orientation and time. We give the predictor no measured endpoints, inferred order or answer key. This is a forward calculation in a specified model. No network was trained.

**Tolerance** is the distance each observed state can move independently in any direction before a separating line can be lost. The line can be chosen again. The threshold is half the distance between the two convex hulls. Below it, every allowed distortion preserves separation. At the threshold there is a distortion that destroys it. This is a worst-case radius in the study's scaled height and velocity coordinates.

## What the equations predict

On the [210 earlier irregular orders](../curvature-resolution/README.md) a calculation following only the nominal orbit and its derivatives predicted the correct half and its tolerance within 1% in 162 cases. Simulating six carefully chosen starts raised that to 210. These examples helped develop the method.

We then tested new physical settings. The final two panels contained **3,072 views of 256 new centres**. In 571 views the full reference reader later found a complete but incorrect cyclic order with the [arc structure](../one-survivor/proof.md) that guarantees a unique half at the same depth. We made a prediction for every view before knowing which these were.

| Equations used for the half | Correct identity out of 571 | Correct identity and tolerance within 1% |
|---|---:|---:|
| Linear response at the centre | 548 | 105 |
| Through cubic order at the centre | 567 | 332 |
| Through fifth order at the centre | 565 | 397 |
| Fifth order and two simulated starts | 569 | 509 |
| Six simulated starts selected by the tangent | 571 | 560 |
| Ten simulated starts selected by the tangent | 571 | **563** |

The 571-case result is conditional. It measures how well we predict the protected division **when the structure occurs**. It does not identify all such systems in advance. Each centre contributes several related views.

## Why six starts help

Every consecutive half puts opposite starts on different sides. A close opposite pair sets a ceiling on the tolerance. The two diameters straddling the direction of least linear stretching give four candidate starts. In the difference between opposite endpoints all even powers of the starting radius cancel, so the third and fifth derivatives of the flow improve the estimate.

There is another way to close the gap. A point about a quarter-turn away can bend back towards a pair near the division. The closest approach then involves a point on one side and a **segment** joining two points on the other. Following both ends of the fastest diameter gives six starts in total. Including their immediate neighbours gives ten. The [mathematics](mathematics.md) explains why any positive planar margin has a witness of two or three points, and why a small sample can miss it.

## A forecast can be too confident

We can always ask about the particular half proposed by the ten starts, even when the reader finds no circle. Across **all 3,072 views**, the ten-start estimate was positive in 2,857. In 359 of those, other starts prevented separation entirely.

| Check on the proposed half | Retained positive estimates | More than 1% wrong | Actually inseparable among those retained |
|---|---:|---:|---:|
| Check the same direction at 16 more regularly spaced starts and the boundaries | 1,859 | 9 | 0 |
| Use 32 regularly spaced starts and the boundaries | 1,827 | 4 | 0 |
| Check every simulated start and require a tight numerical interval | 1,772 | 0 | 0 |

Three of the nine smaller-screen errors occurred even within the 571 eligible views. The last row requires a positive lower limit and an upper limit at most 1.01 times as large. A wide interval can mean that the proposed **direction** is poor. Computing the best possible line on the full virtual ring instead gives 2,498 positive margins and 574 zeros. Doubling the integration resolution preserved all those decisions. The reference uses the same gravitational law.

Download the [offline explorer](explore.html) and open it in a browser. Move the noise threshold across the three estimates, or filter to the nine failed checks.

**A worked failure.** In challenge centre 75, after eight periods, the ten starts predicted 0.023479 for the half starting at label 7. Both cheaper checks passed it. Label 186 was missing. A line that keeps it on the right side has far less room. Half the distance from point 7 to the segment joining 135 and 186 gives **0.002714**, a factor of 8.65 smaller. An independent integrator confirmed the discrepancy. With a noise budget of 0.01, the sparse forecast would have led to the wrong decision.

The full simulation also suggests what to check experimentally. After inspecting that failure we asked it for the limiting labels. Of the 2,498 positive examples, 1,302 used two labels and 1,196 used three. Their distances in the finer simulation recovered the full margin within 1% in every case. These are selected **after computing the whole virtual ring**. Measuring those labels could refute an optimistic tolerance. Agreement leaves all other starts untested.

## What happens at finer scales

Some relationships change layer. A division into two alternating quarters, for example, can reappear as a single measured half. Finer questions combine several line tests. We protect every line in the specified combination. A different way of computing the same answer could have a different tolerance.

In an ideal parabolic image we can [prove which line fails first](mathematics.md). Of the lines needed for one width change, one of the two outermost is always weakest. The full gravitational trials agreed in all 2,295 such moves across the five panels, to the comparison precision. Halving the width from four labels to two left a median 49.26% and 49.37% of the tolerance in the two final panels. The parabola alone often missed the absolute size badly.

Following selected starts from the equations gave the right identity and tolerance within 1% for all 744 ordinary moves and 51 final alternating moves in the 571 eligible views. It also predicted **11 extra moves**. The complete calculation used 160 distinct starts at 512 labels and 128 at 256. The six-start cost applies only to the original half.

## We can change the experiment before observing it

The direction of least stretching is a vulnerable place to put a starting label. Use the central trajectory to place that direction halfway between two labels. In a separate paired test of 1,536 settings, rotating the starting grid this way increased the tolerance of the half defined by the tangent in **1,451**, reduced it in 32 and left it unchanged in 53. Among the 1,479 initially positive tolerances, the median ratio was **1.418** and 512 more than doubled.

This changes the physical starts sampled. It helps when the investigator controls the grid. It cannot repair existing measurements or guarantee the same order. The next practical test is a mismatch between the assumed and actual dynamics, with a separately justified bound on uncertainty in the initial state, force and instrument. All results here are numerical or mathematical. They have yet to be validated on physical observations.
