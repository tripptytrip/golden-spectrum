# The relationship that survives a change of size

[Study](README.md) · [Fitted weights](data/model.json) · [Trials](data/half.json) · [Control](data/controls.json) · [Lean](lean/Model.lean)

## One hit in two complementary panels

Split 2h links uniformly into halves. Read the first half on one specimen and the second half on a different specimen. Suppose we see just one reversal in total, at link v in the first half. The same argument applies with the halves exchanged. Every link has been inspected once. We can now choose h + 1 links on a fresh specimen.

Suppose there is an unknown persistent group of at least two links. On an active specimen the entire group reverses together. Otherwise no link reverses. The learner receives neither the group nor its firing probability.

**The smallest set guaranteed to contain the group is v together with every link in the other half.** The first specimen was active. All the other inspected links on that specimen are ruled out. The blank on the second specimen is consistent with the group being inactive. Every possible partner in that second half is still compatible with both observations. To guarantee coverage we must include v and each of these partners. This also proves uniqueness.

The conclusion holds for any activation probability strictly between zero and one, conditional on this observation. It guarantees that the chosen panel catches the group **if it next fires**. A blank does not rule out the group. A single firing group is a specific assumption and the rule can lose its advantage when several groups are possible.

## What the frozen network chooses

The network trained with nine positions among sixteen. Now give every pair the same two-row history representation as in training. The two scores are logits predicting a reversal of the candidate pair and a multiple hit anywhere in a panel containing it. To choose a whole panel, give each link the highest score of any pair containing it. This aggregation and the requested panel size are supplied. We tried this after the smaller intervention in [the main experiment](methods.md).

Write V for the visible hit, C for any clear reading in its half and O for a link in the opposite half. The table gives the logits rounded to millionths. The input bins are defined in [the methods](methods.md).

| Endpoints of a candidate pair | Bins | Pair output | Panel output |
|---|---|---:|---:|
| C, C | 5 and 0 | −7.217058 | −3.001138 |
| C, O | 4 and 1 | −7.023515 | −2.875034 |
| C, V | 7 and 0 | −6.510131 | −2.651267 |
| O, O | 3 and 2 | −6.895407 | −2.877615 |
| **V, O** | **6 and 1** | **−4.435201** | **−2.360426** |

Only the last type attains the maximum for either output. The set of links touching a maximum-scoring pair is precisely V and the other half. It has exactly h + 1 links. Since the inputs have no size coordinate, the result holds at **every even size**. At small sizes some competing rows are absent. The scores are used for ranking. They are not calibrated probabilities after transfer.

[Model.lean](lean/Model.lean) represents the selected 266 floating-point parameters exactly as integers over a power of two. It checks the ten rounded values, both strict winners, the links selected by the winning type, and the necessity of covering every possible partner. [The exporter](emit.py) and [a separate rational calculation](controls.py) connect these statements to the stored fit. The reduction to five inputs and the interpretation of a persistent group are given above.

## If we discard the panel labels

Suppose the hidden group is a uniform pair and each specimen is active independently with probability one half. Given the single visible hit, a listener who retains only individual inspection and hit counts knows v but cannot distinguish any of the other 2h − 1 links. The random partition is absent from that information. Every permutation fixing v preserves the count record and the experiment law.

An optimal such rule includes v and h candidates. Its chance of covering the hidden pair is h/(2h − 1). No randomisation can improve the average under this symmetric experiment. At 100 links it covers 50/99 of the possibilities. Multiplying by the independent chance of firing gives a **25/99** probability of a double hit on the third specimen. The network with the joint record attains **1/2**. With access to the partition, a direct logical rule also attains 1/2.

How often is the history available? A random pair straddles the partition with probability h/(2h − 1). Exactly one of the two specimens must be active, with probability one half. At 100 links the conditioning event has probability **25/99**. We saw it in 2,088 of 8,192 trials.

### Accounting for the comparison

With one visible hit, the count-only pair scorer ranks any pair containing v equally. Giving each link its largest incident score then ties *every* link because each can be paired with v. This led to only 280 double hits in 2,088 trials for the prespecified pooled count model. The [stronger follow-up](controls-plan.md) explicitly includes v and takes a uniformly random set of 50 others. We use that stronger result in the comparisons below.

| Population | Eligible histories | Joint network | Direct count rule | Joint wins across all 8,192 trials | Count wins across all 8,192 trials |
|---|---:|---:|---:|---:|---:|
| One pair | 2,088 | 1,049 | 547 | 3,966 | 3,464 |
| One pair with 5% uniform replacements | 2,130 | 981 | 487 | 3,841 | 3,347 |
| Three weighted pairs | 2,278 | 644 | 415 | 3,256 | 3,027 |
| Shared centre | 2,535 | 750 | 528 | 3,259 | 3,037 |
| Fifty disjoint pairs | 2,584 | 350 | 344 | 2,731 | 2,725 |
| Fresh uniform pair | 2,533 | 310 | 327 | 2,735 | 2,752 |
| Persistent group of four | 733 | 179 | 163 | 3,736 | 3,720 |

A win means seeing a multiple hit. The middle columns count wins on the third specimen in eligible histories only. The last two include early wins on either pilot, cases with no pilot hits and those with singles on both pilots. The direct count rule ranks links by individual hit counts and breaks ties uniformly. It is optimal among count-only rules for the stated conditional, symmetric pair problem. We make no such claim on the other rows.

Each method pays 50 readings for the first pilot, 50 more if still unresolved and 51 more if a third specimen is needed. In the first row, 991 trials ended on pilot one and 1,009 on pilot two. The total for each method was 1,085,442 readings. Both joint outputs and the explicit compatibility rule had the same counts in this experiment. These are even-population witness tests. A missed witness gives no parity verdict. They have a different goal from the [29-specimen guarantee](safety.md).

## When the partner itself can be identified

In [a constructed four-specimen test](test-plan.md), one link v reverses visibly on two specimens. Their inspected sets together include every other link except a single partner. Two further blank specimens balance the individual totals. Ninety-eight alternatives have exactly the same individual histories after deleting the alignments. The true partner is the only one never inspected alongside either visible reversal. Both joint scores select it uniquely in all 98 relabellings. A count-only rule facing a uniformly random relabelling has at most one chance in 98. These are deterministic contrasts, not 98 independent draws from nature.

In general, a partner is **not** guaranteed to be identifiable after finitely many independent specimens. With a persistent pair firing half the time, all n specimens can be inactive with probability 2⁻ⁿ. Even complete observation then leaves every pair possible. The network can sometimes guarantee a useful measurement while the underlying pair remains unknown.
