# Training, controls and costs

[Study](README.md) · [Design](plan.md) · [Test plan](test-plan.md) · [Whole-panel follow-up](panel-plan.md) · [Stronger comparison](controls-plan.md)

## What is hidden

A population produces independent specimens. On each specimen a subset of links reverses a sign. The parity of the number of reversals determines whether the chain endpoints agree or disagree. The learner gets a history of which links were read and the binary outcomes on those links. It has no endpoint readings, no individual reversal probabilities, no group identities and no access to unread results. All 51 choices on a test specimen must be fixed before its readings are seen.

For the main experiments a generator draws a group of size m. An even specimen reverses the whole group with probability 1/m and otherwise none. An odd specimen reverses a uniformly random member. The individual reversal probabilities are identical in the two populations. Each has mean one reversal per specimen. The group law remains fixed within an episode. No independent reversals across links are assumed.

## How the pair scores are learned

[Training](train.py) uses 16 links and panels of nine. Each proposed history draws one of four structures with equal probability and relabels the links uniformly. These are one persistent pair, three disjoint pairs, a five-edge cluster on five links and twenty random distinct pairs. Independent exponential weights are normalised on each structure. Either parity is equally likely. History lengths are uniform from one to nine.

Each panel samples nine distinct links uniformly on a fresh specimen. A multiple hit resolves the parity, so we skip histories where this already happened. On one further random panel, for every one of its 36 internal pairs we record two labels.

* Did both members of this pair reverse?
* Did any two or more links on this panel reverse?

These observations teach the scorer without labels for the correct action. The second output predicts an outcome of a random panel conditional on including the candidate pair. Pairs sharing a panel are correlated training rows. The panel label is shared by all 36 and only one pair at most has the first label in training.

| Data | Proposed histories | Kept histories | Pair rows | Positive pair labels | Panels charged | Individual readings |
|---|---:|---:|---:|---:|---:|---:|
| Training | 160,000 | 118,349 | 4,260,564 | 5,704 | 793,002 | 7,137,018 |
| Validation | 24,000 | 17,854 | 642,744 | 868 | 119,365 | 1,074,285 |

These costs include panels up to the first double on rejected histories. Simulated future draws after a stop are excluded. The same data are reused for both representations and all initialisations. Training costs are separate from deployment.

### Inputs

For a pair, count earlier panels in each of the following eight categories. A blank has no visible reversal. There are no earlier panels with more than one hit.

| Bin | Visible result on the panel | Number of candidate links inspected |
|---:|---|---:|
| 0, 1, 2 | Blank | 0, 1, 2 respectively |
| 3, 4, 5 | Single reversal outside the pair | 0, 1, 2 respectively |
| 6, 7 | Single reversal inside the pair | 1, 2 respectively |

The individual-count model has six inputs. For each of two links retain its number of inspections and observed reversals. Sort the two records by hit count and then exposure. Append the total number of panels and of single-hit panels. This representation cannot tell whether a clear reading was on the same specimen as a reversal elsewhere.

### Fitting and deployment

Each network has 24 hidden ReLU units and two logistic outputs. Adam runs for 3,500 updates on batches of 1,024 pairs sampled with replacement. We minimise summed binary cross-entropy. Every 100 updates, both validation losses are measured. For each representation the least combined loss across three seeds and all checkpoints selects the fit. The [six runs](data/model.json) include the selected weights per seed and validation curves. Joint seed 1 at step 2,900 and individual seed 0 at 3,200 won.

We round logits to millionths for ranking, with uniform random ties. The [compiler](deploy.py) evaluates the frozen networks on possible inputs and exports lookup tables for the [experiment](evaluate.cpp). The chooser scores all 4,950 pairs. Calculation cost is separate from measurement cost. It can force a pair on nine predetermined specimens. The other 49 slots are filled uniformly among the other 98 links. Uniform panels are used elsewhere.

## A shared six-panel history

Start with a persistent pair firing half the time. Of 8,192 potential histories of six uniform panels, 3,491 had no earlier double. For each of these we assessed one choice, holding the entire history fixed across policies. The chance of catching a double on the next specimen is half of 24/97, 1/2 or 1 respectively if zero, one or both true links were chosen as the two reserved positions. These are inclusion probabilities for the random completion, multiplied by the chance of firing. This calculation uses the true pair only for evaluation.

