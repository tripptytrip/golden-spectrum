# GS79 · One group out of 924

[**Interactive replay**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.24.0/explore.html) · [**Nine-page paper**](selection.pdf) · [All 32 groups](data/groups.csv) · [Training](train.py) · [Lean](lean/Selection.lean) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.24.0/gs79.zip)

**The selector found every useful six-way relationship without scoring the 924 candidates. All 32 measure the same hidden parity.** From the archived answers to twelve questions it read twelve single counts and 35 pair counts. It then requested one aggregate on six questions. A single majority bit was sufficient to identify the optimal first question.

| Always take | Choose one | Choose one | Choose one | Choose one | Choose one | Leave out |
|---|---|---|---|---|---|---|
| 1 | 2 or 3 | 4 or 5 | 6 or 7 | 8 or 9 | 10 or 11 | 12 |

Select **1, 2, 4, 6, 8, 10**. Count how many of the 507 reports contain an even number of yes answers on these questions, including zero. The counts are **270 in A and 238 in B**. Choose 8 if there is an even majority and either 1 or 5 otherwise. These choices apply to the [original two archives](data/live.txt). Each of the 31 substitutions gives the same decision.

Open the downloaded HTML locally. Remove 2, then add 3. Next remove 1 and add 12. The first change preserves the distinction and the second loses it. Switch between the two 48-condition tasks to see what breaks at the boundary.

## What was learned

We trained two shared ReLU units by discrete search using **5,892 whole-group labels** on 192 matched examples at orders three and four. Each label reports whether two historical counts differ. We supplied the max pooling, a constant reference column, the correction for the calibration process and a rule for building groups from the learned pair comparisons. No training label specifies the block of any question. The order-six construction and one previous successful choice were known from GS78. This study tests recovery and transfer under an informed design.

The [only exact pair of filters](data/fit.txt) within our finite search flags an edge when three times the magnitude of its clean signed product sum exceeds the number of rows. The [decoder](select_group.py) compares each question to one representative per block, beginning with the reference. The first representatives outside the reference block give the chosen set. It receives no target order, hidden rows or test labels. A simple half threshold also succeeds on the original example and all its renamings, then misses ten of the 256 fresh cases.

The archive contains every clean binary pattern and each of its one-bit changes, once each. Patterns are distinct and at distance at least three. All guarantees and request counts assume this model. A request is for one aggregate of the archive. The cost of gathering and processing reports is separate.

## What is proved

* [Pages 3–5](selection.pdf#page=3) consider two distinct tables on at least 2t questions with identical observed counts through order t − 1, where t is at least three. If each has **fewer than 3 × 2^(t − 2) conditions**, the fitted rule recovers exactly all distinguishing groups of size t. Any one of them separates the tables by a sign. At most two tables can share all those lower-order observations.
* The proof recovers the parity construction from the agreement assumption. The minimum and gap for combinatorial trades are established results. See [Ghorbani and colleagues, Lemmas 4 and 12](https://arxiv.org/pdf/1810.02296#page=6). We give a direct argument and use it to explain the learned threshold. The supervision follows the [multiple-instance learning](https://www.sciencedirect.com/science/article/pii/S0004370296000343) setting. No priority claim is made for those underlying results or methods.
* At **48** conditions for order six, two tasks can present identical singles and pairs but require disjoint choices. Each task still has two sides with identical counts through order five. The two tasks can differ from each other on triples. No rule restricted to singles and pairs can guarantee a successful choice in both.
* For the **39-condition case**, [exact enumeration](certificate.py) proves that even the complete single and pair counts leave just two possible tables. This stronger fact is specific to that example. It uses all 66 pairs. The selector itself uses 35. The independent [live replay](live.py) recomputes the opening costs before requesting the selected bit. It assumes a best possible continuation after the table has been identified.

## Evidence and controls

The [plan](plan.md) and [test design](test-plan.md) record the intended comparisons. The fit, reader and input generator are listed in [frozen.sha256](frozen.sha256). The generator for the reserved examples and the selector run separately. The [proposal file](data/proposals.jsonl) was saved before evaluating the six-way counts. The [histogram audit](audit.py) independently checks all groups for the three GS78 cases and the two boundary tasks after selection. The live test reads each requested single and pair directly from reports on demand. Without any six-way observation, even access to all 1,585 lower-order tables cannot distinguish the two sides.

| Trial | Useful first choice | Entire family correct |
|---|---:|---:|
| Renamings and flips of the 39-condition example | 256 / 256 | 256 / 256 |
| New paired systems at orders 5–8 inside the guarantee | 256 / 256 | 256 / 256 |
| Matched table pairs below the limit in the six-question census | 8,040 / 8,040 | 8,040 / 8,040 |
| Further systems outside the guarantee with the optional retry | 243 / 256 | 242 / 256 |

[Main results](data/results.csv) · [Control totals](data/score.txt) · [Census](data/census.txt) · [Audit](data/audit.txt) · [Two-table certificate](data/certificate.txt) · [Further trial](data/retry.csv)

The 256 renamings share one underlying system. The fresh test compares partitions against the generator and directly measures the chosen groups. The census enumerates all 90,160 admissible clean tables with four to six rows on six named questions. It was a follow-up without any planted partition. These experiments measure the ability to find differences. Most have no requirement on which diagnostic opening wins.

The earlier four-way example initially caused an abstention. The [follow-up](extension.md) applies the same network to conditional counts derived from triples, now using the requested order to detect a size mismatch. It recovered the four-way case and the two boundary cases used in development. In 256 new harder tests it raised the number of successful choices from 218 to 243 with 12 abstentions and one incorrect choice. The [failure](data/retry.txt) motivates a separate certification test before spending a higher-order request.

## Reproduce

From this directory on Linux with Bash, Python 3.10 or newer and GNU core utilities, run the following. The replay and training use the Python standard library only.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
bash replay.sh --train
~~~

Quick mode reproduces all 517 frozen proposals using only low-order counts, the independent histogram audit, the enumeration proof and the viewer. Full replay regenerates the reserved inputs, census, opening costs, transfer trials and conditional retry. Training mode additionally refits the model and compares both training and weight files. JSON arrays use one-based question numbers with zero reserved for the reference. The third record in each JSONL file is the target. CSV IDs begin at zero.

For the [ten Lean checks](lean/checks.txt), run `bash lean/check.sh` using the [pinned toolchain](lean/lean-toolchain). These check arithmetic implications, the representative procedure assuming an exact edge test, the one-bit separation and parts of the structural proof. The paper gives the remaining mathematics. The checks do not verify the implementation, training or numerical enumeration.

To rebuild the paper compile [selection.tex](selection.tex) twice with pdfLaTeX. The offline viewer is rebuilt with `python3 build.py data explore.html`. Run `node browser.cjs` with Playwright Core and Chrome for the [browser checks](data/browser.txt). The browser recomputes the chosen measurement from the two archives and uses saved audit positions to illustrate the full grid. The conditional retry examples replay the saved outcomes.
