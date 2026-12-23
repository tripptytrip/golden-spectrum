# GS76 · Which measurement should we ask for next?

[Seven-page working paper](network.pdf) · [Download the interactive reader](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.21.0/explore.html) · [Follow-up scores](data/fresh.txt) · [Per-panel results](data/fresh-scores.csv) · [Independent cost checks](data/audit.txt)

**A network trained on parts of a projective plane learned to choose measurements on unfamiliar diagnosis problems.** On 48 fresh synthetic panels its final version used 11.18% fewer reports than the best fixed order with early stopping. Its advantage over a strong adaptive rule, information gain, was 1.59%. Every policy identified all 39,960 allowed cases. The exact consistency rule supplies that guarantee.

In [GS75](https://github.com/tripptytrip/golden-spectrum/tree/v0.20.0/gs75) we had to discover the geometry. Here the possible answer patterns are supplied. We have to identify **one hidden row** using as few questions as possible on average. The networks never receive the true row or any unasked measurement. The GS75 bounds for reconstructing the entire plane concern a different task.

## Which variables matter?

The full decision state is the set of unused tests, the remaining rows grouped by zero or one disagreement, whether a gap is still possible, and the known answers those rows would give. That state permits [exact optimisation](network.pdf#page=2). We taught a much smaller scorer to rank each question from a summary.

| Inputs per candidate question | Information available | Mean requests on 48 fresh panels |
|---|---|---:|
| 12 | Immediate split, error allowance, information gain, expected eliminations and chance of stopping | 5.309 |
| 12, wider network | The same inputs with 1,050 fitted coefficients per model | 5.349 |
| 36 | Add the remaining distances between pairs and which pairs this question separates | 5.253 |
| 42 | Add the quality and diversity of the possible follow-ups, 1,056 fitted coefficients per model | **5.227** |
| Full state | Exact adaptive minimum under the scoring distribution | 5.166 |

Each learned policy averages the scores from three initialisations. The final policy beat information gain on 45 panels, lost on three and equalled the exact minimum on three. It beat the 36-input version on 37, tied on three and lost on eight. The [first 24 panels](data/results.txt) were inspected before adding the follow-up variables. Only the [subsequent 48 panels](data/fresh.json) are fresh for that comparison.

**There is a demonstrable limit.** After a marked gap on question 10 of panel random11, questions 1 and 8 have identical values on all 42 inputs. Yet starting with 1 costs 328 requests across the remaining 70 records even with optimal continuation. Starting with 8 costs 322 and is uniquely optimal. No shared function of those 42 inputs can distinguish the two choices. [Both examples and their exact costs](network.pdf#page=4).

## What transferred to the cooler example?

We reused a six-report reader from an earlier study of a hydraulic rig. Each setting has a different ideal signature. Every two signatures differ in four places. Allow one wrong report and one different marked gap. Stop as soon as only one row disagrees at most once.

| Setting | Expected reports |
|---|---|
| 3%, near failure | 110000 |
| 20%, reduced efficiency | 001100 |
| 100%, full efficiency | 000011 |

* On the **129 ideal records**, the 36-input policy and the later 42-input policy each used exactly 484 requests, matching the existing optimum. The best fixed order for this distribution took 544.
* On the **1,449 stable cycles**, the original panel failed to protect twelve cycles across all 43 damage scenarios. The earlier exploratory revision passed all of them. Its clean average was 2.669 requests. Each cycle is one measurement record, and the 43 trials are variants of that record.
* On the **756 potentially unsettled cycles**, 47 decisions were wrong before adding any extra damage. Cycles 611 and 733 both gave 110000 at 90 bar with different underlying settings. Their [within-cycle temperature changes](data/contrast.csv) differed. The timing information was unavailable to the network.
* This is a replay of previously analysed data from one rig. The network had no hydraulic training examples. The sensor definitions and calibration did use the rig. We have no prospective validation, live deployment, acquisition-time measurements or power measurements.

The application is most plausible where taking a measurement is expensive and many test panels must be handled. When one fixed panel already has a small exact decision table, it is sensible to use that table. Feature computation, neural inference and exact optimisation each have costs outside these report counts.

## Protocol

* [Initial plan](plan.md) and [follow-up](followup.md) are local records without an external timestamp. The first study used 32 subpanels of the completed order-three plane. We sampled 8,957 decisions with unequal optimal costs and 42,207 question options. Training targets come from the complete finite decision problem.
* For each possible state, give equal weight to every clean, one-flip, one-gap or distinct flip-and-gap record. All panels have minimum pair distance at least four. Test scores average panel means equally. Simultaneous damage gets a large weight here. Actual failure rates were not estimated.
* Held-out random panels have ten tests and six to nine states. Distinct fingerprints from the sorted distances and sorted minority counts exclude identical panels up to row and column renaming and bit inversion. These examples can share local decision patterns. The full GS75 panel is related to training, and the [later revisit](data/revisit.csv) is exploratory.
* In the 12-point GS75 identification task the final system used 11,548 requests on 1,884 damaged or clean records. The exact minimum is 11,547. The result is specific to this distribution. It concerns a single unknown point in a known incidence table.

## Reproduce

Use Bash, Python 3.10 or later and GNU tools. Quick mode uses the Python standard library. Full scoring and training also require NumPy, tested with version 1.26.4 on Linux. Leave assertions enabled.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
bash replay.sh --train
~~~

Quick mode independently enumerates the explicit reports for four panels, checks both input collisions and rebuilds the viewer from trained weights. It uses a separate pure Python implementation for inference on the cooler, plane and two fresh panels. Default mode replays every saved policy. Training mode fits all twelve models again and compares the scores. Floating-point differences between platforms may change fitted weights and closely tied rankings.

| Files | Contents |
|---|---|
| [core.py](core.py), [panels](data/panels.json) | Generators, exact recursion, immediate and pair summaries, follow-up variables |
| [train.py](train.py), [first models](data/models.json), [follow-up models](data/extended.json) | Training, standardisation, weights and seeds |
| [evaluate.py](evaluate.py), [extra.py](extra.py) | Fixed and adaptive comparisons, new panels and exploratory revisits |
| [audit.py](audit.py), [build.py](build.py) | Explicit-record optimisation and standard-library model replay |
| [rig.py](rig.py), [rig input](data/rig.csv), [initial replay](data/rig-scores.csv), [later replay](data/rig-extended.csv) | Aggregated measured signatures and all 43 damage cases per cycle |
| [browser.cjs](browser.cjs), [browser check](data/browser.txt) | Optional Chrome check over 129 cooler cases at each of three viewport widths |

For the viewer run `python3 build.py data explore.html`. The optional browser check uses `node browser.cjs /path/to/playwright-core` and accepts a Chrome path via `CHROME`. Compile [network.tex](network.tex) twice with pdfLaTeX for the paper.

## Prior work and data credit

The learning task is a form of active feature acquisition. For an information-based neural approach see Covert and coauthors, [Learning to Maximize Mutual Information for Dynamic Feature Selection](https://proceedings.mlr.press/v202/covert23a.html), ICML 2023. Our score labels use excess report counts under a finite error model. No claim of priority.

Hydraulic observations derive from Nikolai Helwig, Eliseo Pignanelli and Andreas Schütze (2015), [Condition monitoring of hydraulic systems](https://doi.org/10.24432/C5CW21), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The modified data in this release are grouped binary reports and two temperature changes, with their labels and derived results. The earlier GS31 calibration fits ranges to stable cycle means at three accumulator pressures, withholding the fourth. Two channels vote for each state. The revised selection imposes separation of all three training ranges per selected sensor. The grouped inputs retain the joint frequencies needed to reproduce the simulated queries.

The study replay starts from those grouped inputs. Earlier GS31 and GS32 exports are outside this release. Given those exports, `python3 rig.py --aggregate predictions.csv rig.csv` regenerates the counts and `python3 examples.py predictions.csv seconds.csv contrast.csv` regenerates the two timing examples. The latter source stores one-second averages in units of 10⁻⁸ degrees Celsius for TS4.
