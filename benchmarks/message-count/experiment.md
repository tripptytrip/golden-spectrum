# Learning a split decision without count labels

[Overview](README.md) · [Study record](plan.md) · [Proofs](mathematics.md) · [Reproduce](reproduce.md)

## 1. What the network sees

The [previous instrument](../discover-bit/experiment.md) supplies a scalar score from 16 anonymous channels. We freeze its compact weights. The new task is to decide how many distinct thresholds the receiver needs. The researcher already knew of two successful budgets near the transition. They enter the evaluation. They never enter the loss, inputs or a list of actions.

Each training episode contains eight orbital settings ordered by the score. At each setting the learner receives target readings for two known classes, below and above. Calibration needs labels. At deployment the initial class is unknown. The [generator](orbit.py) has access to the physical system. The [gate](gate.py) has no time, eccentricity, phase, equations, score value, competing counts or correct action.

Take the union of the current group and the next setting. A recurrent pooling step gives seven inputs, in this order.

    min below, min above, max below, max above, mean below, mean above, 1

The last entry is for the bias. One shared threshold neuron acts on their weighted sum. A nonnegative result opens a new group and resets the pooled state to the incoming setting. Otherwise the larger pool is retained. Start with one group. Reuse the same neuron for as many settings as are present. Group counting and restart are supplied by the architecture.

At the end of the episode a decoder places a threshold halfway between the highest below and the lowest above in each group. Require strict separation. The loss is

    number of groups + 9 × indicator of any wrong or tied reading in the episode.

The penalty exceeds the largest possible saving in an eight-setting episode. A separate pass evaluates all group assignments after the actions. There are no labels for where to split or when the episode is solved.

## 2. Fitting

The time is drawn from 0.0094, 0.00943, 0.00945, 0.00947, 0.00949, 0.0095, 0.009505 and 0.00951. Draw approximately 60% of eccentricities at 0.0214 and the rest uniformly from zero to that limit. Phases, frames and an unrelated system vary independently. The two closest labels approaching the centre provide opposing readings. The centre errors, disturbance switches and extreme observation errors follow the [model](mathematics.md). Training has no clock offset. Two additional readings per class at each setting relax the target error by independent uniform amounts in [0, 0.12] in units of h. Multiply the episode by a common gain with log uniform in [−0.65, 0.65], add a common uniform offset in [−0.08, 0.08] and divide by 0.1.

[Eight fits](data/gates.json) used different random seeds and the same 14,336 training episodes. Each used 90 iterations of the cross-entropy method, 72 normalised weight proposals per iteration, batches of 128 episodes and the nine lowest cost proposals to update the sampling distribution. Select by the lowest **unrounded** cost on 2,048 validation episodes. The selected seed was 27001213.

| Version | Validation episodes with a mistake | Feasible but charged extra | Minimum and correct | Mean loss |
|---|---:|---:|---:|---:|
| Selected raw | 28 | 128 | 1,892 | 1.71191 |
| Rounded | 0 | 0 | 2,048 | 1.53223 |

    Raw       0.06242  −0.76312   0.63857   0.07498  −0.00453  −0.01848   0.00211
    Rounded   0        −1         1         0         0         0         0

Divide each coefficient by the largest absolute coefficient and round to the nearest integer. Four of eight runs produced this same vector. The others could fail or spend too much. Rounding is a real intervention. The smaller rule is the one that transferred reliably here.

After fitting, [dynamic programming](audit.py) gave the following [exposure counts](data/exposure.csv) for the ordered training problem.

| Panel | Needed one | Needed two | Needed more | Rounded exact |
|---|---:|---:|---:|---:|
| Training | 6,387 | 7,949 | 0 | 14,336 |
| Validation | 958 | 1,090 | 0 | 2,048 |

An exhaustive retrospective [comparison](data/integer_search.csv) evaluated every vector in {−1, 0, 1}⁷ on the training reward. The rounded gate was the unique winner at 22,285 total cost. The runner-up cost 36,499. This establishes uniqueness in that small coefficient set only. The winning test is simply “highest below ≥ lowest above”. A direct implementation needs no training.

## 3. Transfer to uncertain scores

