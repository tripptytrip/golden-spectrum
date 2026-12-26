# When the same instrument needs three messages

[Overview](README.md) · [Physical model and proof](mathematics.md) · [Learned cuts](data/cuts.json) · [Reproduce](reproduce.md)

Fix the calibrated centre and scheduled early target projection from [the experiment](mathematics.md). The binary sensor must choose its message from the initial binary data alone, using a rule fixed before the target reading. The decoder receives the centre report, the early scalar and the message. **This section leaves out the final target state.** Two-way adaptive queries or a different target projection would also change the question.

## 1. Calibrating a sensor from the observations

Keep both integer sums and the score S learned at 0.0095. Use a fresh calibration sample of 32,768 uniform systems and 32,768 at e = 0.0214. The same systems are used at each time. For each system i calculate

* aᵢ, the smallest positive-class target reading on the calibration challenges,
* bᵢ, the largest negative-class target reading, and
* [lᵢ,uᵢ], the possible sensor scores given independent channel errors of 0.00001.

Here the signs refer to the true labels. Readings are the normalised excess R, which may have the wrong sign. The challenge uses the closest approaching labels, opposing centre offsets, disturbances and target errors, and both clock extremes. Because each integer sum has four disjoint inputs, its error interval is exactly ±0.00004. Square those two intervals, add and subtract 2 to obtain the score interval.

A message covering a segment of the score axis needs a common decoder threshold q. For every score interval it meets, the threshold must satisfy

    bᵢ + γ ≤ q ≤ aᵢ − γ

to leave empirical margin at least γ. Take the largest lower and smallest upper endpoint and choose their midpoint. If they cross there is no such threshold.

[calibrate.py](calibrate.py) searches for the largest empirical margin for a fixed number of ordered score segments. For any proposed γ, extend the first segment as far as possible until adding an interval would make it infeasible. Begin the next segment just before that interval starts. Put each cut between consecutive distinct interval endpoints. Keep intervals crossing the cut in both constraints. This greedy procedure uses the fewest segments. Extending a feasible first segment can only remove constraints from any following segments, so an optimal partition can start with the greedy choice. Repeat the argument on the remainder. The search uses bisection, rounds the cuts and checks the resulting empirical margin.

This fitting method is optimal only for that finite calibration problem with ordered segments and threshold decoders. The [interval check](certify.py) separately verifies the positive policies on the continuous physical family. Negative empirical margins are retained. They do not prove that a different one-bit function must fail.

## 2. Results with the same two sums

The initial calibration used a fixed cut at zero. The follow-up used different training data and learnt a cut at 0.001587809882 for two messages. The three-message cuts were −0.008573849069 and 0.01154393325. Each time has separate thresholds. The common cuts are empirical results.

| Time | Clock tolerance | Two messages | Three messages |
|---:|---:|---|---|
| 0.0095 | 5 × 10⁻⁹ | Verified | Unneeded |
| 0.00952 | 3 × 10⁻¹⁰ | Verified | Unneeded |
| 0.009527 | 3 × 10⁻¹⁰ | Verified | Verified |
| 0.009528 | 3 × 10⁻¹⁰ | Fitted choice fails | Verified |
| 0.00953 | 3 × 10⁻¹⁰ | Impossible for any preselected bit | Verified |

The [fresh tests](data/fresh.csv) used 4,096 new settings with uniform eccentricity and 4,096 at the limit. At 0.009528 the two-message fit had 40 errors on the limiting panel. At 0.00953 it had 502 on that panel and two on the uniform panel. Every verified schedule passed the tests, including the worst message permitted by each score interval. At 0.00953 three distinct messages are necessary and sufficient. A fixed-length binary link needs two bits to carry three values.

## 3. A lower bound that does not use the network

Use three initial phases in radians, with e = 0.0214,

    A = 1.215,     B = 0.0047,     C = −1.200.

For each phase i, construct two target histories, one starting above and one below, with the common centre report and the adverse disturbances of the [reflected-pair argument](mathematics.md). Keep the same camera frame, unrelated system and all other binary information for both signs within a phase. Let Pᵢ be the lowest reported R for the positive history with the sensor error opposing it. Let Nᵢ be the largest R for the negative history. Since the sensor error can run from −h/4 to h/4, the possible reports for the two histories include

    [Pᵢ, Pᵢ + 0.5]     and     [Nᵢ − 0.5, Nᵢ].

For i earlier in the list and j later, opposite labels can give the same R whenever 0 ≤ Nⱼ − Pᵢ ≤ 1. At time 0.00953, the bounds give the following rounded values.

| Phase | Pᵢ | Nᵢ |
|---|---:|---:|
| A | −0.01445 | −0.05972 |
| B | +0.01456 | −0.01417 |
| C | +0.05954 | +0.01484 |

Compare A positive with B negative, A positive with C negative, and B positive with C negative. Each pair overlaps. The three common readings may be different. **Each pair of phases must receive different messages** because the same R can then require opposite answers. Two messages cannot separate all three phases. This applies to any preselected sensor and any decoder in the stated budget, even an exact sensor that knows the true binary parameters.

[messages.py](messages.py) checks all three inequalities over four closed time intervals covering [0.009529, 0.011491], with the same integral bounds used in [the preceding proof](../unknown-model/binary.md). Every lower difference exceeds 0.00005 and every upper difference is below 0.51. Exact timing and no channel errors are permitted in these obstructions. At all times from 0.011491 through the end, the [prior circular construction](../latest-reading/finite.md) supplies indistinguishable target histories under one identical prescribed binary, so observing the binary cannot help.

For this early scalar and one nonadaptive binary message with two values, the supremum of useful times is thus in **[0.009527, 0.009529]**. We have not settled the intervening window. The three-way proof does not make the exact terminal states agree for all three comparisons. The stronger observation budget in the separate linear lower bound at 0.0095 uses the exact endpoint argument there.
