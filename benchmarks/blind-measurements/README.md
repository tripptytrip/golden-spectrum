# Can a network choose what to observe without knowing the reversal rates?

26 December 2026 · Applied study following [joint measurements](../joint-measurements/README.md)

**Yes, in two controlled experiments.** A network trained on 16 links used the history of which links were observed together to choose what to inspect next on 100 links. It received no individual probabilities, no unobserved outcomes and no correct-action labels. One of its choices has a proof for every even system size.

[Try the frozen network](explore.html) · [What it learned](selection.md) · [Training and results](methods.md) · [Error guarantee](safety.md) · [Weights](data/model.json)

Save the HTML and open it locally. Select **Reshuffle panels**. The visible reversal and every individual count stay the same. Watch the network change the next measurement. Switch to **Counts only** and repeat.

## What the learner discovered

Imagine a hidden pair that sometimes reverses together. On one specimen inspect 50 links. On another inspect the other 50. Only one reversal is visible. Which 51 links should we inspect next?

The fitted network chose **the visible link and the entire opposite half**. A reversal tells us that the pair was active on that specimen. Every clear link read beside it can be ruled out. Every link inspected on the other specimen could still be the partner.

That set uniquely covers every possible pair with the fewest links. The [five possible scores](selection.md) prove the same choice works on any even number of links and for a persistent group of unknown size. This is a guarantee of coverage. The group still needs to fire on the next specimen to be detected.

On a uniform hidden pair firing half the time, the one-hit history occurred in 2,088 of 8,192 trials.

| Choice after that history | Chance of covering the pair | Double hits observed on the next specimen |
|---|---:|---:|
| Frozen network with joint history | 100% | 1,049 / 2,088 |
| Best rule with individual counts alone | 50 / 99 | 547 / 2,088 |
| Explicit compatibility rule | 100% | 1,049 / 2,088 |

Every method paid for the pilots. Across all 8,192 trials including early discoveries and less informative histories, the network found 3,966 witnesses and the direct count rule found 3,464. The network also resolved [98 constructed choices](selection.md) where all 98 candidate partners had identical counts.

The whole-panel test was a follow-up. We supplied the complementary pilots and a rule for turning pair scores into a panel. The initial pooling weakened the count-only model. We retained those results and added the stronger direct comparison above. [All seven families](data/controls.json)

## The original 29-specimen problem

Previously we assumed each of 100 links reversed 1% of the time. The [uniform-panel argument](../joint-measurements/sampling.md) already works for unknown unequal rates. We need the total number of reversals to average one, fixed endpoint parity, independent specimens and noiseless link readings.

We found room for learning inside the same optimal worst-case budget. On specimens 2 through 10 the network can choose **any two links** from past observations. Pick 49 others uniformly at random. On the remaining specimens choose 51 uniformly. A double hit immediately proves that the endpoints agree. Otherwise count single-hit specimens. Nine or more in 29 means disagreement. Fewer means agreement.

The [error bound](safety.md) is below 1% for either endpoint type, even with an unhelpful choice of pair. A tenth unrestricted two-link choice can break that guarantee under the same decision rule. The proof protects the measurement schedule. We trained the learner to find evidence sooner.

| Policy | Total panels on 32,768 episodes | Errors | Mean panels on even episodes with one persistent pair |
|---|---:|---:|---:|
| Uniform | 618,646 | 253 | 7.534 |
| Joint network, primary output | 604,390 | 164 | 5.318 |
| Joint network, pair output | 604,294 | 163 | 5.254 |
| Individual-count network | 604,268 | 153 | 5.325 |
| Highest hit counts | 604,575 | 167 | 5.413 |
| Explicit compatibility rule | 603,718 | 154 | 5.264 |

The primary network saved **29.4%** on the persistent-pair even cases and **2.3%** overall versus uniform selection. On odd populations almost all 29 specimens are needed. The joint network had no overall advantage over the individual-count model. On a fresh random pair each time, there is no stable partner to learn. [Breakdown with uncertainty](methods.md) · [All decisions](data/closed.csv.gz)

## What remains assumed

The 29-specimen strategy and the complementary-panel demonstration are separate experiments. The latter needs no mean-one assumption for coverage but relies on a persistent group. The former permits arbitrary dependence among links with the stated aggregate constraint. Without any structural restriction two populations can give [identical answers on every proper subset](safety.md) and have opposite endpoints.

These are synthetic experiments. We supplied the representation, candidate pairs, ranking, budgets and stopping rules. The network learned scores from later observed results. A logical rule matches the strongest demonstration. We make no claim of a general neural advantage or literature priority.

## Reproduce

[Design](plan.md) · [Frozen test](test-plan.md) · [Follow-up](panel-plan.md) · [Stronger control](controls-plan.md) · [Lean output](lean/checks.txt)

Run in this directory. The quick recount uses the Python standard library. Full mode also needs NumPy and a C++17 compiler, with g++ as the default. It retrains the six fits, compiles the scorers and regenerates the saved results in a temporary directory.

```sh
python3 -B verify.py
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -B verify.py --full
bash lean/check.sh
```

The reference replay uses Linux, Python 3.12 and the [pinned NumPy](requirements.txt). Floating-point training can vary across platforms. Lean 4.35.0 checks the exported joint model on all five pair types, the selection implication and numerical risk certificates. Training, the probability reductions and the interpretation of the observations are outside Lean. The optional viewer test uses `node browser.cjs /path/to/playwright-core` with Chrome installed.