The [checkpoint](frozen.sha256) is fixed before the physical sweep. At each of 28 selected times use the same new 32,768 uniform systems and 32,768 at the maximum eccentricity. Each setting now has a **range** of possible orbital scores from independent bounded errors. Use both clock extremes, adverse and two easier readings for each sign and clock. These are calibration challenges. Changing the scheduled time changes the supplied readings, even though the gate has no access to the time.

[The scan](learn.py) presents accumulated observations in order of entry into each candidate score segment. It keeps every setting whose interval intersects the segment, including those that cross a cut. It batches all simultaneous entries. On a reset, carry forward the still compatible settings. A conflict that cannot be separated by a cut leads to refusal. The rounded gate is also checked on single settings. The raw comparison records its actual proposed cuts and stalled scans. Its spurious splits can cause refusal. The raw decisions have no guarantee.

The [frozen predictions](data/predictions.json) give the first cuts of both gates. The rounded counts matched all 28 finite optima and all 28 physical conclusions. The raw counts or refusals matched 16, including both impossibilities. The 26 numerical proposals included 1, 2, 3, 4, 5, 6, 7, 9, 13 and 23. These are sampled values. No conclusion about skipped integers follows.

[Calibration](calibrate_gate.py) independently finds disjoint required cut gaps. It then uses the [earlier fitter](../discover-bit/calibrate.py) to move the cuts and centre the thresholds for the **already chosen count**. The aim is to maximise the smallest empirical margin. The [policy file](data/policies.json) retains margins for the original splits as well. The first split locations are often poor for robustness. At 0.00953 the rounded proposal's minimum sample margin was about 0.00000124 in units of h. Recentring at the same three messages raised it to 0.00482.

## 4. How much evidence?

The entries count how often the same frozen gate opened a third message. The two-message decision is correct in the first column only.

| Orbits per sample | 0.009527 | 0.009528 | 0.009529 | 0.00953 |
|---:|---:|---:|---:|---:|
| 64 | 0/32 | 0/32 | 0/32 | 0/32 |
| 256 | 0/32 | 0/32 | 0/32 | 3/32 |
| 1,024 | 0/32 | 0/32 | 7/32 | 18/32 |
| 4,096 | 0/16 | 1/16 | 13/16 | 15/16 |
| 16,384 | 0/4 | 2/4 | 4/4 | 4/4 |
| 65,536 | 0/1 | 1/1 | 1/1 | 1/1 |

[Samples](data/sample_sizes.csv) are disjoint within each size at a fixed time. Settings overlap between sizes and times. Each sample includes equal numbers from the two eccentricity panels. These are descriptive counts, with very little replication at the largest sizes.

In a separate [replay of selected conflicts](witnesses.py), we chose one score per required message and supplied two opposing readings for each. At the two impossible times a single score already gives conflicting answers. The same gate reproduced all 28 decisions from these [118 pairs](data/witnesses.json). The physical search selected the examples after the sweep. Six labelled readings at three well-chosen scores explain the three-message limit. This says little about the cost of finding those scores from scratch.

## 5. Trying to break the answer

[Fresh tests](data/fresh.csv) use two new panels of 4,096 orbits with the four closest labels, and 128 other maximum-eccentricity orbits with all 256 labels. Both centre errors and both clock signs are included. The same systems are reused across the 26 numerical policies. All 6,815,744 tested readings passed both with clean channels and with the worst choice among compatible messages. A second solver in eccentric anomaly rechecked the most difficult reading in each of 78 panels. The maximum difference in normalised reading was less than 3.3 × 10⁻¹². These are dependent simulated tests.

The first [interval pass](data/upper.csv) certified 24 of those 26 schedules. The sharper check certified 0.0095275 with the original calibration. At 0.00966 a physical [counterexample](data/stress.json) makes the signed margin less than −0.000038. It has phase −0.08135452270507804, a positive start and reported score −0.0022534101019691193. The wrong threshold is 0.004893198825.

For that schedule alone we recalibrated on 131,073 phases between −1.45 and 1.45 radians at maximum eccentricity, using the most adverse channel orientation. The gate again chose 23. The interval proof covers the full domain, including all settings outside the calibration panel. This is a correction after finding a failure. It is excluded from the initial fresh test total.

Finally, the [precision comparison](precision.py) used 262,145 phases on that sector and the same gate. The five clean fits close the gaps between the noisy and ideal counts. An additional noisy fit at 0.0095278 tightens the deadline. The [proof](mathematics.md) separates the cost of channel error from the cost imposed by the target observation.