| Method | Both hidden links chosen | Chance of observing a double | After shuffling |
|---|---:|---:|---:|
| Joint, panel output | 984 | 30.52% | 30.22% |
| Joint, pair output | 1,347 | 33.18% | 32.62% |
| Individual, panel output | 1,348 | 33.10% | 33.10% |
| Highest hit counts | 1,240 | 32.30% | 32.30% |
| Explicit compatibility | 1,352 | 33.23% | 32.86% |

For the shuffle control, exchange the inspection records of links with zero hits and equal exposure counts. This preserves each individual summary and every panel's size and visible reversal. It can destroy consistency with the true pair. The change in detection probability for the joint pair output is 0.56 percentage points with a paired standard error of 0.08 points. Its advantage over the individual network on the original histories is only 0.08 points with standard error 0.11 points. The primary panel output performs worse on this task. [Recorded histories](data/histories.csv.gz) · [Choices](data/common.csv.gz)

## Closed-loop comparison

Each method now receives only the results of its own earlier requests. Every method gets the same potential specimens, random completion order and random tie seed for a given episode. We charge the first observation, all further 51-link panels and the final panel. All policies stop immediately on a double or when nine singles become unreachable. Otherwise they use 29 specimens. The [guarantee](safety.md) explains the test. Error rates on finite samples can exceed the probability bound in individual rows.

Each of the eight families supplies 2,048 independently generated episodes per parity. The second family replaces the persistent pair with a uniform pair on 5% of specimens. Three pairs have weights 60%, 30%, 10%. The seven pairs share one centre and equal weights. The matching has 50 disjoint equally likely edges. The fresh uniform pair is chosen from all 4,950. The last two families have a fixed group of four and of 100 respectively. All locations are randomly relabelled.

The compatibility rule assumes one persistent pair firing with probability one half. A candidate must meet every one-hit panel in exactly the observed position. Each blank panel touching at least one of its links halves its likelihood. Prefer the consistent candidates with the fewest such blanks. If none remain, use hit counts. This is an informed benchmark with a specialised assumption. The frequency rule maximises the sum of observed hits at the two links.

| Mean panels on even episodes | Uniform | Joint, panel | Joint, pair | Individual | Frequency | Compatibility |
|---|---:|---:|---:|---:|---:|---:|
| One pair | 7.534 | 5.318 | 5.254 | 5.325 | 5.413 | 5.264 |
| 5% replacements | 7.450 | 5.597 | 5.559 | 5.621 | 5.717 | 5.514 |
| Three pairs | 7.792 | 6.481 | 6.488 | 6.290 | 6.365 | 6.321 |
| Shared centre | 7.444 | 5.988 | 6.066 | 5.998 | 5.960 | 5.938 |
| Fixed matching | 7.490 | 7.563 | 7.564 | 7.588 | 7.597 | 7.598 |
| Fresh uniform pair | 7.801 | 7.780 | 7.737 | 7.817 | 7.756 | 7.746 |
| Four together | 5.516 | 5.320 | 5.335 | 5.347 | 5.327 | 5.336 |
| All together | 19.110 | 19.110 | 19.110 | 19.110 | 19.110 | 19.110 |

The mean even saving of the primary joint method relative to uniform was 0.873 panels with paired standard error 0.027. Relative to the individual model it used 0.008 more panels with standard error 0.013. For the one-pair case it saved 2.216 panels versus uniform with standard error 0.108. On odd episodes no double can occur. The means were all between 28.98 and 29. The comparison across both parities uses an equal mixture of these eight chosen families.

[All counts and paired standard errors](data/results.csv) · [Decisions](data/closed.csv.gz) · [Aggregate results](data/summary.json)

Pair identifiers in the compressed decisions are zero-based indices of the lexicographically ordered unordered pairs of links 0 to 99. Each observation in the common-history file is a string of 100 symbols with 0 for unread, 1 for clear and 2 for a reversal. The complementary-panel study has its own [methods and results](selection.md).
