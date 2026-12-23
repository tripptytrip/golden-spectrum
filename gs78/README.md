# GS78 · When does a decision need more evidence?

[Nine-page paper](transfer.pdf) · [Interactive experiment](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.23.0/explore.html) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.23.0/gs78.zip) · [Learned weights](data/weights.json) · [Lean](lean/Transfer.lean)

**A network trained on small diagnostic systems learned when to ask for a higher-order relationship. The same five nonzero weights worked on systems with up to 39 hidden conditions and 12 questions in the unrestricted tests.** It reached order six with every opening available.

## A concrete test

Open `explore.html` locally. Start on **Six** and step through orders 3, 4, 5 and 6. Switch between systems A and B. Both have 507 reports and all joint counts through order five agree. Among questions 1, 2, 4, 6, 8 and 10, the number of reports containing an even number of yes answers is 270 in A and 238 in B.

| System | Start with 1 | Start with 5 | Start with 8 | Best opening among all twelve |
|---|---:|---:|---:|---|
| A | 3,962 | 3,968 | **3,961** | 8 |
| B | **3,962** | **3,962** | 3,964 | 1 or 5 |

Each total counts the diagnostic requests over all reports, assuming optimal continuation. All lower orders are insufficient because these two systems have no optimal opening in common. [Construction and checks](transfer.pdf#page=7) · [All opening costs](data/openings.txt)

Select **Change the choice** in the replay. When every opening is available, pairs already suffice. Limit the choice to 4 and 5. The same evidence now leaves the opening undecided until order four. This is a different system with nine patterns. The order depends on the decision.

## The exact task

A panel has a finite set of clean binary patterns with pairwise Hamming distance at least three. Each generates one clean report and all possible single-bit changes. The reader sees historical counts on groups of columns. A count of order three, for example, states how often each triple of answers occurs together. A new diagnostic case costs one request per question.

For each allowed opening, compute its best possible total on each compatible table. The learner must report every opening that attains the minimum in **all** those tables, or request another level when the intersection is empty. The best continuation can depend on the true table. We are identifying a first action. Requiring the same subsequent policy without learning which table applies is a separate problem.

The underlying rows and error locations are absent from the main reader's working directory. [The interface](reader.py) gives the network access to the current counts through [a table enumerator](panels.py). This front end uses the known calibration model. It can be costly. We represent all unfinished transcripts and all available questions explicitly. No claim of training from unstructured data, faster computation than exact optimisation, or robustness to unknown noise is made.

## Training and interpretation

* [The plan](plan.md) and [transfer design](test-plan.md) are local records. The starting GS77 example and a four-way development case were known. We fixed the model before generating the 96 reserved random panels and 48 selected stress cases. The larger examples are follow-up searches.
* [Training](train.py) uses 214 pair views, 228 possible tables, 6–8 columns and 3–6 clean patterns. A separate solver supplies **rankings with ties** and common optimal choices. It supplies no numerical targets for hidden messages. Only eight of 5,564 training menus required more evidence.
* This is a quantised recurrent graph network. The first layer scores each possible question from the two answer branches, their report counts and child messages. We pool by maximum over actions. The second layer compares candidate and rival openings across all possible tables. It accepts a candidate at a nonnegative output. An empty acceptable set triggers the next order. The order index is absent from the inputs.
* [Discrete search](data/fit.txt) evaluated 6,561 ternary message rules by successive elimination. Six fitted. Given the sparsest one, nine of 4,374 comparison heads fitted. We chose the uniquely sparsest head. The selected weights implement the negative of a Bellman cost and test for a common optimal opening. The graph, finite weight space and pooling structure were deliberate design choices. This is supervised algorithm learning with strong structural assumptions.
* [The proof](transfer.pdf#page=4) explains why the rule transfers to arbitrary finite decision trees when all compatible tables are supplied and the model is correct. [Seven Lean declarations](lean/Transfer.lean) check the fitted recurrence, pooling and stopping rule. The formalisation takes the coefficients as given. It does not verify the Python code, the construction of all tables or fitting.

## Frozen transfer tests

| Main experiment | Archives | Decisions | Stop at 1 | Stop at 2 | Stop at 3 | Stop at 4 |
|---|---:|---:|---:|---:|---:|---:|
| Fresh, one possible error | 96 | 3,984 | 0 | 3,911 | 73 | 0 |
| Same tables, error free | 96 | 3,984 | 0 | 3,984 | 0 | 0 |
| Same tables, clean reports weighted five | 96 | 3,984 | 0 | 3,911 | 73 | 0 |
| Selected three-way cases | 24 | 1,005 | 0 | 874 | 131 | 0 |
| Selected four-way cases | 24 | 1,041 | 0 | 891 | 85 | 65 |
| Known cases, permutations and controls | 22 | 784 | 11 | 693 | 70 | 10 |
| **All** | **358** | **14,782** | **11** | **14,264** | **432** | **75** |

Every order and every accepted set agreed with the [independent solver](audit.py). These are correlated decisions on synthetic panels. Each archive supplies all opening pairs and the unrestricted choice. In the ordinary 96-panel one-error cohort, pairs identified the whole table on 89 panels. Three unrestricted opening decisions needed triples. The 24 examples per stress cohort were selected for a reversal after observing their exact costs. [Selection counts](data/cases.txt)

Most tests start with pairs. The result is the first sufficient level **from the supplied starting point**. In 3,590 decisions we also certify the minimum starting at singles. In 3,228 the opening was determined before the table. Removing errors changed the required order for 73 of the 3,984 matched menus. When the clean report was counted five times, the order never changed.

[Individual decisions](data/decisions.csv) · [Summary](data/results.txt) · [Ablations](data/controls.csv) · [Calibration archives](data/archives.json) · [Frozen predictions](data/predictions.json). In the CSV, question numbers start at one. In the raw prediction JSON, indices start at zero. Each trace gives the current order, pending decisions and compatible tables.

* **Alternative fits.** Three of the six training-compatible message rules returned the wrong set of winners on four decisions each. Removing future messages made the learner stop prematurely on every one of the 518 decisions needing a higher level.
* **Higher orders.** The [unrestricted tests](openings.py) include examples requiring four, five and six. The larger two start with triples using a reduction specific to this family. Matching witnesses prove that even a start at singles cannot distinguish their optimal openings earlier. A [separate family](ladder.py) starts at pairs and restricts the opening choice to two named questions. [Results](data/ladder.txt). These examples do not prove an infinite sequence of strict reversals.
* **Precedents.** [Hyafil and Rivest](https://www.sciencedirect.com/science/article/abs/pii/0020019076900958) studied optimal binary decision trees. [Veličković and colleagues](https://arxiv.org/abs/1910.10593) studied training graph networks to carry out algorithms. GS78 applies a finite, inspectable architecture to the evidence needed for a robust opening. We make no priority claim for the general algorithms.

## Reproduce

On Linux, use Bash, Python 3.10 or newer and GNU core utilities. Leave assertions enabled. Quick and full replay use the Python standard library. Training adds NumPy. The recorded run used Python 3.12.3 and NumPy 1.26.4.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
GS78_JOBS=3 bash replay.sh --train
~~~

Quick mode checks the frozen coefficients, stored decision sets and exposure traces, recomputes the six control archives, verifies the high-order witnesses and rebuilds the viewer. Full mode generates the reserved panels, runs inference in a separate directory and compares every result with a solver on explicit labelled report subsets. It also repeats the high-order searches over possible decisions on the specified examples. Training mode repeats fitting and the sensitivity experiments. The optional job count defaults to three.

For the separate proof audit run `bash lean/check.sh` with the [pinned Lean toolchain](lean/lean-toolchain). No mathlib download is required. [Recorded dependencies](lean/checks.txt). Compile `transfer.tex` twice with pdfLaTeX to rebuild the paper. Run `python3 build.py data explore.html` to build the offline viewer. The optional `node browser.cjs` test uses Playwright Core and Chrome. It checks 448 interactive cases at each of three browser widths.

The next practical question is whether a learner can find a pair of incompatible explanations, or certify that none exists, without listing all the candidate tables.
