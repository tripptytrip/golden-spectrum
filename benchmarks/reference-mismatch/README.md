# How closely must a reference follow the target?

26 December 2026 · [Interactive example](explore.html) · [Circular proof](theorem.md) · [Moving-centre proof](moving-centre.md) · [Experiments](experiment.md) · [Run the calculations](reproduce.md) · [Study record](plan.md)

**The equations can tell us how much difference between two runs will erase the answer we want.** In a particular three-body experiment we can bound that difference to within five parts per million. We can also explain why another experiment with the same number of possible starts can be far more sensitive.

These are working mathematical results awaiting independent review. The numerical tests use simulations. No physical measurements were taken.

## One decision, two possible histories

Two bodies orbit each other. A much smaller third body moves on the perpendicular axis through their centre. We measure its final height and velocity. We want to know which side of the orbital plane it started on.

In the [previous experiment](../uncertain-gravity/README.md), even a perfect final measurement could correspond to two different answers. One extra reading from a separate run with a known start restored the answer, provided the two runs had the same unknown force law. Here we let the laws differ. We compare their fractional corrections at the same time and height.

For a circular binary, take 256 possible starts on the specified small ring. Each force may depart from the nominal one by 1,000 parts per million (ppm). Each reading can have an independent error up to one quarter of the nominal separation radius. The instrument observes the target after one orbit and uses a reference from start 63.

| Allowed difference between force multipliers | What we can establish |
|---|---|
| 160 ppm | One carefully chosen reference projection guarantees the answer for every allowed history. |
| 162 ppm | The present finite bounds leave this case open. |
| 165 ppm | Opposite answers can give the same noisy readings, even with both reference coordinates. |

The new rule uses the target velocity to tell which arc of the starting ring is relevant. It then subtracts the appropriate fraction of a single reference reading. In a numerical example, the earlier rule can fail at just 70 ppm. [Open the offline example](explore.html) to vary the grid and mismatch.

## Two ways to shrink a ring

Let N be the number of possible starts, s = sin(π/N), r the ring radius and D★ the largest tolerable mismatch in the sense of a supremum. The following are limits with specific assumptions on uncertainty, noise, reference and time.

* **The whole motion shrinks.** In the [circular family](theorem.md), D★ is between 0.01304 s and 0.01344 s. As the grid gets finer, D★/s tends to approximately 0.01341576587783. Doubling N approximately halves the tolerance.
* **The centre keeps moving.** For a [fixed nonzero centre](moving-centre.md) and time-only corrections in the stated regime, D★ is asymptotic to d r s. The coefficient d comes from one nominal trajectory and its response to a force change at each time. A tenfold reduction in r costs another factor of ten in tolerance at leading order.

The distinction comes from what the force error acts on. The gap between neighbouring starts shrinks with r in both cases. In the circular family the motion affected by the error shrinks too. In the second case a fractional error still acts on a substantial central flight.

**One well-chosen reference projection reaches the same leading limit as the full reference state in both proofs.** There is a further obstruction at a moving centre. A change confined to the target can join two trajectories before the deadline. Every separate reference can then have exactly the same history in both experiments. An earlier observation of the target would probe information those references cannot supply.

## Checking the prediction

For three central flights we predicted where the two pairs of noisy readings would just touch. With 2,048 starts, each simulated distance was within 0.13% of the predicted contact distance. Spending another 2% of mismatch allowance in a carefully chosen time pattern made both pairs overlap on all twelve flight and grid combinations. Simply increasing the amplitude failed to produce overlap on two of the three flights. [See the comparison](experiment.md).

Separately, in 1,536 fresh settings the [previous planner](../uncertain-gravity/experiment.md) selected a reference in 681. For each of these we calculated its own linearised mismatch limit, then tested its fixed rule on the nonlinear equation.

| Allowed difference | Settings passing the expanded tests |
|---|---:|
| Zero | 679 / 681 |
| Half the predicted limit | 679 / 681 |
| The predicted limit | 341 / 681 |
| 1½ times the predicted limit | 1 / 681 |

Two rules failed even with a shared force. These are finite challenges, including an expanded set chosen after inspecting the initial results. The [full account](experiment.md) includes both versions, the 855 other settings and the effects of changing the reference. The wider estimates are useful for deciding which cases to challenge first.

## Next question

When the final target state and every separate reference can agree, how late can we take **one earlier target reading** and still rule out the wrong answer? A useful tool should propose a time, a measured quantity and a required precision, then try to construct two histories that would defeat that choice.
