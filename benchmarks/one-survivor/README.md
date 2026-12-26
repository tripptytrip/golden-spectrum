# Why exactly one question stays in its layer

26 December 2026 · Follow-up to [Can a network find the questions without seeing the circle?](../hidden-directions/README.md)

**All 473 incorrect complete reconstructions preserve exactly one question at its original depth.** We can now prove why, given a geometric property verified on every recorded order. The survivor separates the first half of the reconstructed order from the second half when we open it at a particular gap.

The earlier score required an exact partition **and** the correct layer. If we count the same grouping wherever it appears, 196 cases preserve just one, 277 preserve more, and 139 reach the maximum of ten under our conditions. In particular, the two snapshots at centre 183 agree on one question at the right depth and nine more at different depths.

[Proof and sharp bound](proof.md) · [All 473 orders](data/orders.csv) · [Case-by-case certificates](data/certificates.csv) · [Summary](data/summary.json) · [Replay](reproduce.md)

## What the order does

The [earlier experiment](../hidden-directions/README.md) simulated 512 possible initial states around a circle. At a later time, a reader built a hierarchy of yes-or-no questions from shuffled measurements of height and speed. Sometimes it produced all nine layers in an order that scrambled the starting states.

Imagine that we know both orders for evaluation. Follow the original neighbours one step at a time. For each step trace the shorter path between those two states on the reconstructed circle. In all 473 cases **one gap is never crossed**. Open the reconstructed circle there. Reading forward from that opening, mark the states one by one on the original circle.

* In 472 cases the marked set grows as one continuous arc until the last state.
* In the remaining case, centre 138 at eight periods and radius 0.02, the first split comes when adding state number 457 in this process.
* In all 473, original neighbours near the growing arc are at most three ranks apart in the opened order. Somewhere, three successive original states have two consecutive jumps of exactly two ranks. The [precise hypotheses](proof.md) only need the first 384 states for the growth and short-step tests.

When we reach 256 marked states, they occupy one consecutive half of the original circle. That is the survivor. Every other cut into consecutive halves uses two gaps that the original walk crosses at least twice each. Four or more changes of answer are too many for a single half-circle question.

## Why other questions move

A question in layer one keeps the same answer for 256 positions, then changes for 256. Layer two uses runs of 128, layer three uses 64, and so on down to alternating answers. A question can stay at the same depth only if all those run lengths survive in the original order.

For a concrete example take sixteen states. Read them in the order 0, 15, 1, 14, 2, 13, 3, 12, 4, 11, 5, 10, 6, 9, 7, 8. A question marks eight successive ranks yes. Changing where we start those eight answers changes what survives.

![Three reconstructed half-circle questions, read in the original order. One keeps runs of eight, another has runs of four and the third has unequal runs.](layers.svg)

The [proof](proof.md) uses the growth of the marked arc. Starting away from the opening leaves a first run that is too short. For a grouping to survive at another depth, the next additions must extend the two ends equally. This leaves only a half-width shift, moving the question one layer deeper. The last alternating question can return to a coarser layer.

With d layers this gives at most **d + 1** shared partitions under the stated conditions. Perfect alternation between the two ends attains the bound. It accounts for all 139 ten-match cases. These are counts of views. The 473 views contain 338 distinct reconstructed cycles up to rotation and reversal.

| Reconstructed layer | Original layer where the grouping reappears | Views |
|---|---|---:|
| 1 | 1 | **473** |
| 1 | 2 | 264 |
| 2 | 3 | 245 |
| 3 | 4 | 236 |
| 4 | 5 | 234 |
| 5 | 6 | 232 |
| 6 | 7 | 232 |
| 7 | 8 | 232 |
| 8 | 9 | 164 |
| 9 | 1 | 139 |
| 9 | 2 | 40 |

A view may contribute to several rows. All other entries are zero. The same-depth count follows from the theorem. The frequencies and the destinations of the final alternating question describe these data.

## Can we find the survivor without the starting order?

There is a simple candidate. Take the measured points in their reconstructed cyclic order. Divide each Euclidean step length by the sum of the lengths immediately before and after it. Open at the largest ratio and take the next half of the points.

We developed this score after inspecting results on the 473 cases, then fixed it before a [new 256-state experiment](plan.md) at 128 randomly drawn centres. Of 1,536 new views, 477 were correct, 757 were incomplete and 302 were complete with the wrong order. All 302 satisfied the theorem's conditions. The last column below tests the fixed rule on those 302. This grid has eight layers, so the bound on shared groupings is nine. Exactly 62 cases attained nine.

| How the half was selected | Original 473 | New 302 |
|---|---:|---:|
| Split along the principal axis at its median | 359 | 237 |
| Largest separation of the two group means | 408 | 255 |
| Longest step | 471 | 301 |
| Longest step after covariance normalisation | 471 | 301 |
| Largest step relative to its two neighbours | **473** | **302** |

These scores are [numerical results](data/observations.json) conditional on a wrong complete order. The rule selects a candidate without the original labels. It does not decide whether an order is wrong, repair it, or recover incomplete hierarchies. The proof uses both orders.

The length rule has no universal guarantee. Place the labels of the sixteen-state example around a circle in reconstructed order. Double the angle of a single gap that is neither the opening nor its opposite, giving each remaining gap an angle of 2π/17. The same consecutive-half questions remain available because the points are still in convex position. The length rule now picks that enlarged gap, yielding the wrong half.

## Scope

The theorem explains the recorded orders and a class of orders at any power-of-two size. A complete hierarchy alone does not force a survivor. Among all 2,520 cyclic orders on eight labelled states up to reversal and rotation, 1,392 preserve no question at the original layer. We have not proved that every distorted Sitnikov trajectory produces the arc growth seen here. A remaining question is which properties of the dynamics force it.
