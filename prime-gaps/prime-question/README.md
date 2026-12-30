# One question, two explanations

Study 242 · The PolyLabs Experiments · 30 December 2026

[Offline exercise](viewer/standalone.html) · [Methods](method.md) · [Limits of one check](limits.md) · [All four studies and evidence](../README.md)

**Ask whether the number four steps after the first prime is prime.** That was the trained researcher's choice for the [two records from Study 241](../prime-selection/README.md). A single archive lookup distinguishes them. We also found where that success stops. With only the shared preliminary readings, the learned strategy was about as effective as choosing a plausible position at random.

## Why +4 works

We hide the identity of one record. We know it is one of two pairs of primes 42 apart. The two possible records have identical outcomes on all 48 small-divisor tests. Six interior positions survive those tests. Here are the exact predictions when the two possibilities are specified.

| Possible record | +4 | +10 | +22 | +24 | +30 | +34 |
|---|---|---|---|---|---|---|
| 349,518,276,529 → 349,518,276,571 | Composite | Composite | Composite | Composite | Composite | Composite |
| 349,095,574,249 → 349,095,574,291 | Prime | Prime | Composite | Composite | Prime | Composite |

A prime reply at +4 identifies the second record. A composite reply identifies the first. **+10 and +30 are equally decisive.** We break ties by choosing the earliest offset. This example alone would also reward a rule that always checks the first plausible place.

The researcher received the hypothetical predictions in the first test. It never saw the identity selected to supply the reply. In a separate test it received only the 48 common clues. It again picked +4, this time estimating a 30.8% chance of a prime there given a nonempty interval. That happened to work on these two examples. The broader test below shows why we should resist generalising from that success.

## A different question changes the best observation

Nine records in the same range share these readings. Two have no prime inside. Seven contain at least one. If the rival explanation selects uniformly among those seven, its actual probabilities of a prime at the six possible locations are as follows.

| Offset | +4 | +10 | +22 | +24 | +30 | +34 |
|---|---:|---:|---:|---:|---:|---:|
| Records with a prime | 3 / 7 | 3 / 7 | 0 / 7 | 0 / 7 | **5 / 7** | 2 / 7 |

