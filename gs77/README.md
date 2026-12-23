# GS77 · Which relationships matter?

[Ten-page working paper](discovery.pdf) · [Interactive replay](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.22.0/explore.html) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.22.0/gs77.zip) · [Earlier question](https://github.com/tripptytrip/golden-spectrum/blob/v0.21.0/gs76/network.pdf#page=4)

**Two questions agreed on all 42 measures in GS76. Given only an anonymous history and the rules of the task, a learner found the cheaper one.** We then changed the stopping rule to see which relationships the choice depended on.

Open `explore.html` locally, press **Finish**, then select **Delay 8 · 2 · 7** and press **Finish** again. The network reaches the same conclusion on the same clean example, with a different second question. Try **Delay both**, **Change one bit** and **Match every pair**.

## The minimum order of relationship

We found two archives matching on **all 36 two-column distributions**. No procedure limited to those distributions can choose an optimal opening on both. Three-column distributions suffice for every complete one-error sweep with seven patterns on nine questions. The proof uses the established [minimum volume of a trade](https://arxiv.org/abs/1810.02296). [Construction and proof](discovery.pdf#page=9)

| Anonymous archive | All no on 2, 7 and 8 | Best after opening with 1 | Best after opening with 8 | Learned openings |
|---|---:|---:|---:|---|
| Original | 7 | 328 | 322 | 8, 8, 8 |
| Same pair counts | 3 | 322 | 328 | 1, 7, 7 |

The 42 measures tie between questions 1 and 8 within each panel. The two panels can differ on those measures. All three fits using the final procedure preferred the cheaper member in both panels. All six reached 322. The second panel has two optimal openings, 1 and 7.

[Exact integer enumeration](twins.py) leaves precisely these two tables consistent with the original pair counts. Just one three-way count distinguishes them. The networks received full anonymous reports. The count is a way to explain the difference after testing. [Checks and forced choices](data/twins.txt)

## The case

A missing answer on question 10 leaves nine binary measurements in the GS76 table called `random11`. Up to one answer may be wrong. The seven possible conditions have anonymous nine-bit patterns. For each, record its clean report and all nine ways of changing one bit. Sort the 70 reports and discard the labels, clean table and error positions. The reports are distinct.

* Calibration gives a complete history with consistent column names. During identification only paid answers from the current report are available. The gap is already paid for. With the gap alone, a swap of unseen columns can change the right choice.
* Each report counts once. We pay one per request until the remaining reports all belong to one group. Group names are arbitrary. Training has no access to the 42 measures or optimal costs.
* The network's first three questions on the shortest path were 8, 2 and 7. Three negative answers leave seven reports from a single condition A. The hidden answers obey a parity rule. Answer 8 is yes precisely when answers 2 and 7 differ. Across the raw reports this triple alone gives the strongest possible parity split, 49 to 21. [Count check](data/parity.txt)
* Require one more answer on that triple, in any order. All three retrained networks switch to 8, 5 and 7. The answers no, yes, no identify A just as quickly. On either route all six other conditions disagree with A at least twice. Only the first route has a global parity rule.

| Which three-question stops require one extra answer? | Best after opening with 1 | Best after opening with 8 | Achieved by each new fit |
|---|---:|---:|---:|
| Neither | 328 | 322 | 322 |
| 2, 7, 8 | 328 | 322 | 322 |
| 5, 7, 8 | 328 | 322 | 322 |
| Both | 328 | 328 | 328 |

Every optimal policy on the original problem must use one of those early stops. Otherwise it would retain cost 322 in the last line, contradicting the exact optimum. Seven reports finish early, while later paths also change, for a net saving of six requests over 70 cases. This is an explanation of the choices. Whether a particular hidden unit computes parity remains unknown. [All openings and interventions](data/evidence.txt)

## What was learned

[The fitting code](learn.py) combines competitive learning and neural policy improvement. First, binary prototype vectors compete to reconstruct each anonymous report. We update by majority vote, check maximum error one and require disjoint one-error neighbourhoods. Under a complete sweep the number of units follows from the report count. In the incomplete tests we assume seven conditions.

Second, an 18-input, 48-hidden-unit, nine-output policy scores the unasked columns. Its inputs are the observed yes and no flags. Each panel has its own weights. We replay its current choices on every unfinished transcript and favour cheaper continuations. The updates use a softened distribution over the measured costs. The [exact baseline](reference.py) minimises over all choices separately. This training uses a substantial planning calculation. There is no demonstrated speed advantage over direct optimisation on these small tables.

The [first plan](plan.md) records prior knowledge of this example. Probabilistic replay throughout ranked 8 above 1 but opened with 3, 4 and 3 across three seeds. We aligned the final 70 of 200 training rounds with maximum-score deployment and got three optimal policies. The [second plan](test-plan.md) separates this development from follow-up tests. These are local records. The stopping interventions, changed table, explicit parity explanation extension to all 238 comparisons and matched pair tables are subsequent analyses.

## Results and limits

| Calibration archives | Fits | Optimal first question | Full cost optimal |
|---|---:|---:|---:|
| Original, final procedure | 3 | 3 | 3 |
| Permuted columns and answer reversals | 12 | 12 | 12 |
| Original with every clean example removed | 3 | 3 | 2 |
| Same incomplete data, complete neighbourhoods after fitting | 3 | 3 | 3 |
| Fresh synthetic tables | 48 | 48 | 41 |
| Earlier cases with a unique optimum hidden in a tie | 11 | 9 | 8 |
| Earlier cases with any unequal-cost tie, including those eleven | 205 | 196 | 177 |

* **Fresh tables.** Across 3,600 reports, the exact policy needed 17,190 requests, the neural policies 17,204, and greedy information gain 17,731. The latter breaks ties by lowest column. All 3,600 neural diagnoses were correct. Ten panels had a uniquely optimal opening. Twenty-four had no exact parity triple. [Per fit](data/scores.csv) · [Summary](data/results.txt)
* **Earlier ambiguities.** There were 238 unequal-cost pairs among 1,248 ties on 192 previous tables. On the 205 relevant archives from 103 tables, the network ranked the cheaper member higher in 212 pairs. All eleven containing a unique optimum were ordered correctly. Twice a third question scored higher. These are selected, overlapping comparisons. [Every pair](data/pairs.csv) · [Totals](data/extra.txt)
* **Information limit.** Every subset of 63 of the original 70 reports determines the seven patterns. Two archives sharing 62 can reverse the ranking of 1 and 8. In the changed panel the preferred member becomes 1, tied for best overall with 3, 4 and 6. [Proof and witness](discovery.pdf#page=6)
* **Optimisation limit.** At 42 sampled reports, 96 of 100 samples forced a unique explanation and the learner recovered 94 of those. At 28 reports the corresponding counts were 44 and 32. The [exact covering search](sample.py) uses disjoint balls in nine bits. [Samples](data/samples.csv) · [Counts](data/samples.txt)
* **Prior result.** With a complete sweep in nine bits, every archive with at most fifteen centres is identifiable. Ambiguity is possible at sixteen. This is the binary minimum 1-perfect bitrade result. See [Valyuzhenich, §5.3](https://arxiv.org/pdf/2102.11142#page=16) on the earlier results of Etzion and Vardy and of Solov’eva. [Self-contained proof](discovery.pdf#page=7)

These are synthetic experiments. We fit each panel separately. Full sweeps include all possible future reports under the model. Fresh refers to previously unused panel geometries. Only the withholding and sample tests remove records from calibration. The study supplies the observation model, stopping rule, equal costs and allowed actions. It does not establish learning from a single empty case or field performance.

## Reproduce

From this folder, use Linux, Python 3.10 or newer, Bash, gzip and GNU core utilities. Leave assertions enabled. Quick replay uses the standard library. Full replay and training use NumPy. The runs here used Python 3.12.3 and NumPy 1.26.4.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
GS77_JOBS=2 bash replay.sh --train
~~~

* Quick replay executes the saved weights with an independent implementation, verifies all complete diagnoses, solves the finite cost problems, tests the identification limits and matching pair counts, recomputes the parity counts and rebuilds the offline page.
* Full replay also regenerates the archives using [the GS76 generator](previous.py), reselects the difficult cases and checks the 670 incomplete samples. Training mode repeats the fits in a separate working directory. It compares the weights, reports numerical differences and requires the recorded outcomes. Floating point training can vary across systems.
* The inputs to [the fitter](train.py) are [anonymous reports](data/history.json) and [additional anonymous reports](data/extra-history.json). Keys are used separately for evaluation and for generating the deliberate one-bit change. Files ending in `.jsonl.gz` include centres, weights and training metadata. [The scoring program](score.py) performs forward passes with scalar arithmetic. [The intervention program](ablate.py) changes only when a follow-up answer is required during training.
* Columns in the CSV files are numbered from one after deleting the gap. Key metadata uses zero-based indices. Column names in the permutation results are mapped back in `original_col`. The sample CSV records zero-based positions in the sorted original archive.
* To rebuild the paper, run `pdflatex discovery.tex` twice. To regenerate the viewer run `python3 build.py data explore.html`. The optional `node browser.cjs` check uses Playwright Core and Chrome. Set `CHROME` for another executable. Each of three viewport widths exercises 420 paths and checks all 36 matching pair tables.

The next test is to learn one rule for selecting follow-up questions on new panels without retraining on each panel's full history.
