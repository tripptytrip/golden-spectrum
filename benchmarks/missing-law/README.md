# Can a network tell when the right explanation is missing?

23 December 2026 · Applied follow-up to [the GS80 measurement benchmark](https://github.com/tripptytrip/golden-spectrum/tree/e00b6d8a74c14b1ab7ea69fd808c1323a85c2ea2/benchmarks/gs80) · Synthetic experiments

**The network recognised familiar gaps much better than new ones.** Give it two possible growth laws and it flagged 73% of cases where the missing answer was a law it had seen during training. For unfamiliar exponents it flagged 28%. A simple check of how much the fit improves with a free exponent reached 59% on those unfamiliar cases.

The strongest result concerns **which measurement could change the answer**. We constructed systems that agree on every available reading and diverge later. Under an explicit doubling assumption we can prove exactly how many new readings are necessary. In a lower-noise test, one reading at half the target plus a simple check reduced prediction error on hidden changes by 56%. In the noisier test it increased error.

[Worked example and proof](doubling.md) · [Methods and calibration](methods.md) · [Main results](data/summary.json) · [Quick verification](verify.py)

## Another reading or another hypothesis?

The [earlier benchmark](https://github.com/tripptytrip/golden-spectrum/tree/e00b6d8a74c14b1ab7ea69fd808c1323a85c2ea2/benchmarks/gs80) exposed a problem. Two candidates can both be wrong, yet collecting more measurements can make one look convincing. We trained a new network to ask for a broader search before accepting either candidate. Research Loop still judges which of the original laws, if any, it can name.

We started with power growth, exponential growth and exponential growth in area. A question offers only two of these. The network sees how each fitted candidate disagrees with the data. It receives neither a third fit nor the true law. At the first decision it has measurements at seven initial settings plus 64 and 128. It may get 96 next. The independent check at 192 plays no role in any decision.

### Detection with the same data for each method

Count an alarm if the method signals at either of the two possible decisions, even if a live run would stop earlier. The first three methods have separately calibrated thresholds with a 1% false-alarm budget under the simulated conditions. Research Loop's own “none fits” uses its existing decision thresholds.

| Truth | Cases | Network | Poor fit of both | Gain from free exponent | Research Loop |
|---|---:|---:|---:|---:|---:|
| One candidate is right, so alarms are false | 6,000 | 0.48% | 1.00% | 0.72% | 1.43% |
| Familiar third law | 3,000 | **73.47%** | 52.43% | 63.17% | 59.43% |
| Unseen exponent | 2,880 | 28.44% | 47.47% | **58.89%** | 54.62% |
| Exponent only 0.01 from a candidate | 1,200 | 0.92% | 1.25% | 0.83% | 1.17% |
| Growth slows after 32 | 720 | 21.25% | 20.56% | 22.92% | 25.56% |

On the planned familiar-law comparison, the network found 646 cases missed by the poor-fit check and missed 15 that it found. The difference was **+21.03 percentage points** with a paired 95% bootstrap interval of +19.63 to +22.47. On the unseen exponents the network trailed the free-exponent check by **30.45 points** with an interval of 29.06 to 31.81 points behind. The intervals describe variation across test cases with weights and thresholds held fixed.

This distinction persisted even with cleaner readings. With twenty lower-noise repeats, the network detected 1,484 of 1,500 familiar omissions and only 534 of 1,440 unfamiliar ones. At exponent 2.5 across both noise regimes it detected 320 of 960 while the free-exponent check detected 869. Tiny departures were almost invisible to every method.

### What actually happened when the experiment could stop

An alarm asks for a wider search. In its absence the policy keeps a stable Research Loop declaration. Otherwise it measures 96 if available, then repeats the decision and abstains if unresolved. Each row below describes the network paired with that policy. The last two columns show incorrect declarations under two alternative policies on the same questions.

| Truth | Widen search | Correct name | Wrong name | Abstain | Wrong with native alarm | Wrong without alarm |
|---|---:|---:|---:|---:|---:|---:|
| Present | 25 | 3,996 | 6 | 1,973 | 6 | 6 |
| Familiar omission | 2,184 | 0 | 205 | 611 | 435 | 448 |
| Unseen exponent | 800 | 0 | 605 | 1,475 | 680 | 691 |
| Near match | 10 | 0 | 806 | 384 | 811 | 811 |
| Slower growth after 32 | 153 | 0 | 131 | 436 | 143 | 146 |

Here “wrong” means the named law differs from the generator. A near match can still make an accurate prediction. An alarm earns no credit for naming the truth. Among **1,941 initially inconclusive questions with the truth present**, eight raised an immediate alarm and twelve raised one over the whole path. Confusion alone rarely triggered the network on this sample.

With familiar omissions the network requested the third setting 678 times against 880 for the native alarm. Counting every repeat, those policies consumed 326,952 and 329,888 runs before confirmation. Giving every alarm its own fresh check adds 32,464 and 26,976 runs respectively. The network was then slightly more expensive. [All counts and costs](data/summary.json)

### Did broadening the search help?

On each actual network alarm we fitted a supplied continuous family ranging from exponent −0.5 to 3. The original competitor was the better of the two candidates, also refitted on the same settings. Predictions were recorded before scoring against the new mean log reading at 192. Each row is restricted to alarms. The medians are absolute errors in natural log units.

| Truth | Forecasts closer after widening | Worse | Median before | Median after | Recovered exponent within 0.1 |
|---|---:|---:|---:|---:|---:|
| Present, false alarms | 7 / 25 | 18 | 0.497 | 0.817 | 0 |
| Familiar omission | 2,090 / 2,184 | 94 | 2.757 | 0.233 | 1,163 |
| Unseen exponent | 756 / 800 | 44 | 3.038 | 0.310 | 516 |
| Near match | 1 / 10 | 9 | 0.166 | 0.622 | 0 |
| Slower growth after 32 | 128 / 153 | 25 | 0.391 | 0.107 | No single exponent |

There were no ties. For unseen laws **94.5% of alarms** led to a better forecast, but those successes covered only **26.25% of all 2,880 unseen cases**. In 52 of the 153 slower-growth alarms the chosen exponent hit the edge of its allowed range. Prediction can improve while the actual mechanism remains unidentified.

## What did the network learn?

A fresh experiment used the frozen weights, new calibration draws and 11,520 new questions. One simple rival was told the formula for the third law and directly compared it with the better of the offered pair. The two combinations each divided the 1% false-alarm budget equally between their components. Counts give alarms at either look with no early stopping.

| Truth | Cases | Network | Explicit third law | Free exponent | Network or free | Third or free |
|---|---:|---:|---:|---:|---:|---:|
| Present | 4,800 | 24 | 27 | 33 | 30 | 27 |
| Familiar omission | 2,400 | 1,766 | 1,768 | 1,543 | 1,715 | 1,669 |
| Six new exponents | 3,600 | 994 | 952 | 1,859 | 1,871 | 1,854 |
| Slower growth after 32 | 720 | 176 | 145 | 172 | 232 | 194 |

The network and explicit third-law check both found 1,694 familiar omissions. Another 72 were unique to the network and 74 to the explicit check. That is consistent with learning a specialised detector for familiar residual patterns. It does not identify the network's internal computation.

On six new exponents combining the network and free fit gained 24.36 points over the network alone, but only 0.33 points over the free fit alone, with a paired interval from −0.25 to +0.92. It cost 2.13 points against the network on familiar omissions. The clearest benefit appeared on the slower-growth curves. At the shared budget, 96 alarms came from both components, 69 from the network alone and 67 from fit gain alone. The combination reached **232 of 720** and improved 208 of those forecasts, while still missing 488 cases.

[Follow-up plan](followup-plan.md) · [Results and paired comparisons](data/additional.json) · [Case records](data/additional.csv.gz)

## When no alarm can work

Take any of the 6,000 systems with a correct candidate. Construct a second system by adding this term to its mean log reading

    log(2) × max(0, (x − 128) / 64)².

The observations coincide at every available decision setting. At 192 the second system has twice the original response under the same noise. In all 6,000 paired checks both versions gave identical network inputs and scores, alternative scores and forecasts. Exactly the same 29 pairs raised an alarm at either look.

The reason holds for **any** decision policy on these settings. Couple the measurement noise and any internal randomness. After identical observations it chooses the same next action, so the entire history and final decision remain identical. A detector with a 1% false-alarm rate on the original population has the same 1% detection rate on this altered population.

We then imposed one additional structural assumption. If doubling the input always acts by the same affine rule on the mean log reading, we can prove a minimum measurement count and design a challenge where the correct new reading reveals the blind spot. The [worked example](doubling.md) explains exactly why **88 can settle 176 when 96 cannot**, and why the trained detector still often missed the change.

## Scope and reproduction

This study uses synthetic growth data and one trained model. We supplied the candidate families, the expansion, the doubling relation and the choice of measurement. The learner can flag certain omissions. Autonomous invention of a law, performance on real data and the ability to learn the right measurement across systems remain open. This applied experiment is separate from the numbered Golden Spectrum proofs.

Run these commands from this directory. The short check uses only the Python standard library.

~~~sh
python3 verify.py
~~~

For a full CPU replay use the [pinned dependencies](requirements.txt) and Python 3.12. The tested environment used Linux and Python 3.12.3. The replay writes to a temporary directory and compares results byte for byte. Different numerical libraries and processors can change floating-point results.

~~~sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python replay.py --jobs 8
~~~

[Methods, assumptions and evidence guide](methods.md) · [Original design](plan.md) · [Evaluation plan](test-plan.md) · [Weights](data/model.json) · [Archived decisions](data/decisions.csv.gz) · [Full replay](replay.py)
