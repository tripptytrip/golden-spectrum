# How many messages does the instrument need?

[Interactive replay](explore.html) · [Training and tests](experiment.md) · [Proofs](mathematics.md) · [All 28 outcomes](data/summary.csv) · [Reproduce](reproduce.md)

**A network trained on examples needing at most two messages learned when to open another one.** It received no target counts, split labels or menu of possible counts. On 28 selected schedules the rounded gate chose all 26 verified minima, up to 23, and declined twice. In those last two cases even complete knowledge of the binary cannot settle the decision with the specified reading. The unrounded gate matched 16 of the 28 outcomes.

These are simulations of a restricted three-body system. The mathematical bounds use computer-assisted proofs awaiting independent review. The smallest count depends on the question, instrument and error budget.

## One message, several possible values

Two massive bodies orbit each other. A third moves perpendicular to their plane. We want to know whether the third body **started above or below a reference height**. We can take one noisy reading of its later motion. Before that reading, the orbital sensor can send one symbol to tell the receiver which threshold to use.

Two possible symbols fit in one bit. Three require two fixed-length bits. A count of one means the same threshold always works and nothing needs to be sent. The network chooses the number of possible symbols during calibration. Each new target then uses a single message.

## The third message has two explanations

The [previous study](../discover-bit/messages.md) established that two messages work at 0.009527 and three are essential at 0.00953. It left open whether a failed two-message fit at 0.009528 was avoidable. The answer depends on how precisely we can read the orbit.

| Scheduled time | Rounded gate on noisy data | Proven minimum for noisy score | Minimum with exact binary information |
|---:|---:|---:|---:|
| 0.00939 | 1 | 1 | 1 |
| 0.009527 | 2 | 2 | 2 |
| 0.009528 | 3 | 3 | 2 |
| 0.0095285 | 3 | 3 | 2 |
| 0.009529 | 3 | 3 | 3 |
| 0.00953 | 3 | 3 | 3 |
| 0.00960 | 5 | 5 | 4 |
| 0.00964 | 9 | 9 | 9 |
| 0.00965 | 13 | 13 | 12 |
| 0.00966 | 23 | 23 | 20 |
| 0.00967 and 0.00968 | Decline | Impossible | Impossible |

**Throughout [0.0095279, 0.0095285]**, the same orbital score needs three messages with the permitted channel errors and only two without them. At 0.009529 even a perfect observer of the binary needs three. At all 28 schedules the clean score matches the optimum with complete binary information. This includes the two impossibilities. The one-bit deadline lies in [0.0095278, 0.0095279] with noisy channels and in [0.0095285, 0.0095286] with clean channels. See [the continuous comparison](mathematics.md#5-the-two-deadlines).

The binary period is 2π. All times are dimensionless. The sensor uses the [previously learned score](../discover-bit/mathematics.md), the squared length of relative position plus relative velocity, minus two. Each of 16 input channels can err by 0.00001. The noisy minimum applies to encoders of that score. Other processing of the raw channels is an open question. Exact binary information leaves the target, clock, force and centre uncertainties in place. Neither observer gets the final target state.

## What the network learned

Sort calibration settings by the orbital score. Keep the highest target reading from a start below the centre and the lowest reading from a start above it. The rounded gate opens a new message exactly when adding another setting would close the gap between them. When even a single score requires contradictory decisions, the controller declines.

The learned test has a short [optimality argument](mathematics.md#1-why-the-gate-can-count) for finite ordered data. The controller supplies the ordering, the class summaries, the reset operation and a threshold decoder. A direct algorithm matches it. This gives a reason that a rule learned from small counts can work at larger counts. It does not establish a computational advantage for learning.

## Knowing the count is only part of the job

* At 0.00953 all 32 calibration samples of 64 orbits missed the need for a third message. With 4,096 orbits, 15 of 16 samples found it. Three deliberately selected scores suffice to demonstrate the obstruction once found.
* The first thresholds passed **6,815,744** fresh simulated challenges. A targeted search still found a [verified failure](data/stress.json) at 0.00966. Denser calibration kept the same gate and the same 23 messages. The revised thresholds passed the interval proof.
* The count predictions were [saved before calibration and verification](predictions.sha256). The guarantees come from working thresholds and pairs of histories that defeat smaller counts. The network alone supplies neither guarantee.

The next practical question is whether a learner can choose a small set of *informative calibration settings* before seeing their labels. Here the small explanatory sets came from a separate search using the equations.
