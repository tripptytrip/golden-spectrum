# Can a network learn a relationship that works at any distance?

26 December 2026 · Applied study following [learning where to measure](../learned-measurement/README.md)

**A network trained on chains of just one or two links learned a rule that works for every finite chain in a controlled model.** We checked the actual fitted weights in Lean. We also proved that an observer who can see only final answers needs exactly **44 short experiments** to certify that same behaviour under the stated memory assumptions.

[Try the network offline](explore.html) · [Proof and lower bound](proof.md) · [What fails under noise](noise.md) · [All six fits](data/model.json)

Save the HTML file and open it locally. Change a single comparison, switch between training conditions or try any of the 44 experiments. The page computes with the two selected sets of weights.

## The missing measurement at 88

In the [earlier growth problem](../missing-law/doubling.md), measuring at 88 could settle a question at 176. Suppose we can measure only at settings 33 through 80. The selected network previously chose 60. We let the same frozen network consider every smaller integer, follow its most confident prediction in either direction and repeat until it reached an available setting.

**176 → 88 → 44.** The intermediate 88 is a proposed setting. We need no reading there. The cost is 262 candidate scores instead of 48. The experiment checks which setting to measure.

| Selected learner | Direct choice correct | Repeated choice correct | Every step correct |
|---|---:|---:|---:|
| Original one-step controls | 78 / 78 | 78 / 78 | 78 / 78 |
| Original two-step gaps | 0 / 8 | 8 / 8 | 8 / 8 |
| New tests at depths 1 through 5 | 19 / 80 | 80 / 80 | 80 / 80 |
| New tests at depth 6 | 1 / 16 | 16 / 16 | 1 / 16 |

All three fits and a fitted line recovered the eight gaps with repetition. We supplied the search, repetition and stopping rule. No depth or multiplier was passed to the search. The [new grids](plan.md) start from each odd setting from 33 through 63 and multiply it by a power of two.

The last row exposes a problem with scoring only the destination. For 2,240 the selected network went through 1,119, 559, 279, 139 and 69 before reaching 35. Exact halving visits 1,120, 560, 280, 140 and 70. Another fit missed all sixteen final settings at this depth. [All routes](data/routes.csv) · [Audit](data/audit.json)

## What two links teach that one leaves open

We removed the numbers entirely for a second experiment. Imagine a series of instruments. Some preserve the direction of a change, some reverse it and some have no reliable connection. Each neighbouring pair supplies four earlier comparisons, each reporting agreement or disagreement. **By design**, reliable pairs give four identical reports and unrelated pairs give a mixture.

The only teaching signal is whether the two ends agree on a fresh trial. An unrelated link starts a fresh fair sign. There is no label for the route, the intermediate answer or the rule. We supplied a reusable network with one scalar message. During deployment it can say **same**, **opposite** or **unknown**. Each chain begins at **same**.

| Training lengths | Correct transitions out of 48, by fit |
|---|---|
| One link only | 35, 35, 45 |
| One and two links | 48, 48, 48 |

A single link always starts from the same message. All six fits handled those 16 inputs correctly. A second link makes the learner deal with the consequences of its own first answer. All three longer-trained fits learned to keep the message after four agreements, reverse it after four disagreements and erase it on a mixture. Once erased, it stays unknown along that path.

Each fit used 409,600 examples and 24 hidden ReLU units. Training used continuous messages. Validation on the short lengths selected weights rounded to thousandths. At deployment the output is rounded at ±0.5. The [integer audit](data/transitions.csv) covers the three possible incoming messages and all sixteen reports. [Training design](training-plan.md) · [Code](train.py) · [Evaluation design](test-plan.md)

## From one chain to many possible routes

The [graph test](graphs.py) hid a signed matching among 144 possible comparisons between each pair of adjacent layers. We supplied the comparisons, a marked starting point, and a way to combine messages by summing and clipping. The network had to recover which of twelve settings at the far end was connected and in which direction, or leave all twelve unknown. The depths were 3, 8, 16, 32 and 64.

| Exact final answers | Connected | Path broken |
|---|---:|---:|
| Selected two-length fit | 640 / 640 | 640 / 640 |
| Explicit symbolic rule | 640 / 640 | 640 / 640 |
| Selected one-link fit | 0 / 640 | 0 / 640 |
| Only one round of propagation | 0 / 640 | 640 / 640 |
| Comparisons shuffled within layers | 4 / 640 | 570 / 640 |
| Unrelated reports allowed to agree by chance | 0 / 640 | 17 / 640 |

The trained rule also matched every intermediate vertex in all 1,280 clean graphs. [Results](data/graphs.json) · [Recorded answers](data/graphs.csv.gz)

## What the proof settles

For the selected rounded weights, [Lean checks](lean/Weights.lean) that the answer on any chain is the product of the local signs, with zero for a mixed report. On [graphs with consistent signs](lean/Graph.lean), after r rounds the known answers are precisely the vertices reachable in at most r informative steps.

The [44-test result](proof.md) assumes a deterministic, unchanging update with exactly three readable states and no other memory. Each trial resets to the same start, supplies a sequence of reports and reads only the final state. Two tests constrain the clear reports, then three per mixed report complete the check. The longest uses six links. Even arbitrarily long trials cannot reduce the count to 43. This is a verification cost, separate from training and unrelated to the setting 44 above.

## Where the evidence runs out

Four independent fair reports are unanimous one time in eight. That explains the last control. In a [follow-up simulation](noise.md) with 64 layers of comparisons, 21 independent probes per edge gave a 99.20% probability of recovering the entire graph when true links were error-free. At 1% raw error we needed extra protection. With 22 probes and seven readings per probe, stopping at the first disagreement would have saved 79.2% of readings on intact graphs under this design.

There is a deeper limit. Two populations can agree on the **entire distribution of every neighbouring pair**, with 99% agreement at each link, yet have opposite certainties about their endpoints. The [construction](noise.md) shows why more samples from those same separate pairs cannot resolve the ambiguity. A natural next experiment is to let a learner choose which observations to align on the same specimen.

## Reproduce

Run from this directory. The quick audit uses the Python standard library. The full replay needs the sibling [learned-measurement](../learned-measurement/README.md) directory. It retrains the six new fits and compares the generated evidence with the archive in a temporary directory.

```sh
python3 -B verify.py
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -B verify.py --full
bash lean/check.sh
```

Reference run on Linux with Python 3.12, [pinned NumPy](requirements.txt) and Lean 4.35.0. Floating-point training can vary by platform. The exported integer checks are exact. Lean checks the mathematical statements, including the supplied weights. The simulations and fitting are checked separately. [Lean output](lean/checks.txt) · [Initial design](design.sha256) · [Frozen weights and tests](frozen.sha256) · [Evidence hashes](evidence.sha256)

For the optional viewer check run `node browser.cjs /path/to/playwright-core` with Chrome installed. Set `CHROME` to override its executable path.
