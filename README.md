# Golden Spectrum

**Can you identify a sequence from the primes that divide its terms?** Each column below asks whether a particular prime divides at least one term. A **1** means yes and a **0** means no. Two sequences that reflect each other give the same answers, so we look for their pair in the [catalogue](#the-original-prime-tests).

[![Of 1,536 pairs, only pair 1,002 disagrees with just one of the 17 readable answers. The other three closest pairs each disagree twice.](figures/prime-record.svg)](https://polylabs-research.net/assets/studies/repair)

Ignore the missing ninth answer and compare each row with the reported one. Only **pair 1,002** fits if just one answer is wrong. It changes the third answer to **1** and fills the gap with **0**. [Try a different error](https://polylabs-research.net/assets/studies/repair) or [check the 18-test example](gs15/README.md).

[**Download the repair experiment**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.26.0/repair.html) · [GS14–17 archive](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.26.0) · [GS54–80](#studies-in-v0250) · [Checks and limitations](VERIFICATION.md)

**[Read and check the Lean proofs](LEAN.md)** · Start with why a triple needs at least six tests that can tell its members apart. The guide pairs each formal result with its assumptions and the part of the argument left to the paper or experiment.

[**Download the complete edition with 132 Lean source files**](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.27.0) · [GS7–13 and GS29 proof guide](EARLY-PROOFS.md) · [Studies 240–243](prime-gaps/README.md)

## Study 276 · Which observation could overturn a unanimous decision?

Two games agree on ten tests. One more test can tell them apart for three units. Can it also show the leading route losing? [**Play the matched games offline**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.28.0/matched-games.html) or [download both experiments and the checks](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.28.0/study-276.zip).

In [577 simulated views with a hidden conflict](study-276/README.md), the learned investigator spent 24.9% less than a trained frequency table to expose it. Including every safe case reduced the saving to 0.23%. Moving only the hidden evidence reversed the search advantage. [Read the argument](study-276/proofs/weighted.md) · [Check the results](VERIFICATION.md#study-276)

## Studies 240–243 · What can one more observation tell us?

Each of two prime pairs is 42 apart. The same 48 divisibility clues leave six places where another prime might hide. One pair is consecutive. The other contains three more primes. **Which single check tells them apart?**

[Compare the two records](prime-gaps/prime-selection/README.md) or [download all four offline exercises](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.27.0/prime-gaps.zip). The next two studies ask how to choose a measurement and when a first answer can be useful even if it leaves the odds unchanged. The [reports and mathematical arguments](prime-gaps/README.md#what-is-included) separate the prime observations from the constructed decisions. Run `bash verify.sh --prime-gaps` for the finite examples.

## GS80 · When should a network ask?

**One extra bit can settle a choice while leaving the full answer unknown.** A policy trained on smaller systems learned which triple to inspect, whether to ask again and when to stop. It found all ten optimal first questions among 220 candidate triples in the GS79 boundary case.

[**Try the interactive replay**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.25.0/explore.html) · [**Read the ten-page paper**](gs80/evidence.pdf) · [All 220 triples](gs80/data/triples.csv) · [Learned weights](gs80/data/weights.json) · [Lean](gs80/lean/Evidence.lean) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.25.0/gs80.zip)

Of 624 reports, do more than half give an even number of yes answers on questions **1, 2 and 3**? With a **no**, the group 1, 2, 4, 6, 8, 10 distinguishes the systems. With a **yes**, replace 1 with 12. The learner receives just that bit. Its task is to choose a measurement. The final six-way reading is separate.

| Goal | Minimum worst-case addition to the single and pair counts |
|---|---|
| Select one useful group given a matched partner | One bit from one triple |
| Identify every useful group given a partner | Two bits from triples, or one four-way cell count |
| Verify the existence of a partner using exact triples | Ten triple counts |

The [four trained units](gs80/evidence.pdf#page=6) handled both selection goals. In [8,688 decisions](gs80/data/score.txt) on 744 related synthetic tasks the policy always attained the optimal worst-case budget. It stopped immediately 4,368 times. The cell alternative and the [ten-reading verification bound](gs80/evidence.pdf#page=9) are separate mathematical results.

> **Scope** · AI-assisted working paper for independent review. The graph, calibration convention and goals are supplied. A partner means a different clean table agreeing through order five in the 48-condition example. The [counterexamples](gs80/data/counterexamples.json) show why the learner alone cannot certify that assumption. [Methods and limits](gs80/README.md).

**[Applied benchmark · When should a network ask for another measurement?](benchmarks/gs80/README.md)** A new network used 28.2% fewer held-out runs than a three-setting batch on 4,800 synthetic growth questions. Including the initial fit, it saved 8.5%. A simple schedule got more answers right in a fresh comparison. Both methods struggled when the true law was missing. [Methods and checks](VERIFICATION.md#gs80-applied-benchmark)

**[Can a network tell when the right explanation is missing?](benchmarks/missing-law/README.md)** It detected 73% of familiar omissions and 28% of unseen ones on synthetic growth questions. A [worked example and proof](benchmarks/missing-law/doubling.md) show when one carefully chosen reading at 88 can settle a prediction at 176, even when every original measurement leaves the answer open.

**[Can the network learn where to measure?](benchmarks/learned-measurement/README.md)** It chose 88 for 176 without seeing either size in training. A fitted line matched it. When two different rules required different choices from the same menu, a network using anonymous past readings reached 1,532 of 1,536 under lower noise. A correlation check reached all 1,536.

**[How far can a learned relationship travel?](benchmarks/compose-measurements/README.md)** Repeating the earlier predictor recovered all eight missing settings. A second network trained on chains of one or two links learned a rule that works at every finite length in a controlled model. [Exactly 44 short tests](benchmarks/compose-measurements/proof.md) can certify this behaviour given three states and no extra memory. [What breaks under noise](benchmarks/compose-measurements/noise.md)

**[Which links should we observe together?](benchmarks/joint-measurements/README.md)** In a 100-link model with known reversal rates, observing a fresh random set of 51 links per specimen cuts the minimum from 6,977 specimens to 29 for at most 1% error on each endpoint type. [Why 28 cannot suffice](benchmarks/joint-measurements/sampling.md) · [Learning to choose pairs](benchmarks/joint-measurements/proof.md)

**[Can the learner choose without knowing reversal rates?](benchmarks/blind-measurements/README.md)** After one hit on two complementary panels, a network trained on 16 links selected every possible hidden partner on 100. The [selection proof](benchmarks/blind-measurements/selection.md) works at any even size. In a separate test, [nine of the 29 panels](benchmarks/blind-measurements/safety.md) can include a learned pair while preserving the 1% error limits.

**[Can a learner discover complementary observations?](benchmarks/learn-panels/README.md)** Given 200 scrambled buttons, a learner credited for the sole visible hit covered all 100 links exactly once in 20 of 20 runs. A matched global-score learner did so in none. Only three scrambled runs split evenly. [Replay the wirings](benchmarks/learn-panels/explore.html) · [Why the split matters](benchmarks/learn-panels/proof.md)

**[Can the learner discover which changes to make together?](benchmarks/learn-moves/README.md)** It fixed all 17 uneven splits with 31 paired edits and kept all three perfect splits. The benefit was small. At the neutral mixture the hidden specimen division becomes unobservable exactly where it stops affecting the best split. [Replay the changes](benchmarks/learn-moves/explore.html) · [Proof](benchmarks/learn-moves/proof.md)

**[When does a visible relationship matter?](benchmarks/observation-value/README.md)** Three links break the coincidence in the pair model. At a mixture of 4/7 we can tell which readings belong together, yet perfect knowledge of that division improves the score by zero. We also prove when every informative signal helps and how long a useful signal can go unrewarded. [Proofs](benchmarks/observation-value/value.pdf) · [Try both experiments](benchmarks/observation-value/explore.html)

**[Can a network learn the value of a first reading?](benchmarks/delayed-value/README.md)** Every button alone leaves the decision at 50%. With 16 buttons the best fixed pair reaches 53.33%. Five policies trained on 3–5 buttons reached 99.979% using labelled calibration on new layouts. A direct calculation matched them and beat them on a harder task. [Interactive example](benchmarks/delayed-value/explore.html) · [Paper and sharp bound for any reading budget](benchmarks/delayed-value/delayed.pdf)

**[Can a network learn a whole sequence and when to stop?](benchmarks/learned-stopping/README.md)** A decision layer trained on a two-reading task took the exact route and answered correctly on all 163,840 withheld cases requiring two to five readings. We supplied a measure of interactions and fitted an outcome predictor per layout. A direct planner matched the result. Adding the button effects estimates how many readings remain. [Try different replies](benchmarks/learned-stopping/explore.html) · [Proof and tests](benchmarks/learned-stopping/sequence.pdf)

**[Can a network discover the measure of influence?](benchmarks/learned-influence/README.md)** Twenty networks learned how to group evidence from priced offers. Changing the reward changed the measure. With two independent guesses, the ten-fit mean recovered the earlier variance effect within 0.00657 for any single four-colour button given the complete binary table. With one guess, a different button can win. [Switch the reward](benchmarks/learned-influence/explore.html) · [Uniform bound and sharp reversal](benchmarks/learned-influence/influence.pdf)

**[Which velocity should we measure in a three-body system?](benchmarks/three-body/README.md)** Near the equal-mass figure eight, a frozen selector used 64 examples to choose a reading. At a quarter orbit it achieved 82.50% on withheld settings, compared with 79.35% for the strongest fixed reading and 82.49% for direct counts. At half an orbit the probability forecast improved while yes-or-no accuracy dipped. [Data](benchmarks/three-body/data/results.json) · [Second solver](benchmarks/three-body/check_orbits.py)

**[Which way, or how far?](benchmarks/three-body-directions/README.md)** Asking about the size of a projected starting error beat every centred direction in 27 of 2,304 Sitnikov comparisons. In a selected case the best direction removed 1.07% of forecast error and a velocity magnitude question removed 75.40%. On the equal-mass figure eight a direction won all 216 comparisons. [Why the distinction matters](benchmarks/three-body-directions/mathematics.md) · [Two measurements of one ring](benchmarks/three-body-directions/example.svg)

**[Can a network find the questions without seeing the circle?](benchmarks/hidden-directions/README.md)** A learned comparison combined with balanced line cuts and an orthogonality test recovered all 511 questions on 576 shuffled early views. Two later snapshots agreed on all 511 questions. One grouping matched at its original depth and nine at other depths. A check on one known pair of opposite starts rejected all 233 wrong complete copies on a fresh sample. [Why a perfect-looking order can be wrong](benchmarks/hidden-directions/mathematics.md) · [The two snapshots](benchmarks/hidden-directions/opposites.svg)

**[Why exactly one question stays in its layer](benchmarks/one-survivor/README.md)** The same growth of an arc explains all 473 wrong complete orders. One question stays at its original depth. Counting matches at any depth gives a sharp bound of ten under this growth condition, attained in 139 views. [Proof](benchmarks/one-survivor/proof.md) · [Sixteen-state example](benchmarks/one-survivor/layers.svg)

**[When gravity changes the order we see](benchmarks/physics-of-order/README.md)** A calculation along one central trajectory predicted whether the original order survived in all 1,536 new views and 3,836 of 3,840 earlier ones. Four complete reconstructions under harder conditions shared no original question. A check on two opposite starts caught six invalid proposals on a separate sample. [Why the arc can grow](benchmarks/physics-of-order/mathematics.md) · [Sampling diagram](benchmarks/physics-of-order/sampling.svg) · [Try the predictor](benchmarks/physics-of-order/reproduce.md)

**[What the ring remembers](benchmarks/curvature-resolution/README.md)** Repeated extensions of one end of a growing arc explain the 210 irregular orders. A calculation from the centre trajectory predicted the surviving widths in 195. In a separate trial, eight tagged starts and occasional extra checks located 538 cross-layer matches among 2,576 complete views. Another 4,336 views were incomplete. [Why the spacing matters](benchmarks/curvature-resolution/mathematics.md) · [Offline interactive replay](benchmarks/curvature-resolution/explore.html)

**[How much error can a surviving question withstand?](benchmarks/predicting-robustness/README.md)** Gravity and six selected trajectories identified the surviving original half in all 571 eligible views among 3,072 simulated settings. They predicted its error tolerance within 1% in 560. Sparse estimates can be overconfident outside this group. A full model check names two or three starts that can expose such a mistake. [Derivation](benchmarks/predicting-robustness/mathematics.md) · [Run a forecast](benchmarks/predicting-robustness/reproduce.md) · [Offline noise test](benchmarks/predicting-robustness/explore.html)

**[Two possible histories, one observation](benchmarks/uncertain-gravity/README.md)** Under a small uncertainty in the force, two different starts can give exactly the same final height and velocity. A [proof for a circular three-body family](benchmarks/uncertain-gravity/theorem.md) shows why one extra scalar from a known reference is necessary and sufficient. In [wider numerical tests](benchmarks/uncertain-gravity/experiment.md), 666 of 685 decisions passed all trials at 0.1% uncertainty. The tool withheld 851. [Interactive example](benchmarks/uncertain-gravity/explore.html) · [Run a forecast](benchmarks/uncertain-gravity/reproduce.md)

**[How closely must a reference follow the target?](benchmarks/reference-mismatch/README.md)** In a [circular three-body example](benchmarks/reference-mismatch/theorem.md) with 256 possible starts, one reference projection guarantees the decision through 160 ppm of force mismatch. At 165 ppm even two full noisy states can agree for opposite answers. A [second proof](benchmarks/reference-mismatch/moving-centre.md) explains why a moving centre changes the scale. In [wider simulations](benchmarks/reference-mismatch/experiment.md) 679 of 681 rules passed the expanded tests at half their predicted limit. [Interactive comparison](benchmarks/reference-mismatch/explore.html) · [Run the predictions](benchmarks/reference-mismatch/reproduce.md)

**[The last useful reading](benchmarks/latest-reading/README.md)** A 256-start three-body example has a calculable deadline for one earlier observation. Combining height and velocity buys 84.65% more time than height alone at the same precision. [Four equations](benchmarks/latest-reading/contact.md) characterise the deadline. [Finite bounds](benchmarks/latest-reading/finite.md) and the [timing law](benchmarks/latest-reading/law.md) explain how force uncertainty and sensor error set the limit. [Interactive timing tool](benchmarks/latest-reading/explore.html) · [Run the instrument](benchmarks/latest-reading/reproduce.md) · [Nonlinear tests](benchmarks/latest-reading/experiment.md)

**[One bit from the binary](benchmarks/unknown-model/README.md)** With unknown orbital phase and eccentricity up to 0.0214, a [three-body experiment](benchmarks/unknown-model/binary.md) has a deadline between 0.0093996 and 0.0094000. Two opposite starts can share a noisy early observation and [exactly the same final target state](benchmarks/unknown-model/endpoint.md). One bit reporting whether the binary was initially moving apart or together restores the decision at three later schedules. A separate [unknown-force study](benchmarks/unknown-model/theorem.md) asks [when to decline](benchmarks/unknown-model/refusal.md). Computer-assisted working proofs awaiting review. [Interactive replay](benchmarks/unknown-model/explore.html) · [Reproduce](benchmarks/unknown-model/reproduce.md)

**[Which relationship should the instrument measure?](benchmarks/discover-bit/README.md)** A learner found a useful extra observation from 16 anonymous channels in a simulated three-body problem. At a chosen time [two linear combinations are minimal](benchmarks/discover-bit/mathematics.md), and a single bit suffices. With just the early target scalar and an initial binary message, [three messages become necessary and sufficient](benchmarks/discover-bit/messages.md) at a later time. The compact rule has an interval check. The [training comparison](benchmarks/discover-bit/experiment.md) includes the raw network's failure, regression and random starts. Working proofs awaiting review. [Interactive replay](benchmarks/discover-bit/explore.html) · [Reproduce](benchmarks/discover-bit/reproduce.md)

**[Can a network discover how many messages it needs?](benchmarks/message-count/README.md)** Trained on examples needing at most two messages, a rounded gate matched all 28 checked outcomes in the three-body experiment, including 23 messages and two impossibilities. [The proof](benchmarks/message-count/mathematics.md) identifies a time interval where the noisy score needs three messages and the clean one needs two. The [experiment](benchmarks/message-count/experiment.md) records a failed first calibration despite 6.8 million passing tests. Working results for review. [Interactive replay](benchmarks/message-count/explore.html) · [Reproduce](benchmarks/message-count/reproduce.md)

## GS79 · One group out of 924

**Two trained neurons and a grouping rule found all 32 useful six-way measurements without scoring all 924 possibilities.** Take question 1 and one question from each of five pairs. Every one of those choices reveals the same hidden bit.

[**Try your own six questions**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.24.0/explore.html) · [**Read the nine-page paper**](gs79/selection.pdf) · [All 32 groups](gs79/data/groups.csv) · [Training and replay](gs79/README.md) · [Lean](gs79/lean/Selection.lean) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.24.0/gs79.zip)

| Always take | Choose one | Choose one | Choose one | Choose one | Choose one | Leave out |
|---|---|---|---|---|---|---|
| 1 | 2 or 3 | 4 or 5 | 6 or 7 | 8 or 9 | 10 or 11 | 12 |

The selector read 12 single counts and 35 pair counts. It chose **1, 2, 4, 6, 8, 10**. Of 507 reports, 270 have an even number of yes answers in system A and 238 in B. An even majority means open with question 8. Otherwise open with 1 or 5. A [separate proof](gs79/selection.pdf#page=6) uses all 66 pairs to show these are the only two possible systems.

[The guarantee](gs79/selection.pdf#page=3) covers distinct tables with fewer than 48 conditions that agree through order five in this model. At 48, [two tasks](gs79/selection.pdf#page=5) can have identical single and pair counts and disjoint useful groups. The argument extends to higher orders.

> **Scope** · AI-assisted working paper for review. The selector trained on triples and groups of four. The observation model, architecture and grouping rule were supplied. The study uses complete synthetic calibration sweeps. A [follow-up](gs79/selection.pdf#page=9) outside the guarantee found a useful group 243 times in 256 trials, declined 12 times and made one wrong choice.

## GS78 · When does a decision need more evidence?

**One frozen network learned when to combine more answers.** Two systems with 507 reports each agree on every group of up to five questions. The same learner requested a six-way count, then chose question 8 in one system and found a tie between questions 1 and 5 in the other.

[**Try the interactive experiment**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.23.0/explore.html) · [**Read the nine-page paper**](gs78/transfer.pdf) · [Learned weights](gs78/data/weights.json) · [Lean proof](gs78/lean/Transfer.lean) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.23.0/gs78.zip)

| Lowest order that can settle the opening | Number of questions | Hidden conditions | Best opening in A | Best opening in B |
|---|---:|---:|---|---|
| Three | 9 | 7 | 8 | 1 or 7 |
| Four | 9 | 14 | 6 | 1 |
| Five | 10 | 23 | 5 | 9 |
| Six | 12 | 39 | 8 | 1 or 5 |

Each row describes a [matched pair of systems](gs78/transfer.pdf#page=7) with every opening available. The three-way pair comes from [GS77](gs77/discovery.pdf#page=9). The order counts how many historical answers have to be considered together. It depends on the decision. In a [separate example](gs78/transfer.pdf#page=2), pairs suffice with all openings available, but choosing between 4 and 5 requires a four-way count.

The learner trained on systems with up to eight questions and six conditions. In the [main experiment](gs78/data/results.txt) it matched the earliest sufficient level and all acceptable openings in 14,782 decisions on 358 synthetic archives. It stopped before the full table was identified 3,228 times.

> **Scope** · AI-assisted working paper for review. The [proof](gs78/transfer.pdf#page=4) assumes a supplied graph of possible future requests and a complete enumeration of compatible explanations. Most tests start with pairs. The larger examples above were deliberately selected. [Training, controls and limits](gs78/README.md).

## GS77 · Which relationships matter?

**Two questions tied on all 42 measures. A network learned to choose the cheaper one from anonymous yes and no reports.** Ask questions 8, 2 and 7. If all three answers are no, seven reports remain. They all describe the same condition. One wrong answer can’t make any other condition look like it.

[**Play the six experiments**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.22.0/explore.html) · [**Read the ten-page paper**](gs77/discovery.pdf) · [Training and replay](gs77/README.md) · [GS77 ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.22.0/gs77.zip)

**Even all 36 pairwise answer tables together can miss the right opening.** We found two archives with identical pair counts. Question 8 saves six requests over 1 in the original, and 1 saves six over 8 in the other. One [three-way count](gs77/discovery.pdf#page=9) separates them. All three final network fits reversed the ranking. Choose **Match every pair** in the interactive replay to try it.

| Stop rule | Shortest route found to condition A | Total requests over 70 cases |
|---|---|---:|
| Original | 8, 2, 7 with no, no, no | **322** |
| Require another answer on that triple | 8, 5, 7 with no, yes, no | **322** |
| Require another answer on both triples | At least four answers | **328** |

The [first route](gs77/discovery.pdf#page=2) uses the only triple with a common parity. The second works without one. The [exact calculation](gs77/data/evidence.txt) shows why removing both early finishes eliminates the saving. Any [63 of the original 70 reports](gs77/discovery.pdf#page=6) determine the hidden patterns. A particular 62 permit opposite answers to which question is cheaper.

The network ranked the cheaper question higher in [212 of 238 earlier unequal-cost ties](gs77/data/extra.txt). On [48 fresh synthetic panels](gs77/data/results.txt), it chose an optimal opening on all 48 and matched the full optimum on 41.

> **Scope** · AI-assisted pilot for independent review. The learner fits each panel separately. We supply the error model, stopping rule and costs. The main experiment assumes a complete calibration archive. [What happens with fewer reports](gs77/discovery.pdf#page=8).

## GS76 · Which measurement should we ask for next?

**A network trained on fragments of a projective plane learned to choose the next sensor report.** It ranks questions by the alternatives they separate and the follow-ups they leave available. A separate rule stops when only one state fits the evidence. The response table is supplied in advance.

[**Try the interactive reader**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.21.0/explore.html) · [**Read the seven-page paper**](gs76/network.pdf) · [Trained models and replay](gs76/README.md) · [GS76 ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.21.0/gs76.zip)

| Policy on 48 fresh synthetic panels | Mean reports per identification |
|---|---:|
| Best fixed order with early stopping | 5.885 |
| Greedy information gain | 5.312 |
| Neural network with pair distances | 5.253 |
| Neural network with follow-up choices | **5.227** |
| Exact adaptive optimum | 5.166 |

The final system used 11.18% fewer reports than the best fixed order and 1.59% fewer than information gain. [All policies](gs76/data/fresh.txt) identified the hidden state correctly on the 39,960 permitted cases, with up to one wrong bit and a separate marked gap. [Two questions](gs76/network.pdf#page=4) can still have identical network inputs and different optimal costs.

> **Scope** · AI-assisted pilot for independent review. On a [hydraulic rig replay](gs76/network.pdf#page=5) the revised sensor panel handled all 1,449 stable cycles. Of 756 potentially unsettled cycles, 47 were wrong even without extra damage. These were previously studied measurements. [Data and credit](gs76/README.md#prior-work-and-data-credit).

## GS75 · How few answers fix a plane?

**Twenty successes are enough to recover all thirteen lines through the named points.** Keep just these successes in the [twelve-by-twelve grid from GS74](gs74/README.md). Leave all 124 other cells unknown.

| Test | 3 | 4 | 7 | 8 | 11 | 12 |
|---|---|---|---|---|---|---|
| Keep | BDI | CDE | BKL | FHK | EGJL | ABFG |

The first line must meet EGJL. E would repeat DE, G would repeat BG and L would repeat BL. **Only J remains.** Follow the [short proof](gs75/minimum.pdf#page=3) to recover the remaining lines. Forget B on test 7 and [two different planes](gs75/minimum.pdf#page=9) fit. Forget B on test 3 instead and twelve fit.

[**Try the three experiments**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.20.0/explore.html) · [**Read the 15-page paper**](gs75/minimum.pdf) · [Methods and replay](gs75/README.md) · [GS75 ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.20.0/gs75.zip)

| When are the answers chosen? | Minimum for this model |
|---|---:|
| After seeing the grid, as evidence for a reader | **20** |
| As answers arrive, in any order | **30 to 54** still open |
| As answers arrive, finishing one test at a time | **54** in the worst case |
| All positions fixed before seeing any answers | **96** for a guarantee |
| Any surviving answers, however chosen | **140** for a guarantee |

The target is the geometry on the points. Unused test names can be freely shuffled. [A general argument](gs75/minimum.pdf#page=5) gives the last two thresholds for every projective plane with one point and one line missing and both omission types allowed.

> **Research status** · AI-assisted working paper for independent review. The [nineteen-answer exclusion](gs75/minimum.pdf#page=7) uses a [computer-checked certificate](gs75/verify.cpp). [Five Lean lemmas](gs75/lean/Minimum.lean) cover local steps. The six-whole-line result is [established work](REFERENCES.md#defining-a-plane-in-gs75).

## GS74 · Can we recover the geometry?

**A and E never succeed together on a recorded test. Yet the pattern tells us which line connects them.** In the [first grid](gs74/README.md) the reader finds a plane with thirteen points and thirteen lines. Twelve of each are visible. Each should have four successes.

| What the reader sees | What it recovers |
|---|---|
| A, E, I and K have only three successes each | One missing line through those four points |
| Tests 1, 2, 9 and 10 have only three successes each | One missing point M on those four lines |

[**Try the interactive plane**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.19.0/explore.html) · [**Read the 16-page paper**](gs74/geometry.pdf) · [Methods and results](gs74/README.md) · [Release](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.19.0)

[The proposed theorem](gs74/geometry.pdf#page=2) starts with the complete GS73 experiment and keeps only the grid of successes and failures. From effective order five onwards it determines the projective points, lines, planes and higher subspaces up to a change of coordinates and field automorphism. The grid can even reveal [addition and multiplication](gs74/geometry.pdf#page=13). On fifteen new grids, all [31,307 pairs of observed points](gs74/data/results.txt) gave the correct visible line membership.

**What is lost?** With independently shuffled axes, [two systems](gs74/geometry.pdf#page=11) have identical incidence patterns. In one every nonzero direction succeeds against itself. In the other just seven of fifteen do. Keeping the matching recovers the pairing up to scale in the chosen coordinates.

> **Research status** · AI-assisted working paper for independent review. The global reconstruction is a written proof. [Lean checks four algebraic steps](gs74/lean/Incidence.lean). The guarantee needs all invertible hits. [A partial sample](gs74/geometry.pdf#page=12) can hide whether three points are collinear.

## GS73 · Can yes and no reveal dimension?

**A complete grid of successes and failures gives the effective order of a linear recurrence.** Erase the prime, every numerical value and all labels. Shuffle the two axes separately and merge repeated patterns. The following example still gives order four.

| Row | A | B | C | D |
|---|---|---|---|---|
| 1 | Yes | Yes | Yes | Yes |
| 2 | No | Yes | No | No |
| 3 | Yes | Yes | No | No |
| 4 | No | Yes | No | Yes |

Choose row 3 and keep A and B. Choose row 2 and keep B. No path can make more than two cuts. [Add two to the longest chain](gs73/binary.pdf#page=2) for the effective order. Each cell asks whether a fourth predicted term is exactly zero. The theorem uses all invertible hits in the multiplicative recurrence model at a fixed anchor. The reader recovered the correct order in [20,596 of 20,596 tables](gs73/data/score.txt).

[**Try the four grids**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.18.0/explore.html) · [**Read the paper**](gs73/binary.pdf) · [Reproduce the study](gs73/README.md) · [Release](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.18.0)

**A single trajectory has a limit.** [Two sequences modulo seven](gs73/binary.pdf#page=11) give exactly the same pattern of zeros forever. Their orders are four and five. [A family with the same ambiguity](gs73/binary.pdf#page=12) makes the difference arbitrarily large.

> **Research status** · AI-assisted working paper for independent review. [Lean checks the dimension bound](gs73/lean/Staircase.lean). The proof of equality includes a [printed list of 26 small binary cases](gs73/binary.pdf#page=9). The [triangular rank bound](REFERENCES.md#triangular-patterns-in-gs73) is established mathematics.

## GS72 · When do three hits force a fourth?

**The rounded prediction can be perfect even when the actual term misses.** Here is the plastic recurrence at prime 211. Add the two sides and subtract the origin.

| Reading | Origin | Side A | Side B | Predicted | Measured |
|---|---:|---:|---:|---:|---:|
| Position | 27 | 30 | 18 | 21 | 21 |
| Full tick | 83 | 90 | 55 | 62 | 65 |

At tick 62 the recurrence gives 118 modulo 211. Its zero comes three ticks later. [Try the two readings](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.17.0/explore.html) · [Read the paper](gs72/native.pdf) · [Check the data](gs72/README.md) · [Release](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.17.0)

**An exact test for ordinary linear outputs.** Build a matrix from consecutive terms by putting term i + j in row i, column j. If its rank is r, with r at least two, the table of actual fourth outputs has [rank r − 2](gs72/native.pdf#page=3) across all invertible multiplicative settings at a fixed hit. Exactly rank two guarantees universal closure. The [census](gs72/data/check.txt) agrees in 20,596 tables.

**Smaller families can keep perfect time.** At prime 269 one ordinary six-term trace gives [13 cycles with 21 rotations each](gs72/native.pdf#page=12). Every start has one hit and all 74,529 anchored squares agree. [Six is the minimum](gs72/native.pdf#page=10) for an irreducible recurrence on a multiplicative coset with multiple time orbits, a unique hit and a full period divisible by three. A split recurrence can do it at four.

> **Research status** · AI-assisted working paper for independent review. [Lean verifies the central rank drop](gs72/lean/Native.lean). The spanning lemma and the minimum-degree result have written proofs. [One ordinary sequence](gs72/native.pdf#page=13) gives a way to see the rank law with no catalogue of starts.

## GS71 · How much of the clock can we recover?

**Nine first-hit positions are enough to recover the missing sequence labels in four dimensions.** Use an origin, then one and five steps along each direction. The [sharp count is twice the dimension plus one](gs71/universal.pdf#page=2) for fixed measurements of any affine clock with three subdivisions, known coordinates and a period of at least seven. If the labels are constant, their common value stays ambiguous.

[**Try all seven systems**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.16.0/explore.html) · [**Read the paper**](gs71/universal.pdf) · [Reproduce the results](gs71/README.md) · [Release](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.16.0)

We built integer recurrences from the golden and silver ratios, the plastic and tribonacci constants, 2, 10 and 3/2. With the labels hidden, every pairing of systems agreed on [1,518 equations among 64 points](gs71/universal.pdf#page=9). Moving one point removed 101 equations and added 59. The equations identified the point and its displacement.

| Test | Result |
|---|---|
| [New sample with all three labels on the grid](gs71/data/repeat/results.txt) | All 21 mixed pairs recovered both exact equation sets |
| [Nine designed readings](gs71/data/probes-report.txt) | All 3,120 ordered values recovered across the 48 clocks with varying labels |
| [A related tribonacci base](gs71/universal.pdf#page=11) | The period triples and the new position contains the old position and label |

> **Research status** · AI-assisted working paper for independent review. [The measurement matters](gs71/universal.pdf#page=12). The ordinary plastic trace breaks the one-tick prediction on a square. How these results relate to greedy digit expansions is open.

## GS70A · Which relations survive the clocks?

**A genuine square stays within one tick of the fourth-corner prediction. For a false square, only finitely many eligible primes can keep the discrepancy within any fixed tolerance.** The [proposed proof](clock-relations/separation.pdf#page=3) extends to arbitrary fixed integer relations on an independent catalogue.

[Read the five-page supplement](clock-relations/separation.pdf) · [Reproduce the check](clock-relations/README.md) · [Results](clock-relations/results.txt)

On the 3,733 known long equations, two saved clocks detected every single sign reversal tested. [Page 4](clock-relations/separation.pdf#page=4) explains why one sufficiently large eligible clock would determine all 833 layers in principle. No practical one-prime decoding of that table is claimed. This working note follows v0.15.0 and awaits independent review.

## GS70 · First hits and the bent grid

**One prime can reveal all 32,640 distances in a nine-switch catalogue.** The [one-clock reader](gs70/clock.pdf#page=4) receives 256 anonymous first-hit positions and their repeat interval. It recovered the entire folded cube for 15 of 33 eligible primes in a second batch. For the others it left extra edges and declined to choose.

[**Try the two dials**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.15.0/explore.html) · [**Read the paper**](gs70/clock.pdf) · [Reproduce GS70](gs70/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

**A bend hidden from the marks.** Prime 4,951 chooses member zero at all four corners of both grids. Its first hits repeat every 825 terms. Use the first three corners to predict the fourth.

| Third sign | ++ | −+ | +− | Predicted −− | Measured −− |
|---|---:|---:|---:|---:|---:|
| Fixed positive | 252 | 622 | 261 | 631 | 631 |
| Product of the first two | 252 | 81 | 545 | 374 | 631 |

The [product setting](gs70/clock.pdf#page=9) moves the prediction by 257 ticks. Across 30 fresh primes, the first-hit positions detected the bend on all 960 oriented squares. The sequence choices detected it on 96. In a [different experiment](gs70/clock.pdf#page=8) 188 of 200 primes distinguished all five known fold gaps by their offsets.

> **Research status** · AI-assisted working paper for independent review. On the sparse 401-switch table the same 399 short relations required [31 ordinary tests or four clocks](gs70/clock.pdf#page=7) in the tested order. The cost per prime differs. Practical recovery of all 833 layers from a smaller set of primes is open. [Ten Lean statements](gs70/lean/Clock.lean) check local parts of the argument.

## GS69 · All 833 layers from prime agreements

**None of the four numbers at the last layer is divisible by three. Their weighted sum has 832 trailing zeros in base three.** Reverse any one sign and even the first division fails.

[**Try the equations**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.14.0/explore.html) · [**Read the proof**](gs69/balanced.pdf) · [Reproduce GS69](gs69/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

At each group of three sequences, keep only which of 402 primes chose the same sequence. Keep the lists of groups we want to study. Can we read all 833 layers without ever building the hidden switch settings?

| What the comparisons give us | What follows |
|---|---|
| 401 independent groups and 399 short equations | [Every coefficient is −1, 0 or 1](gs69/balanced.pdf#page=4) in the resulting basis |
| 3,733 further groups | [Exact depths](gs69/data/report.txt) from 0 through 833, one panel at each depth |
| Four group values per layer | [Weights 1, 2, 4 and 8](gs69/balanced.pdf#page=9) in different orders and signs expose all 833 powers at one scale |

**Why the measurements matter.** The [sharp minimum is 800 groups](gs69/balanced.pdf#page=5) for guaranteeing that these pivots work on every possible extra group in every compatible linear sign model. Fewer might suffice for the particular depths. In a [seven-switch example](gs69/balanced.pdf#page=10) the very same observations allow depths one and two.

> **Research status** · AI-assisted working paper for independent review. GS69 reuses the designed GS62 observations. We need to know where each agreement occurred. The 833 sums are combinations of measured group values. Only the first seven layers appear individually. [Nine Lean declarations](gs69/lean/Balanced.lean) check local steps. [Recurrence checks](gs69/data/score.txt) cover all 5,466,798 decisions.

## GS68 · Successive directions from prime agreements

**Seven primes reveal six layers.** Erase the prime values and the names of the sequences. Under the [chain condition](gs68/directions.pdf#page=3), just 21 pairwise agreement counts recover the order up to the first pair and give the size of every layer.

[**Explore the seven primes**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.13.0/explore.html) · [**Read the paper**](gs68/directions.pdf) · [Reproduce GS68](gs68/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

A prime chooses a member of a group if it divides a term of that sequence. Each next prime reaches precisely the groups where its predecessor agrees with prime 19.

| Prime | Groups reached | Agrees with 19 |
|---:|---:|---:|
| 19 | 16,384 | 16,384 |
| 811 | 16,384 | 5,464 |
| 919 | 5,464 | 1,822 |
| 21,871 | 1,822 | 608 |
| 2,659,879 | 608 | 205 |
| 18,445,159 | 205 | 60 |
| 101,419,939 | 60 | 25 |

**Recovering the directions.** Withhold all seven rows. At each group keep only which of sixteen other primes agree. From those partitions and fifteen panel positions the [four-group equations](gs68/directions.pdf#page=5) recover six successive directions with one common choice of sign. The [held-out check](gs68/data/six.txt) matches all 98,304 changes, agreements and misses.

**Going further.** At 401 switches the same test recovers eleven layers. On a different table the decoder identifies the 800 unmarked references, infers the signs internally and recovers a common coordinate through 833 powers of three. Only seven layers appear on individual measured groups. [Weighted sums of four](gs68/directions.pdf#page=13) expose all 833. Matching two quartets recovers 1, 2, 4, 8 up to order and signs.

> **Research status** · AI-assisted working paper for independent review. The catalogue was [deliberately selected](gs68/directions.pdf#page=8). [Ten Lean declarations](gs68/lean/Agreement.lean) check local steps. Pair counts alone cannot certify the sampling condition. The depth-833 experiment reconstructs integer relations from complete prime answers.

## GS67 · What a prime sees at the missing corner

**Three primes agree on exactly 43 of 128 groups. A fourth prime reaches precisely those 43.** We can predict the entire set from eight answers once we know the panel.

[**Read the proof**](gs67/visible.pdf#page=4) · [**Explore the four primes**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.12.0/explore.html) · [Reproduce GS67](gs67/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

Each group holds three sequences. A prime chooses a member if it divides a term. Multiply the eight choices in [panel order](gs67/visible.pdf#page=5) by 1 through 8, add, and take the remainder modulo three.

| Prime | Eight choices | Remainder | Groups reached |
|---:|:---:|---:|---:|
| 15,139 | 20011210 | 0 | 128 |
| 412,219 | 20011210 | 0 | 128 |
| 562,519 | 20011210 | 0 | 128 |
| 114,484,429 | 01020122 | 1 | 43 |

At the nearest missing corner the sign matrix loses one rank modulo three. One dependence forces the remainder to vanish for a full response. The lost direction specifies the 43 groups. The exact index of three makes the converse work. The [same fraction](gs67/visible.pdf#page=5) persists in both standard GS65 extensions.

**Where the test stops working.** At index nine, [four other primes](gs67/visible.pdf#page=9) give identical answers on the panel. Only three reach every group. One extra answer identifies the partial prime in this example. The [general bound](gs67/visible.pdf#page=10) gives four extra questions in the worst case at depth eleven when all levels are represented.

> **Research status** · AI-assisted working paper for independent review. [Lean](gs67/lean/Visible.lean) checks the central implication from the row and subgroup identities. The [direct recurrence tests](gs67/data/direct.txt) and the individual-prime proof need no theorem about the distribution of primes. The [23 possible records](gs67/data/levels.txt) at depth eleven are a result in the finite model.

## GS66 · Why three?

**Three is a sharp threshold.** If the gap is at least three, a missing digit must show up in a split of one or two fixed weights. At gaps one and two, even testing every nonconstant split can miss a hole.

[**Read the pairing proof**](gs66/gap.pdf#page=3) · [**Try the four examples**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.11.0/explore.html) · [Reproduce GS66](gs66/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

In the eight-weight problem, each side of a balance weighs 18. The free weights 1, 2, 4, 8 supply every sum from 0 to 15. The gap is **18 − 15 = 3**. Four free weights can make at most 16 distinct sums. A smaller gap would require more. [The proof at eight](gs66/gap.pdf#page=4) also rules out a larger gap.

| Weights | Possible gaps with complete digits | Keeping the original assignments |
|---|---|---|
| 8 | 3 | 3 |
| 12 | 1 through 4 | 1 through 3 |
| 16 | 1 through 5 | 1 through 3 |
| 32 | 1 through 9 | 1 through 3 |

[The general range](gs66/gap.pdf#page=5) assumes that every nonconstant split can be balanced. Keeping the original assignments means adding two fixed and two free weights at each step. Equal new sums preserve three.

**Where the powers enter.** Complete the sign matrix with the column closest to balance at the missing corner. Its [normalized determinant equals the gap](gs66/gap.pdf#page=9). Three is the only inherited gap that makes this completion lose rank modulo three. Later steps can [multiply by any integer from two onward](gs66/gap.pdf#page=10).

> **Research status** · AI-assisted working paper for independent review. [Lean](gs66/lean/Gap.lean) checks the threshold theorem. The matrix and counting arguments have written proofs. The gap alone does not explain the three member names or the multiplier 18 in the original recurrence.

## GS65 · The hierarchy of consecutive weights

**The original seven balances extend to an infinite family.** Fifteen equations force the weights 1 through 16 up to scale. The original eight-row array sits inside the new one. Every further doubling keeps the entire earlier array.

[**Read the proof**](gs65/hierarchy.pdf) · [**Explore the balances**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.10.0/explore.html) · [Reproduce the results](gs65/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

| Weights | Equal total on each side | Independent balances |
|---|---:|---:|
| 1 through 8 | 18 | 7 |
| 1 through 16 | 68 | 15 |
| 1 through 32 | 264 | 31 |
| 1 through 64 | 1,040 | 63 |

Start with **column 8** of the [16-row example](gs65/hierarchy.pdf#page=2). One side contains 3 and the entire group 1, 2, 4, 8, 10, 11, 14, 15. That group totals 65. The other seven weights total 68. The [converse](gs65/hierarchy.pdf#page=4) explains when just one division forces a consecutive list.

* [Adding four rows](gs65/hierarchy.pdf#page=6) works at every multiple of four from eight. The missing corner stays three beyond the available digit range.
* [Doubling](gs65/hierarchy.pdf#page=7) also keeps one column for every nonconstant split on a smaller set of rows. At 16 there are 657 equal divisions overall. Fifteen suffice.
* [All six levels through 256](gs65/hierarchy.pdf#page=12) fit inside one 401-switch panel and survive each step from depth 0 to 48.

> **Research status** · AI-assisted working paper for independent review. [Lean](gs65/lean/Doubling.lean) checks the 15 equations and the general inequality. The infinite construction has a written proof. A [counterexample at 72](gs65/hierarchy.pdf#page=10) shows that the maximum property at eight does not extend.

## GS64 · The missing corner

**Why did the same eight weights appear at depths 545, 831 and 833?** Seven special digits fit seven corners of a cube. Extend the rule to the eighth corner. With binary place values, exactly two values of that corner force the weights 1 through 8.

[**Read the proof**](gs64/missing.pdf) · [**Explore the missing corner**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.9.0/explore.html) · [Reproduce the results](gs64/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

Start with the digit v and move to three neighbours a, b and c. Give parallel edges equal increments. The missing value is **h = a + b + c − 2v**. In the full-rank binary construction, h lies between −3 and 18. At either endpoint the four new coefficients have absolute values **3, 5, 6, 7**. They complete the four binary weights **1, 2, 4, 8**.

| Earlier example | Four digits in order a, b, c, v | Missing value | All eight weights? |
|---|---|---:|---|
| 545 | 9, 7, 5, 12 | −3 | Yes |
| 831 in GS60 | 9, 10, 7, 4 | 18 | Yes |
| 832 | 4, 8, 10, 5 | 12 | No |
| 833 | 6, 7, 5, 0 | 18 | Yes |

The [short proof](gs64/missing.pdf#page=4) uses linear independence. The [earlier determinant sums](gs64/missing.pdf#page=6) also explain why the 24 positive endpoint choices contribute the most in both fixed matrices.

* **Change the place values.** With 4, 6, 7, 8, [all 48 full-rank settings](gs64/missing.pdf#page=11) force the other four weights to be 1, 2, 3, 5. The missing corner is either 9 or 16. Only 16 survives the GS63 bounds for depth 834 with its fixed groups.
* **Hold the geometry fixed.** With the GS62 fixed groups, [all nine profiles work at every depth from 0 to 833](gs64/data/panels.txt). Each series keeps the seven special columns unchanged.
* **Change one sign at a time.** On a different set of groups, [one sign change per step](gs64/missing.pdf#page=9) carries the depth from zero to any prescribed E using 11 + 3E switches. The 401-switch example gives [912 paths through 130](gs64/data/paths.txt).

> **Research status** · AI-assisted working paper for independent review. The recurrence also has multiplier 18. No link between that multiplier and the missing value is proved. Depth 834 remains open.

## GS63 · Seven switches, eight weights

**There are seven ways to split the weights 1 through 8 into two equal totals of 18. The original depth-833 panel uses all seven.** We can recognise them from a single panel, even after scrambling the rows and switches.

[**Read the paper**](gs63/structure.pdf) · [**Explore the seven balances**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.8.0/explore.html) · [Run the checks](gs63/README.md#reproduce) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

In that panel, seven switches divide 401 rows into four recurring types and four individual exceptions, allowing sign reversal. Associate one weight with each type or exception. Every switch in this set puts 18 on either side. We found the same geometry at 545 and in the earlier 831 construction.

| Depth | Four fixed types, absolute weights | Four changing rows |
|---|---|---|
| 545, earlier 831 and 833 examples | 3, 5, 6, 7 | 1, 2, 4, 8 |
| 834 if possible with the GS62 fixed groups | 1, 2, 3, 5 | 4, 6, 7, 8 |

The [reader](gs63/recognize.py) identified all seven switches and the four changing rows in [834 out of 834 panels](gs63/data/reader.txt). A separate [integer inequality](gs63/structure.pdf#page=8) eliminates the alternative weights 6, 6, 6, 9. Reaching depth 834 with these fixed groups is now equivalent to hitting any one of [24 exact sums](gs63/data/targets.txt).

> **Research status** · Depth 834 remains open. The maximum achieved is 833. The exclusion uses one particular set of 397 groups. The classification of cube hyperplanes has [earlier literature](REFERENCES.md#seven-balances-in-gs63). The paper is an AI-assisted draft for independent review.

## GS62 · Every depth through 833

**We reached 832 and 833. With a new set of 397 groups fixed, changing just four groups gives every depth from 0 to 833.**

[**Read the paper**](gs62/through.pdf) · [**Explore the four rows**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.7.0/explore.html) · [Run the checks](gs62/README.md#reproduce-from-this-folder) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

A depth of 833 means that a single Smith entry of the recovered sign matrix contains 833 factors of three. We can give the whole list of entries for this example. It starts with 1, continues with 399 copies of 2 and ends with **2 × 3⁸³³**. Changing four groups lets us choose the exponent on that last entry.

We kept the 401 catalogue factors and the same 402 testing primes. We chose new signs before making the binary matrix and measured the primes on the new groups. The original decoder recovered 832 and 833. A [calculation using the common rows](gs62/through.pdf#page=8) recovered all 834 depths in scrambled order. We verified [5,466,798 distinct yes/no answers](gs62/data/ladder-direct.txt) directly from the recurrence.

| Which groups stay fixed? | Maximum depth at 401 switches |
|---|---|
| The 397 in GS61 | Exactly 831 |
| The new 397 in GS62, with four rows of weights 1, 2, 4, 8 | Exactly 833 |
| The new 397 with arbitrary additions | 833 or 834 |
| Any design | Between 833 and 841 |

Of the [two patterns](gs62/through.pdf#page=9) left open by GS62, [GS63](gs63/structure.pdf#page=10) leaves only 4, 6, 7, 8.

> **Research status** · AI-assisted working paper for independent review. The local plan targeted 832. The additional depth and complete interval were exploratory. [Five Lean declarations](gs62/lean/Orientation.lean) verify parts of the argument. [Scope and verification](VERIFICATION.md#gs62-proof-and-verification)

### A practical test for linear solvers

[Try the GS62 benchmark](benchmarks/gs62/README.md) · [Known answers](benchmarks/gs62/probe.py) · [Mixed-precision results](benchmarks/gs62/variants.csv)

A fixed right-hand side and just four changing columns give four exact answers that divide by three at each step. We checked all 834 systems in rational arithmetic. In a CPU trial, a mixed-precision solver switched to double precision on 39 of 54 selected GS62 cases and none of 54 matched controls. The [technical supplement](benchmarks/gs62/README.md) includes the generator and a check of the fallback rule. The supplement records one nonfinite solver return caught by the retry rule.

## GS61 · Why the last four rows stop at 831

**All eighteen remaining patterns are excluded.** With the [397 specified groups](gs61/ceiling.pdf#page=2) fixed, the largest depth is exactly **831**. This holds even when adding more than four groups. GS62 changes those fixed groups and raises the global lower bound to 833.

[**Read GS61**](gs61/ceiling.pdf) · [**Explore all 18 patterns**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.6.0/explore.html) · [Run the proof checks](gs61/README.md#reproduce-from-this-folder) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

GS60 recovered a factor of 3⁸³¹ in a single Smith entry from 402 prime observations. We then asked if changing the last four rows could add one more factor of three. Seventeen patterns cannot make the determinant large enough. The last one, **6, 6, 6, 9**, can exceed the target by 3.77%. The exact target is out of reach.

| What a solution would need | Distance from the same point |
|---|---:|
| Enough contribution from its digits | Below 51 |
| Compatibility with the fixed integer rows | Above 51.4 |

The [two distance bounds](gs61/ceiling.pdf#page=6) are incompatible. To go deeper we have to replace at least one of the fixed groups.

> **Research status** · AI-assisted working paper for independent review. Two internal calculations with exact arithmetic agree. [Six Lean declarations](gs61/lean/Separation.lean) verify supporting inequalities. [Scope and verification](VERIFICATION.md#gs61-proof-and-verification)

## GS60 · Four rows and a power of three

**The same 402 primes now reveal a depth of 831, up from 512.** We measured new groups of recurrence sequences with the 401-switch catalogue from GS59. The largest testing prime is 449,299. The number 3⁸³¹ has 397 digits and occurs in a single Smith entry of the recovered sign matrix.

[**Read GS60**](gs60/concentration.pdf) · [**Try one sign change**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.5.0/explore.html) · [Run the decoder](gs60/README.md#reproduce-from-this-folder) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

Two special groups agree on one switch and oppose each other everywhere else. Their sign rows add to twice that one coordinate. Subtracting this sum from any of the other 399 rows flips exactly that switch and preserves all the integer Smith entries. Every subset works. This gives **2³⁹⁹ distinct panels** on the labelled groups.

| Change one sign in the original panel | Number of changes | Result |
|---|---:|---|
| Special switch outside the two anchors | 399 | Depth stays at 831 |
| Special switch at an anchor | 2 | Two groups coincide |
| Any other switch | 160,400 | Depth falls to 15 or less |

The [GS60 bounds](gs60/concentration.pdf#page=11) were **831 to 838** at 400 switches and **831 to 841** at 401. GS62 improves the latter to **833 to 841**. Reaching 841 would require every pair of groups to differ in at least 34 positions, even after reversing all signs.

> **Research status** · AI-assisted working paper for independent review. The unchanged decoder recovered 831 with the original 800 references and one target panel. We checked [2,413,206 distinct yes/no decisions](gs60/data/family.txt) against the recurrence. The new construction was exploratory. [Prajapati’s recent preprint](REFERENCES.md#prescribed-determinants-and-gs60) inspired the search. [Scope and verification](VERIFICATION.md#gs60-proof-and-verification)

## GS59 · How deep can finite observations see?

**402 selected primes revealed a factor of 3⁵¹² in the relationships between groups of sequences.** The largest testing prime was 449,299. The recovered power has 245 digits.

A prime gives one of three answers at each group in the experiment. We hide the primes, scramble the member names independently in each group and keep track of which answers came together. With 800 reference groups we can recover the sign coordinates of the other groups and calculate their integer invariants.

[**Read GS59**](gs59/depth.pdf) · [**Try the offline explorer**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.4.0/explore.html) · [Run the decoder](gs59/README.md#reproduce-from-this-folder) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

| Two panels sharing 399 of 401 groups | Exponents of three above zero | Largest power |
|---|---|---|
| Separate | 74, 78, 360 | 3³⁶⁰ |
| Linked by two sign changes | 512 | **3⁵¹²** |

Both panels have the same absolute determinant. The **depth** measures how many factors of three occur together in a single entry of the Smith normal form. These powers describe the panels. Each individual measurement still has only three possible answers.

The [planned tests](gs59/data/score.txt) recovered all 129 panels, including single depths from 1 to 100. The comparison above came later. GS59 gave [bounds of 512 and 841](gs59/depth.pdf#page=13) at 401 switches. GS60 raised the lower bound to 831 and GS62 reached 833.

An isolated frequency table gives much weaker evidence in our nine-group example. The [scan through one billion](gs59/depth.pdf#page=5) picked up five exceptional answers at depth one and none at depth two. The statistical model and the finite reconstruction have [different assumptions](VERIFICATION.md#gs59-proof-and-verification).

> **Research status** · AI-assisted working paper for independent review. The reconstruction uses known group boundaries, a designated reference subset and exact joint observations. [Five Lean declarations](gs59/lean/Reference.lean) check one step. The existence proof on page 14 lets us choose the catalogue.

## GS58 · Why one pattern stands out

**Two primes agree on four choices. Their fifth choice tells us whether they reach the other eleven groups.** In a catalogue of 48 recurrence sequences arranged in 16 groups of three, consider the five neighbours of group 14. A prime reaches a sequence when it divides any term.

| Prime | Group 15 | Group 12 | Group 10 | Group 6 | Group 1 | Groups reached |
|---:|---:|---:|---:|---:|---:|---:|
| 919 | 2 | 2 | 1 | 0 | 0 | **5** |
| 13,339 | 2 | 2 | 1 | 0 | 2 | **16** |

The entries name the chosen members. Add the first four and subtract the last, which is written in the opposite orientation. The sums are 5 and 3. A multiple of three forces all sixteen groups to be reached. Otherwise the prime stops at the five neighbours. This rule applies whenever a prime chooses exactly one member in each of the five neighbours of a single centre, with signs set by the orientation.

[**Read GS58**](gs58/frequency.pdf) · [**Try the five answers offline**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.3.0/explore.html) · [Data and code](gs58/README.md) · [Proof in Lean of the finite rule](gs58/lean/Neighbours.lean) · [Progress](PROGRESS.md)

The scan through 250 million found **8,674 five-only cases among 94,996,258 eligible prime–centre pairs** across four catalogues. That is 91.31 per million, against a limiting prediction of 91.48. The frequency argument uses GS57's analytic input. The finite five-or-sixteen rule follows directly from the congruences.

There is another way to recognise the preferred word. Keep only the tests selecting four sources and count repeated observations. Even with the labels erased, the most frequently selected third of the rows recovered the preferred word at all 12 checkpoints. Counting each distinct set once failed in all four catalogues at the final cutoff. [Why repetitions matter](gs58/frequency.pdf#page=10)

## GS57 · Do primes attain the maximum?

**Every allowed pattern gets infinitely many prime witnesses.** That is the main claim of GS57. For every admissible catalogue with d ≥ 5 factors, GS57 argues that primes realise all **3ᵈ full patterns**. Each pattern occurs for a positive proportion of primes. Even the tests that select just four sources recover the entire family.

[**Read the 14-page paper**](gs57/maximum.pdf) · [**Download the interactive explorer**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.2.0/explore.html) · [Evidence and code](gs57/README.md) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

> **Research status** · AI-assisted working paper for independent review. The argument uses a [Dedekind zeta result](https://math.mit.edu/~drew/erh/) in the estimate on page 7. Six Lean lemmas check the arithmetic reduction and the final sums. The proof as a whole awaits independent review. [Scope and dependencies](VERIFICATION.md#gs57-proof-and-verification)

### What does one prime tell us?

A **source** is a sequence of numbers. If two consecutive terms are *a* and *b*, the next is **18b − a**. A prime selects a source if it divides any term.

With five factors, the 48 sources form 16 groups of three. Each additional factor doubles the number of groups. A **full pattern** picks one member in every group.

Here are two actual primes in a five-factor catalogue. The first selects just four sources. The second makes exactly those choices and continues across the other twelve groups. A dash means the prime misses the whole group. Zero is a member name.

![Prime 101,346,499 selects members 2, 0, 0 and 1 only. Prime 514,711 repeats those four choices across all 16 groups.](witnesses.svg)

The first four groups form a square. Opposite corners have equal sums modulo three. The sums are 2 + 1 and 0 + 0, which both leave a remainder of zero when divided by three. On each such square any three choices determine the fourth. The complete collection of four-source tests lets us recover the groups, find the squares and reconstruct **all** full patterns, even after the original names have been erased. [Check the example](gs57/data/example.txt) · [See the reconstruction](gs57/maximum.pdf#page=9)

### One pattern gets an extra share

Let R = 3ᵈ be the number of full patterns. Among primes that give a full pattern, the limiting share is **9R / (10R − 1)** for the all-zero pattern and **1 / (10R − 1)** for each other pattern.

At eight factors, that makes the zero pattern **59,049 times as frequent** as any particular alternative in the limit. [Derivation on page 11](gs57/maximum.pdf#page=11)

We scanned through 150 million using four disjoint lists of factors. The table compares the observed fraction of full responses selecting member zero everywhere with the proposed limit.

| Factors | Full patterns seen / predicted | Observed zero share | Limiting zero share |
|---:|---:|---:|---:|
| 5 | 243 / 243 | 90.0414% | 90.0371% |
| 6 | 729 / 729 | 90.0062% | 90.0123% |
| 7 | 2,187 / 2,187 | 90.0016% | 90.0041% |
| 8 | 6,561 / 6,561 | 90.0049% | 90.0014% |

All **9,720** full patterns appeared across the four catalogues. The five-factor scan reached just 3,721 of the 12,420 possible four-source sets. The proof gives no deadline for the first occurrence. [Study plan](gs57/plan.md) · [All counts](gs57/data/summary.txt) · [First witnesses](gs57/data/words.csv)

### Why a tree appears

[GS56](gs56/local.pdf#page=4) classifies compatible square equations by trees with named edges and one colour marked. Each filled vertex contributes one independent choice among three answers.

![Three seven-edge trees. The centre of a star gives three patterns, a path gives 81, and all the leaves of a star give 2,187.](trees.svg)

All three trees pass the ordinary cube test. A stronger condition on diagonal rectangles forces the star with its leaves marked when the supports are known. GS57 addresses [the original arithmetic question](HYPOTHESIS.md) of why primes supply the required tests and attain that maximum. [Related work](REFERENCES.md) connects this to multidimensional consistency, VC theory, one-step nilspaces and affine Cartesian codes.

## The original prime tests

**How much can you learn about a sequence without seeing a single term?** Pick a prime and ask whether it divides any term. The answer is one bit. In a catalogue of 1,536 pairs, eleven carefully chosen answers identify the pair. The two reflected sequences in a pair give identical answers.

Start with pair 1,002 in the [GS14 decoder](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.26.0/decoder.html). Advance the sequence by 17 steps, then switch to its reflection. The numbers change while the eleven answers stay the same. In the [GS15 repair demo](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.26.0/repair.html), try one wrong answer and one missing answer. Why do 18 tests now suffice? The [GS17 diagrams](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.26.0/geometry-match.html) show how the answers fit together. Download each HTML file and open it locally. All three work offline.

| Study | Question | Evidence |
|---|---|---|
| [GS14](gs14/README.md) | Can eleven answers identify the pair? | [Catalogue](gs14/catalog.csv) · [Proof and assumptions](gs14/optimal.md) |
| [GS15](gs15/README.md) | How many tests can correct one wrong answer? | [Proof](gs15/proof.md) · [Recovery trials](gs15/trials.csv) |
| [GS16](gs16/README.md) | Why does one error plus a known missing position require 18 fixed tests? | [Paper](gs16/optimal.pdf) · [Lean checks](gs16/lean/Bounds.lean) |
| [GS17](gs17/README.md) | Where do a nine-point plane and a cube appear? | [Illustrated paper](gs17/geometry.pdf) · [Pairings](gs17/matchings.csv) |

[GS54](gs54/README.md) takes this same catalogue, hides the identities and asks which relationships survive. [GS74](gs74/README.md) studies a different geometry. Its missing-line example has thirteen points, while the grid in GS17 has nine. [Explore the four Emergent Mathematics experiments](https://github.com/PolyLabs-research/emergent-mathematics).

The guarantees concern this known catalogue and precisely specified damage to the answers. A missing position must be marked. The general existence argument uses additional distribution assumptions. These AI-assisted working papers await independent review. To check all four studies from this repository, run `bash verify.sh --catalogue`. [Requirements and optional checks](VERIFICATION.md#prime-tests-and-reflection-pairs)

## Studies in v0.25.0

| Study | Question | Files |
|---|---|---|
| **GS80** | Can a learner recognise insufficient evidence and find the smallest additional measurement? | [Paper](gs80/evidence.pdf) · [Lean](gs80/lean/Evidence.lean) · [Replay](gs80/README.md) |
| **GS79** | Can a network find all 32 useful six-way groups without examining all 924? | [Paper](gs79/selection.pdf) · [Lean](gs79/lean/Selection.lean) · [Replay](gs79/README.md) |
| **GS78** | Can one network decide which order of relationship is needed on unfamiliar panels? | [Paper](gs78/transfer.pdf) · [Lean](gs78/lean/Transfer.lean) · [Replay](gs78/README.md) |
| **GS77** | Can a network discover useful relationships in anonymous reports? | [Paper](gs77/discovery.pdf) · [Cases](gs77/data/pairs.csv) · [Checks](gs77/README.md) |
| **GS76** | Can a network trained on geometry choose measurements on unfamiliar panels? | [Paper](gs76/network.pdf) · [Training](gs76/train.py) · [Checks](gs76/README.md) |
| **GS75** | How few answers determine the lines on the named points? | [Paper](gs75/minimum.pdf) · [Lean](gs75/lean/Minimum.lean) · [Checks](gs75/README.md) |
| **GS74** | Can the binary pattern determine projective coordinates and missing incidences? | [Paper](gs74/geometry.pdf) · [Lean](gs74/lean/Incidence.lean) · [Checks](gs74/README.md) |
| **GS73** | What dimension survives when every numerical value is erased? | [Paper](gs73/binary.pdf) · [Lean](gs73/lean/Staircase.lean) · [Checks](gs73/README.md) |
| **GS72** | When do ordinary recurrence hits force a fourth, and when can a smaller family still work? | [Paper](gs72/native.pdf) · [Lean](gs72/lean/Native.lean) · [Checks](gs72/README.md) |
| **GS71** | When do different recurrences give the same equations, and how many positions recover the labels? | [Paper](gs71/universal.pdf) · [Lean](gs71/lean/Universality.lean) · [Checks](gs71/README.md) |
| **GS70** | What do first-hit positions reveal, and can we detect a bent grid? | [Paper](gs70/clock.pdf) · [Lean](gs70/lean/Clock.lean) · [Results](gs70/data/scores.txt) |
| **GS69** | Can we recover all 833 layers without reconstructing the switches? | [Paper](gs69/balanced.pdf) · [Lean](gs69/lean/Balanced.lean) · [Results](gs69/data/report.txt) |
| **GS68** | How far can prime agreements reveal hidden directions? | [Paper](gs68/directions.pdf) · [Lean](gs68/lean/Agreement.lean) · [Six layers](gs68/data/six.txt) |
| **GS67** | What does the rank loss tell a prime? | [Paper](gs67/visible.pdf) · [Lean](gs67/lean/Visible.lean) · [Prime examples](gs67/data/eight.txt) |
| **GS66** | Why is three the threshold? | [Paper](gs66/gap.pdf) · [Lean](gs66/lean/Gap.lean) · [Exact counts](gs66/data/checks.txt) |
| **GS65** | Can the weights double forever? | [Paper](gs65/hierarchy.pdf) · [Sixteen weights](gs65/data/standard16.txt) · [Construction](gs65/doubling.py) |
| **GS64** | Why do the same weights recur at different depths? | [Paper](gs64/missing.pdf) · [All profiles](gs64/data/panels.txt) · [Single-sign paths](gs64/path.py) |
| **GS63** | What does the 833 panel force at 834? | [Paper](gs63/structure.pdf) · [Integer check](gs63/quadratic.py) · [Targets](gs63/data/targets.txt) |
| **GS62** | Can a different set of 397 groups take us past 831? | [Paper](gs62/through.pdf) · [Certificate](gs62/certificate.py) · [All 834 panels](gs62/data/ladder.json) |
| **GS61** | Can changing the four final rows reach 832? | [Paper](gs61/ceiling.pdf) · [Proof](gs61/README.md) · [Distance checks](gs61/data/separation.txt) |
| **GS60** | How close can we get to the maximum using the same 402 primes? | [Paper](gs60/concentration.pdf) · [Certificate](gs60/certificate.py) · [Masked answers](gs60/data/observations.json) |
| **GS59** | How far into the powers of three can finite observations reach? | [Paper](gs59/depth.pdf) · [Methods](gs59/README.md) · [Masked answers](gs59/data/extra401.json) |
| **GS58** | What frequencies distinguish the preferred pattern? What do five nearby choices determine? | [Paper](gs58/frequency.pdf) · [Methods](gs58/README.md) · [Counts](gs58/data/neighbours.csv) |
| **GS57** | Why should every admissible catalogue attain the maximum? How frequently does each pattern occur? | [Paper](gs57/maximum.pdf) · [Methods](gs57/README.md) · [Lean](gs57/lean/Realisation.lean) |
| **GS56** | Which local equations determine the global space? | [Paper](gs56/local.pdf) · [Methods](gs56/README.md) · [Validation](gs56/data/validation.json) |
| **GS55** | After removing every full observation, do four positive answers suffice? | [Paper](gs55/four.pdf) · [Methods](gs55/README.md) · [65,610 witnesses](gs55/data/complete.txt) |
| **GS54** | How much geometry can anonymous intersections recover? When can pairwise counts mislead us? | [Paper](gs54/relations.pdf) · [Data and methods](gs54/README.md) |

Download the [v0.25.0 ZIP for GS54–80](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.25.0/golden-spectrum-v0.25.0.zip), extract it and open **gs80/explore.html** in a browser. Try choosing one group and then finding all groups in Archive III. All twenty-seven studies have offline demonstrations and a PDF in each study folder.

### Separate checks by Wren

[Wren’s research](wren/README.md) studies how to read a pattern directly from a prime. A [separate calculation](wren/gs56-check/results.md) agreed with the 16 checked statements on GS56 pages 4–7 and all 59,049 ten-factor witnesses in GS55. It also matched the remaining 6,531 eight-factor witnesses after fixing sign conventions on 30. Wren also reports [40 checks of selected GS57 claims](wren/gs57-check/results.md), including the reduction and the independence argument. The [GS59 comparison](wren/gs59-bridge/results.md) matched every one of the 161,202 coefficients for the 402 testing primes reused in GS60 and GS62. Wren also [wrote a decoder](wren/gs59-decoder/results.md) from the GS59 theorem. Rowan ran it on the new GS62 tables and [checked the full determinants directly](gs62/data/crosscheck.txt). Wren’s earlier checks exclude the GS57 analytic estimate and the GS60–64 matrix arguments.

### Reproduce the results

On Linux with Python 3.10 or newer, Bash, GNU core utilities, gzip and a C++20 compiler such as g++, run the following from the repository root. Quick replay uses only the Python standard library. Full replay of GS76 and GS77, and optional training in GS76 through GS78, also need NumPy. Leave assertions enabled.

~~~sh
bash verify.sh --quick
~~~

This checks the study manifests, earlier reconstructions, the GS57 summaries and diagram, the GS58 panel counts and probability calculations, the GS59 finite reconstructions, the GS60 certificate and joint tables, the GS61 exclusion proof, every depth in GS62, the GS63 classification and inequality, the GS64 profiles and paths, the GS65 nested balances, the GS66 gap census and panels, the GS67 observation bounds, the GS68 agreement tests, the GS69 group equations and signed sums, the GS70 timing and bend checks, the GS71 cross-system equations and carry predictions, the GS72 rank and timing examples, the GS73 binary reconstruction, GS74 geometry checks, the GS75 exclusion proof and adaptive strategy, GS76 explicit cost and inference checks, GS77 frozen decisions, parity and stopping experiments, GS78 transfer decisions and example checks, GS79 selection, histogram and enumeration checks, and GS80 active selection and verification bounds. For the new study alone, run `bash gs80/replay.sh`. Add `--quick` for a shorter check or `--train` to repeat training. For the full series allow about 1.5 GB of available memory for the largest search.

~~~sh
bash verify.sh --full
bash verify.sh --search
~~~

Full mode regenerates prime observations and checks witnesses against recurrence terms. Search mode repeats the two GS55 witness searches as well. The [GS80 Lean checks](gs80/README.md#reproduce), [GS79 Lean checks](gs79/README.md#reproduce), [GS78 Lean checks](gs78/README.md#reproduce), [GS75 Lean checks](gs75/README.md#proof-checks-and-limits), [GS74 Lean checks](gs74/README.md#proof-checks-and-limits), [GS73 Lean checks](gs73/README.md#proof-checks-and-limits), [GS72 Lean checks](gs72/README.md#proof-checks-and-limits), [GS71 Lean checks](gs71/README.md#proof-checks-and-scope), [GS70 Lean checks](gs70/README.md#proof-checks-and-limitations), [GS69 Lean checks](gs69/README.md#proof-checks-and-scope), [GS68 Lean checks](gs68/README.md#further-checks-and-scope), [GS67 Lean checks](gs67/README.md#reproduce), [GS66 Lean checks](gs66/README.md#reproduce), [GS65 Lean checks](gs65/README.md#reproduce), [GS64 Lean checks](gs64/README.md#additional-checks), [GS63 Lean checks](gs63/README.md#additional-checks), [GS62 Lean checks](gs62/README.md#formal-and-other-checks), [GS61 Lean checks](gs61/README.md#formal-and-other-checks), [GS60 Lean checks](gs60/README.md#formal-and-other-checks), [GS59 Lean checks](gs59/README.md#formal-and-other-checks), [GS58 Lean checks](gs58/README.md#scope-and-formal-checks) and [GS57 Lean and external proof checks](VERIFICATION.md#gs57-proof-and-verification) run separately.

### Authorship and review

Michael ([tripptytrip](https://github.com/tripptytrip)) directed the research and its questions. **Rowan** is the name used in these notes for the OpenAI assistant that helped develop the arguments, write and run the software, analyse the results and draft the papers. A second AI assistant, **Wren** (Claude, Anthropic), produced the work under [wren/](wren/PROVENANCE.md). Independent human review and a comprehensive priority search remain open.

Please report counterexamples, relevant earlier work or replications in [Issues](https://github.com/tripptytrip/golden-spectrum/issues). Include a page or file reference and, for a numerical discrepancy, the command and observed output. [Citation metadata](CITATION.cff) · [Font licence notices for GS54–56](gs56/fonts/licenses.txt). This version does not assign a new project-wide licence.
