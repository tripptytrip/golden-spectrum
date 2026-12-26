# What the ring remembers

26 December 2026 · [Offline interactive replay](explore.html) · [Derivations](mathematics.md) · [Reproduce the study](reproduce.md) · [Study decisions](plan.md)

**The other 210 orders have a common structure.** Every step extends one continuous arc of starting states. What changes is which end gets the next point. Across those 210 orders an end is chosen twice in succession 1,437 times. The positions and signs of those repeats determine exactly which of the original questions survive.

In the [previous three-body study](../physics-of-order/README.md), 512 trials began on a small circle of possible heights and velocities. At a later time the observer found the straight lines dividing the measurements into equal groups. In 240 views those answers described a complete but wrong circle, with 511 yes-or-no questions arranged in nine layers. We had a physical model for the 30 perfectly alternating orders. Here we explain the irregular ones, test a forecast and try to locate one useful relationship among anonymous measurements.

## A single repeat can change the result

After opening the reconstructed circle, imagine colouring the starting labels in the order the observer puts them back. If every new label alternates between the left and right ends of the growing arc, ten questions survive when we allow a change of layer. One stays at the same depth. In the 210 irregular cases, 154 retained only that one and the remaining 56 kept between two and nine.

| Single repeat in a 512-state example | Questions shared at any depth |
|---|---:|
| No repeat | 10 |
| Step 171 | 2 |
| Step 172 | 8 |
| Step 256 | 9 |

Step 1 adds the second state. The first recorded view has its sole repeat at step 171. The [interactive example](explore.html) lets you move it by one step, or replay any of the 240 recorded orders. Download the HTML and open it locally.

A question of width 128 gives one answer for 128 consecutive states, then the other for 128. For an observed question of width 256 to match an original question of width 128, the growing arcs of sizes 128 and 384 must have the same midpoint. The same idea applies at every finer width.

**Two successive extensions at the same end move the midpoint by one label.** Left and right moves have opposite signs. At each scale, add the signed repeats in the corresponding intervals. The question survives when every required sum is zero. The [proof](mathematics.md) gives the precise intervals and handles the final alternating question separately. We checked it by matching binary partitions directly. The 240 all have one direction of drift on odd steps within each order. Other simulated examples have opposing steps and need the full sum.

## How gravity decides the next end

A triangle between three trajectories can change its signed area as the gravitational force bends the ring. We obtained an exact formula for that change. The rate is the product of the three height differences and a second divided difference of the force, a measure of how much its slope changes across those heights.

The observer's dividing lines connect opposite ranks. Grow the two ends of such a line together. At most four candidate points need comparison at each step. The area signs decide which pair can go next. A final check tests every required line. Starting with the fastest stretching direction and allowing a one-label correction, this construction recovered **all 210 irregular and all 30 regular orders**. It used labelled endpoints from the full simulations. The earlier reader independently supplied the reference orders.

We separately tried to predict the result using only the central trajectory and its derivatives. The additional term that mattered was the change in horizontal position across the two arms of the ring, measured in the frame of fastest stretching. It makes the effective direction vary as the arc grows.

| Prediction from the centre | Original 210 irregular orders | Fresh 166 eligible orders |
|---|---:|---:|
| Surviving widths from a fixed direction | 0 | 24 |
| With the main bend alone | 19 | 32 |
| With the sideways displacement alone | 177 | 140 |
| With both terms | **195** | **150** |
| Entire order with both terms | 19 | 29 |

The width score requires every move and the destination of the alternating question to agree. It does not require the identities of the groups. The fresh sample had 960 unshifted views at 512 starts. Of 167 wrong complete orders, 166 met the full growth conditions. The area construction recovered 166. Predicting every position remains difficult.

## When finer sampling exposes a difference

Let W measure the range of the predicted angular midpoints relevant to a question, and Δ the angular distance between starts. For a uniformly rotated grid, the chance they all round to the same position is

    max(0, 1 − W/Δ).

This is exact for the rounding model. Applying it to the physical flow is an approximation. We varied the sampling grid while holding the actual trajectories fixed. The table uses the same 53 physical settings for which the arc conditions held at all 24 combinations of size and rotation. It averages the six possible width moves common to all three sizes, with destination widths from one through 32 labels.

| Starts | Fraction surviving in eight rotations | Predicted |
|---|---:|---:|
| 128 | 49.61% | 47.51% |
| 256 | 31.37% | 30.62% |
| 512 | 25.71% | 25.71% |

More samples can reveal that two groups which appeared identical differ. This comparison counts exact matches of groups at fixed widths in labels. It does not establish a loss of total physical information when observations are added.

**A complete miss matters.** Across the 59 settings eligible at all eight 512-state rotations, the mean absolute difference by setting and width was 1.59 percentage points. At centre 58, radius 0.02 and eight periods, the model predicted zero for the 256 → 128 move. It survived all eight rotations. Opposite shifts cancelled. An [independent solver](confirm.py) confirmed it at 256 and 512 starts.

## Asking for just the relevant evidence

The exception suggested measuring the actual positions of four starts forming a square at 45 degrees to the fast axis, plus one neighbour of each. These eight trajectories estimate the two midpoints needed for the move from a measured half to two alternating quarters of the original circle.

In a first independent experiment this predicted the right answer on 998 of 998 eligible views, including all 513 original phases where a match existed. Four points alone missed one yes-or-no answer. A fixed square with eight points missed 452. The experiment included 4,608 views overall. This conditional comparison assumes the required geometry.

We next removed that eligibility hint. The [procedure](route.py) reads all the shuffled measurements. On a complete cycle it requests the identities of eight chosen starts, checks the proposed question against all measured halves and asks further yes-or-no questions if several remain. These are extra references on an existing cloud. Recreating the whole cloud with eight measured states is a different task.

| Fresh test | Familiar settings | Wider initial uncertainty |
|---|---:|---:|
| Views | 3,456 | 3,456 |
| Incomplete, no proposal attempted | 1,688 | 2,648 |
| Eight identities consistent with original order | 1,068 | 24 |
| No move predicted or inconsistent evidence | 349 | 597 |
| Correctly identified matches | 351 | 187 |
| Incorrect matches proposed | 0 | 0 |

Direct enumeration found the same 538 matches among the complete views. Two proposals each used two extra binary references. Incomplete views remain unassessed. A unique match on the queried rows can still fail elsewhere. Eight has no established minimum here.

## How much disturbance can each answer tolerate?

For a complete order, the first possible failure occurs at half the smallest altitude over the relevant median triangles. For a single half, its separation persists up to half the distance between the convex hulls of its two groups. Both bounds allow each point to move independently in the height and velocity plane.

Across the original 240, the median ratio of those two tolerances, half divided by order, was **2,882**. On the 166 fresh reconstructions it was **3,223**. The surviving half was the most robust first-layer split in 178 of 240 and 122 of 166. Robustness alone cannot identify it reliably.

These are deterministic simulations of a restricted three-body system in fixed coordinate units. The views share centres and trajectories. The calculations establish mechanisms and numerical tests. They do not establish universal recovery, immunity to measurement noise or an improvement in a downstream forecast. A practical next test is to price a reference and ask whether measuring it changes a particular prediction enough to justify its cost.

[All views](data/views.csv) · [Repeat positions and predictions](data/orders.csv) · [Rotation results](data/rotation.csv) · [Sparse reconstruction and tolerances](data/sparse.csv) · [Anonymous trials](data/routing.csv)