Given those frequencies, the model chose **+30**. A positive reply contradicts strict adjacency. A negative reply leaves two of the seven rival records possible, along with both consecutive records. If a curator instead chooses uniformly from all nine, +30 catches five of nine. The [calculation for a rival catalogue](limits.md#a-rival-catalogue) explains why the denominator changes. These frequencies came from the archive. They are extra knowledge and can be costly to obtain.

## How the learner chose

We trained a new question selector for the researcher. A first network learned to interpret a single yes-or-no reply under competing predictions. A second learned how often the first would be correct at a proposed location, before seeing its reply. We supplied the forecasts and the training examples. We withheld the mathematical formula for the value of a check. A third network estimated missing forecasts from the coarse readings in a separate test.

For equally likely explanations with chances a and b of a prime at a proposed position, the best attainable accuracy is **(1 + |a − b|) / 2**. We used that result to check the learned strategy. A worthwhile question is one on which the explanations disagree. A prime that both predict with the same probability gives no information about which explanation is right. The [mathematical note](limits.md) works through the case of consecutive primes.

The observations are real archive facts. Hidden identities, prior probabilities and the cost of a lookup are experimental choices. One check means one exact bit from one hidden record. We charge no extra checks for considering alternative locations or reading the forecasts. We do not claim computational savings.

## Test on fresh prime ranges

We withheld the whole range containing the example and trained only on other separations. Four new ranges contained 149,384,621 primes and 1,475,298 qualifying pairs at +42. We found **29,711 matched groups** containing both consecutive and nonconsecutive records. The following rates give every group equal weight. Detection means the probability of finding an intervening prime when the rival supplied the record. Identification accuracy includes correct decisions after negative replies under equal prior odds.

| Information provided to the researcher | Detection in one check | Uniform plausible check | Identification accuracy |
|---|---:|---:|---:|
| Predictions of two specified records, one of each type | **100%** | 31.01% | 100% |
| Full frequencies for the group's nonconsecutive records | 96.20% | 31.02% | 98.10% |
| Frequencies for a curator sampling the entire group | 49.22% | 16.05% | 74.61% |
| Only shared divisibility clues, against a nonconsecutive record | 31.16% | 31.02% | 65.58% |

With exact predictions or frequencies the network equalled the analytic maximum in every group. The simple probability-difference rule is sufficient in that setting. On a harder control with two distinct nonempty profiles sharing a positive prediction, it found a separating location in 24,886 of 24,886 cases. Always choosing the first position with the largest positive forecast succeeded in 62.86%. When all predictions matched, identification accuracy fell to 50%.

The blind gain over uniform was only **0.14 percentage points** with a descriptive paired standard error of 0.25 points. The four individual differences were +0.32, −0.37, +0.22 and +0.38 points. On the 22,842 groups whose full mask was unseen by the coarse forecaster, detection was 31.57% versus 31.33%. These results give no convincing reason to buy the learned ranking on the strength of the coarse readings alone.

### Why the 96.20% figure needs care

In 25,710 groups there was only one nonconsecutive record. In those groups the frequencies for nonconsecutive records reveal that one record’s exact pattern. The effect of that information is measurable.

In the 4,001 groups with multiple nonconsecutive records, giving the full frequencies yielded 71.79% detection. We then removed the target record from the frequencies before choosing, repeating this for every possible nonconsecutive target. Detection fell to **30.39%**, against 30.46% for uniform choice. On 17,307 groups with matching nonempty examples in other windows, using those separate examples gave 30.99% versus 30.49%, a difference of 0.50 points with a descriptive standard error of 0.32. These are follow-up diagnostics.

**Practical decision.** Use a single discriminating observation when two credible explanations really do predict different replies. If only partial clues are available, the worked pair gives a misleading impression of how often a single check settles the matter. Keep both explanations alive after a negative reply unless the rival made it impossible.

## When no single observation can work

We found four more real records sharing another set of 48 readings. We constructed two equally likely explanations. Each picks one of its two rows uniformly. Every central prime below starts a pair 42 apart. All other interior locations are composite.

| Explanation | First prime | +12 | +38 |
|---|---:|---|---|
| Replies agree | 179,827,871,681 | No | No |
| Replies agree | 179,860,304,081 | Yes | Yes |
| Replies differ | 179,126,731,241 | Yes | No |
| Replies differ | 179,534,298,401 | No | Yes |

**Every individual check has exactly the same reply distribution under both explanations.** At +12 and +38 each predicts a prime half the time. Everywhere else both predict a composite. Even an optimal one-check strategy has 50% accuracy. On the same hidden record, two checks suffice. Equal replies identify the first explanation and unequal replies identify the second.

The raw network predicted 54.15% accuracy at the two variable places. We supplied a separate mathematical test for identical predictions to avoid claiming evidence where none exists. Across 37 deliberately selected examples in 36 groups, recomputing the second question after the first reply resolved all 37. A greedy first choice followed by the same reconsideration also resolved all 37. This separate two-check demonstration establishes a limit on the original task. It does not estimate how often the limit occurs in nature.

## Next question

Can the researcher detect when the competing predictions themselves are too poorly supported to justify paying for the check? A useful test would let it choose between verifying a prediction on an independent reference, measuring the target, and declining when neither action can settle the question. Retain the exact disagreement rule and random plausible choice as baselines.

The [offline exercise](viewer/standalone.html) lets you try the original pair, change the set of explanations and explore the two-check counterexample. [Study 243](../prime-sequence/README.md) asks how the first reply can guide the next question.

[Selected evidence](evidence/results.json) · [How to check the examples and what this edition includes](../README.md)
