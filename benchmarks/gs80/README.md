# When should a network ask for another measurement?

**Applied follow-up to Golden Spectrum GS80 · 23 December 2026**

Exploratory synthetic benchmark. AI-assisted work for independent review.

**The network learned to target extra measurements. A simple rule still gave the most correct answers.** On 4,800 fresh questions it used 28.2% fewer held-out runs than Research Loop's three-setting batch, with 3,176 correct answers against 3,175. It made seven mistakes against five. Counting the initial fit, the saving was **8.47%**. When the candidate list omitted the true law, the network made more mistakes.

[First comparison](data/summary.json) · [Second comparison](data/followup-summary.json) · [Recorded decisions](data/test-decisions.csv.gz) · [Trained weights](data/weights.json) · [Independent checks](verify.py)

## The decision

Two proposed laws describe how an observable grows with size. [Research Loop](https://github.com/PolyLabs-research/research-loop/tree/33a903ad40e4ac542a6c0935fe0f197c23c339a1) fits them at seven sizes and ranks five more. Its [planner](https://github.com/PolyLabs-research/research-loop/blob/33a903ad40e4ac542a6c0935fe0f197c23c339a1/src/research_loop/planner.py) normally takes three at once. We let the network see the first two in priority order. It can finish by combining them or choose one remaining size to measure. Every final verdict uses all readings bought on that path.

The learner makes the spending decision. Research Loop fits, supplies the starting order and judges both methods. The benchmark concerns one batch with a choice of two candidate laws. Research Loop can also run several rounds and consider more laws. This experiment makes no claim of beating that full process.

### What information changes a decision?

In all four [examples](data/examples.json), power-law growth was the truth and exponential growth the rival. Size 128 alone and size 96 alone both left the verdict open. Numbers are zero-based case IDs in the first test. These examples were selected afterwards to show the different outcomes.

| Case | Joint verdict on 128 and 96 | Network action | Final network verdict | Planner adds 64 |
|---|---|---|---|---|
| 552 | Power | Finish | Power | Undecided |
| 66 | Undecided | Add 48 | Power | Undecided |
| 130 | Power | Add 64 | Undecided | Undecided |
| 325 | Undecided | Finish | Undecided | Power |

A new reading can make a previous lead less convincing when the laws are refitted. The learner must estimate both possible gains and possible losses. It is fallible in both directions. In **166** cases neither reading by itself named a law, but the two together named the right one. The network finished immediately on just **58** of them.

## First comparison

The two original settings and every possible further measurement were generated once per question. The network was evaluated with a metered interface that only released purchased readings. Counts are the experimental runs each strategy would consume, excluding computation, training and the extra simulation work needed for this comparison.

| First-round strategy | Bought a third setting | Correct | Wrong | Abstained | Total runs |
|---|---:|---:|---:|---:|---:|
| Research Loop batch | 4,800 | 3,175 | 5 | 1,620 | 576,000 |
| Always finish with its first two | 0 | 2,978 | 7 | 1,815 | 518,400 |
| **Learned decision** | **1,100** | **3,176** | **7** | **1,617** | **527,200** |
| Same stopping decisions, planner chooses the setting | 1,100 | 3,156 | 6 | 1,638 | 527,200 |
| Ask for the planner's third whenever the pair abstains | 1,815 | 3,215 | 10 | 1,575 | 531,436 |
| Fixed 128 and 64, different starting order | 0 | 3,160 | 4 | 1,636 | 518,400 |

**The useful signal was where the network spent its budget.** On the 1,100 questions it selected, buying the planner's next setting would have rescued 199 answers. On the 3,700 it passed over, only 39 would have been rescued that way. It used exactly the planner's next setting 684 times and chose another one 416 times.

This targeting persists at both noise levels. A rescue here means that the planner’s third setting would turn an incorrect name or abstention into a correct name. It is a diagnostic on the simulated alternatives. The learner could choose a different third setting.

| Runs per setting | Rescue rate where the network requested a reading | Rescue rate where it stopped |
|---|---:|---:|
| 4 | 143 of 825 (17.33%) | 21 of 1,575 (1.33%) |
| 20 | 56 of 275 (20.36%) | 18 of 2,125 (0.85%) |
| All | 199 of 1,100 (18.09%) | 39 of 3,700 (1.05%) |

The planner spent 172,800 held-out runs and the network spent 124,000. The first seven fit settings cost the same 403,200 runs on both sides. Three quarters of the network's purchases were in the noisier, four-run regime, so the percentage reduction in settings and the percentage reduction in runs differ.

### What did the network learn from the readings?

On the same budget of 1,100 purchases and 527,200 runs, choosing purchases randomly gave 3,045 correct answers. Prioritising random cases left inconclusive by the initial joint decision gave 3,125. A separately trained learner with access to fit information alone got 3,115. Replacing the two readings and their spreads with four individual pass/fail indicators gave 3,152. The full learner got 3,176. These controls match spending within each repeat count after the run. They are diagnostic comparisons, without separate acceptance criteria.

### Uncertainty and the final reliability check

The [plan](plan.md) set tolerances of one percentage point fewer correct names and half a point more wrong names per question. We locked the [comparison](test-plan.md) and [weights](frozen.sha256) before scoring the fresh cases. Our initial comparison uses the common Research Loop decision before its fragility check, which reconsiders a proposed finding after removing fit settings.

* The learned policy gained 77 correct answers and lost 76 compared with the planner. The difference was +0.02 percentage points, with a paired 95% interval of −0.48 to +0.52. The wrong-answer difference was +0.04 points, with an interval of −0.06 to +0.15.
* The held-out saving was 28.24% with an interval of 27.88% to 28.60%. Including fit runs, the saving was 8.47% with an interval of 8.36% to 8.58%. The prespecified margins were met. The observed one-answer lead does not establish superior accuracy.
* With the fragility check applied to every question, the network gave 3,089 correct answers and five errors, the planner 3,093 and three. Costs were unchanged. The corresponding intervals for differences in correct and wrong rates were −0.67 to +0.48 and −0.04 to +0.13 points.

Intervals use 10,000 paired bootstrap samples stratified by candidate pair, generating law and noise regime. They reflect new questions under this design and these frozen weights. Rare error counts make error intervals imprecise. They do not cover other training seeds or other experimental systems. Repeatedly inspecting a joint test can alter its false-positive rate.

## Follow-up on 4,800 further questions

Seeing how often the learner overlooked a sufficient pair motivated a [second design](followup-plan.md). It used new random streams and kept the network, threshold and laws fixed. Here **every declaration** faces Research Loop's fragility check, including at intermediate stops. Any outcome that does not name a law counts as an abstention. The two tables describe separate samples.

| Strategy | Third settings | Correct | Wrong | Abstained | Held-out runs | Total runs |
|---|---:|---:|---:|---:|---:|---:|
| Planner's batch | 4,800 | 3,103 | 3 | 1,694 | 172,800 | 576,000 |
| Frozen network alone | 1,090 | 3,122 | 4 | 1,674 | 123,688 | 526,888 |
| Check the pair, take the planner's third on abstention | 1,850 | 3,182 | 6 | 1,612 | 129,320 | 532,520 |
| **Check the pair, ask the network on abstention** | **849** | **3,152** | **6** | **1,642** | **121,844** | **525,044** |
| Fixed 128 and 64 | 0 | 3,099 | 6 | 1,695 | 115,200 | 518,400 |
| Fixed 128 and 64, add 96 on abstention | 1,695 | 3,204 | 6 | 1,590 | 127,836 | 531,036 |

The combined method saved 29.49% of the planner's held-out runs and 8.85% overall. It gave 49 more correct answers and three extra errors. The simple fixed schedule with a third reading on abstention returned **52 more correct answers than the combined method** for 5,992 additional runs, with six wrong answers in each. That works out to about 115 extra runs per additional correct answer in this sample. Computation for checking the initial verdict also has a cost, which this comparison does not price.

The practical recommendation depends on the cost of an unanswered question. For the highest number of correct answers among these methods, start with 128 and 64 and add 96 if necessary. When experiments are expensive, checking the existing pair before consulting the network saved runs. The original batch made the fewest wrong declarations in this second comparison. The numerical settings belong to these synthetic laws.

## Transfer and failure cases

The following use the original frozen network without the preliminary check. The variable-scatter row includes the fragility veto. Other rows use the first-round decision.

| Challenge | Questions | Network correct / wrong | Planner correct / wrong |
|---|---:|---:|---:|
| New pairs involving linear or logarithmic growth | 1,920 | 514 / 20 | 510 / 19 |
| Original growth parameters and varying-scatter model | 288 | 229 / 0 | 231 / 0 |
| Neither candidate is the true law | 480 | 0 / 97 | 0 / 83 |

Of the transfer questions, 31 produced a nonfinite extrapolation when a fitted line predicted a nonpositive value on the log scale. The [transfer adapter](transfer.py) was added after encountering this input problem. It takes the planner's original action and retains every case. It changes no model weights. On the 288 questions drawn with the original parameters the two methods used 31,444 and 34,560 total runs respectively. That smaller sample does not establish the primary margin for this regime.

**The largest weakness is a missing explanation.** On the 480 omitted-law questions the network incorrectly named a law on 20.2% of questions against 17.3% for the planner. It said neither fit on 265 and remained inconclusive on 118. The planner rejected both on 277 and remained inconclusive on 120. This challenge counts a correct name only when the generating law is actually named. Locally similar curves can pass a finite test even when they differ outside its range. A practical extension should test whether to broaden the candidate set before committing to either option.

## How the comparison works

* [Episodes](episodes.py) use the original [synthetic experimenter](https://github.com/PolyLabs-research/research-loop/blob/33a903ad40e4ac542a6c0935fe0f197c23c339a1/src/research_loop/selfcheck.py), fit sizes 8, 10, 12, 16, 20, 24 and 32, and test pool 40, 48, 64, 96 and 128. The learner gets two readings in descending planner priority, breaking ties by larger size. Real runs would measure only the chosen settings. The saved simulations include alternative outcomes for fair comparisons.
* Power, exponential and exponential-in-area laws are paired in both truth directions. The value at 8 is log-uniform from 10 to 100. The log growth from 8 to 32 is log-uniform from 0.15 to 1.45, with the same distribution for both rivals. Independent Gaussian noise on log values has standard deviation 0.60 with four runs or 0.35 with twenty. The primary study uses Research Loop's pooled scatter option, matching the constant scatter in log space.
* The [network](network.py) sees fit quality, predicted separation, predictive uncertainties and correlations, setting sizes, repeat counts, the two standardised residuals for each law and observed spreads. The supplied features exclude the law identities, true answer, joint verdict and unmeasured readings. Unlike GS80's binary thresholds, this is a new network trained on growth experiments. The scientific connection is the decision about when to request more evidence.
* [Training](train.py) used 7,680 episodes and a separate 1,920 for validation. For each remaining setting a shared neural network with 30 inputs, hidden widths 48 and 24, and four outputs estimates which of the two possible terminal decisions would be correct. Its score is the probability of gaining a correct answer less the probability of losing one, divided by the number of extra runs. The highest score must exceed 0.005 to trigger a purchase. The four labels are supplied by offline simulations. Incorrect declarations and abstentions both count as unsuccessful for training. Validation also checks the wrong-answer rate. [Validation results](data/training.json).
* The [audit](audit.py) regenerates the measured paths and checks the outcomes against the recorded alternatives. It cross-checks the full one-round Research Loop call on the planner's batch and on the selected settings for 120 primary and all 288 original-parameter questions, 816 calls in total. The entire initial comparison consists of previously unseen random draws with known candidate families. The follow-up is separate. Neither is an independent replication by another group.

## Reproduce

For a quick check, use Python 3.12 with assertions enabled. The [standard-library audit](verify.py) checks the frozen file manifests, counts the saved first and second comparisons, and independently evaluates four examples. The stored [main](data/test-decisions.csv.gz), [original-parameter](data/native-decisions.csv.gz) and [follow-up](data/followup.jsonl.gz) records are compressed with gzip.

~~~sh
python3 verify.py
~~~

For a full replay, create an isolated environment and install the [pinned dependencies](requirements.txt). The replay was developed with Python 3.12.3 on Linux, CPU only. It uses up to eight worker processes, one BLAS thread per process, and a temporary directory. It checks the fitted weights and original decisions exactly. Different numerical libraries or architectures can change floating-point results.

~~~sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python replay.py
~~~

[Replay code](replay.py) · [Study design](settings.py) · [Initial scoring](score.py) · [Fresh follow-up](followup.py) · [Follow-up checksums](followup.sha256)
