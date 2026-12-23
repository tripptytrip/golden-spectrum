# GS80 · When should a network ask?

[**Interactive replay**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.25.0/explore.html) · [**Ten-page paper**](evidence.pdf) · [220 triples](data/triples.csv) · [Weights](data/weights.json) · [Lean](lean/Evidence.lean) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.25.0/gs80.zip)

**One additional bit suffices to choose a useful six-way measurement in the GS79 boundary case. The same evidence can leave the full list unresolved.** A network with four fitted threshold units learned when to ask and when to stop. It trained on smaller systems, at orders four and five only.

## Try it

Open the downloaded HTML in a browser and choose **Archive III**. In the first tab, ask for a bit. Switch to the second tab and try the same observation. Now the learner needs a second bit. A deliberate distraction leaves its decision unchanged.

A matched partner is a different clean table whose historical counts agree on every group of up to five questions. A useful group of six gives different counts on the two sides. All tasks here begin with the same 78 single and pair counts for the 48-condition example. Both calibrated archives have 624 reports.

The learner chooses questions **1, 2 and 3**. It asks whether more than half the reports have an even number of yes answers among them. It receives only the comparison bit.

| Answer | Observed even count | Choose a group containing | One valid group |
|---|---:|---|---|
| No | 256 | 1 | 1, 2, 4, 6, 8, 10 |
| Yes | 480 | 12 | 2, 4, 6, 8, 10, 12 |

In the first row 12 can also work. In either row choose one from each of the pairs 2–3, 4–5, 6–7, 8–9 and 10–11. For the goal of finding one valid group there is no reason to ask again. For the full list after a negative response, ask about 2, 3 and 12. Together the bits identify which endpoint is valid or whether both are. Each endpoint gives 32 groups.

## Four different budgets

| Goal | Smallest worst-case extra evidence | How established |
|---|---|---|
| Choose one useful six, given a partner | One bit on three questions | Learned policy and lower bound |
| List every useful six, given a partner | Two bits from triples | Learned policy and lower bound |
| Recover the list with one cell count, given a partner | One four-way count | Separate calculation and exhaustive check |
| Verify that a partner exists, with exact triple measurements | Ten triple counts | Separate verifier and counterexamples |

The final six-way measurement is separate. We count aggregate requests. Acquisition of calibration reports, scoring candidates and training are outside this cost. A numeric cell response can convey more than one bit. For the four-way alternative, count reports giving **no, no, no, yes** on questions 1, 2, 3 and 12. Counts 24, 80 and 72 mean only 1, only 12 and either endpoint, respectively. [All 40 successful cells](data/cells.json) are stored as the question group, answer string and counts in the order either, only 12, only 1.

## Why this is exhaustive in the target case

Each clean table consists of distinct words with pairwise Hamming distance at least three. Each word and every one-bit change appear once. The [exact pair view](evidence.pdf#page=2) forces three equal slices by the first and last bits. The [classification](evidence.pdf#page=3) shows that if any partner exists, exactly two slices exchange parity classes and the third remains shared. There are six unordered matched pairs of tables, giving three possible useful families. The proof uses the minimum case of a combinatorial trade, also recorded in [Ghorbani and colleagues, Lemma 4](https://arxiv.org/pdf/1810.02296#page=6).

Of 220 possible triple queries, exactly ten are useful first observations. The [audit](audit.py) independently builds every target history and checks the frozen choices in 9,322 states, including every possible first reply. The same argument applies to the larger layouts of [page 2](evidence.pdf#page=2).

**Without the matched-partner assumption**, a single archive can fool the learned selector. The [verifier](certify.py) tests exact counts against a necessary and sufficient condition. In one valid case, ten alternative tables isolate ten distinct triple measurements. Each alternative agrees on every other triple and lacks a partner. In the other two cases five disjoint changes require five measurements in a certificate for the specified case. [Twenty explicit counterexamples](data/counterexamples.json) · [Bounds](data/certify.txt).

## What was learned

The original GS79 pair and one separating triple were known during design. A policy trained on [56 smaller layouts](data/training.json) uses a supplied graph of nonzero pair correlations, the known sign correction, a goal flag and pooling over questions. Its [two initial filters](network.py) score candidate triples from single and pair statistics. The other two units decide whether to ask and which questions to retain using feedback from queried triples. No high-order observations other than requested responses enter the trained policy. Exact optimal search supplies labels in training. The learned reader has no table of hypothetical systems at inference.

[Plan](plan.md) · [Frozen tests](test-plan.md) · [Training](train.py) · [Fit and ties](data/fit.txt) · [Committed decisions](data/decisions.jsonl) · [Independent scoring](score.py)

In 144 further layouts with 744 related synthetic tasks at orders six, seven and eight, the policy matched the optimal worst-case budget and made the correct final choice in all 8,688 decisions. It stopped immediately in 4,368. There are 144 additional decision records for the development example and all its variants, labelled layout zero. The tests include distracting, informative and repeated prior readings. They are correlated checks within the specified model. [Results](data/results.csv) · [Totals](data/score.txt) · [Feedback and goal controls](data/controls.txt).

The code assumes the stated family or the ordinary doubled controls. Its input format checks do not certify this promise. The third and fourth tabs demonstrate independent mathematical results. Neither trains a detector for arbitrary changes to the observation model.

## Reproduce

From this directory on Linux with Bash, GNU core utilities and Python 3.10 or newer, leave assertions enabled and run the following. All study and training scripts use the Python standard library.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
bash replay.sh --train
~~~

Quick replay recomputes the 48-condition histogram audit, optimal query sets, one-cell alternatives, verification counterexamples and viewer. Full mode regenerates transfer decisions, checks them against the reduced problem, directly measures the selected groups and repeats interventions. Training mode additionally refits the four units and checks the training and weight files. Question labels start at one. In the JSON file the task code begins with the shared slice, 0 for 00, 1 for 10 and 2 for 01, followed by the parity of the shared slice. The role labels first and last in the CSV refer to endpoints before randomisation.

Run `bash lean/check.sh` for the [eleven Lean checks](lean/checks.txt) using the [pinned toolchain](lean/lean-toolchain). They verify the finite decision predicates, local arithmetic and logic used in the bounds. Training, enumeration and the structural reduction of arbitrary compatible tables remain outside Lean. The paper and proofs are AI-assisted working drafts for independent review.

To rebuild the paper compile [evidence.tex](evidence.tex) twice with pdfLaTeX. To generate the offline reader run `python3 build.py data explore.html`. The optional `node browser.cjs` tests use Chrome and Playwright Core. [Recorded browser checks](data/browser.txt).
