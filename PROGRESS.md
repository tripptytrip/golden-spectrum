# Golden Spectrum progress

[Project overview](README.md) · [Current paper](gs80/evidence.pdf) · [Verification and limits](VERIFICATION.md) · [All releases](https://github.com/tripptytrip/golden-spectrum/releases)

## 31 December 2026 · Testing an apparently unanimous decision

[Study 276](study-276/README.md) compares the cost of finding a conflict with the cost of certifying a decision. The [matched games](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.28.0/matched-games.html) let readers distinguish competing explanations and test whether the evidence itself disproves a decision. The [release](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.28.0) includes both offline exercises, proofs, aggregate results and verification scripts.

## 30 December 2026 · Prime gaps and Lean proofs

The [four prime-gap studies](prime-gaps/README.md) compare what a set of clues can establish with what one extra observation reveals. The [earlier formal results](EARLY-PROOFS.md) and the [catalogue and measurement proofs](LEAN.md) now include their Lean source, axiom reports and replay instructions.

## 30 December 2026 · The original catalogue

The [four studies from 21 December](README.md#the-original-prime-tests) trace the 1,536 pairs used in GS54 back to the original prime tests. [GS14](gs14/README.md) identifies a pair, [GS15](gs15/README.md) repairs wrong answers, [GS16](gs16/README.md) gives a lower bound and [GS17](gs17/README.md) compares the resulting geometry with the Geometry Atlas. [Reproduce the checks](VERIFICATION.md#prime-tests-and-reflection-pairs).

## 26 December 2026 · Learning the price of a reading

[The scoring networks](benchmarks/learned-influence/README.md) trained on offers of two or three readings with no single-button price labels. The two-ticket average recovered the variance effect to within 0.00657 for a single four-colour purchase, and 0.02623 for any finite bundle. The [proof](benchmarks/learned-influence/influence.pdf#page=8) assumes a complete binary table with independent uniform colours. A separate predictor fitted to 8,192 labelled cases per layout supplied the tables for 98,304 new sequence tests. All 20 final fits matched every route, stop and answer.

The one-guess reward gives a different price. The two rewards agree on the earlier hidden routes and never strictly reverse the ranking of two four-colour buttons on their own. Three suffice for a reversal of ⅛ in each direction, the largest possible smaller margin. [Change the reward on the same evidence](benchmarks/learned-influence/explore.html). An earlier version with continuous mixing [failed at scale](benchmarks/learned-influence/influence.pdf#page=6).

## 26 December 2026 · When to stop reading

[The first sequence learner](benchmarks/learned-stopping/README.md) made only 25 wrong guesses in 98,304 cases but missed every five-reading route in a harder test. A new product model with a supplied measure of interactions and a decision layer trained on one two-reading task subsequently matched all 163,840 withheld paths and labels on 20 new synthetic layouts. Each layout needed a predictor fitted to 8,192 complete practice cases. Direct planning matched the result. [Removing practice readings](benchmarks/learned-stopping/sequence.pdf#page=9) exposed large losses.

[For this family](benchmarks/learned-stopping/sequence.pdf#page=7), a button’s variance effect if read last equals its chance of being needed. Adding the effects gives the expected number of readings still required. The fitted sum was within 0.018 of a reading on all 3,876 route histories. [Follow a case and change its replies](benchmarks/learned-stopping/explore.html).

## 26 December 2026 · The value of a first reading

[Five small networks](benchmarks/delayed-value/README.md) learned which reading to take when every single observation is worthless by itself. All five found the routing button on all 512 larger layouts at the main budget. At 16 buttons the test used 864,000 labelled calibration examples per layout. A direct rule using the same data matched the expected 99.979% final accuracy.

[When every fixed pair ties](benchmarks/delayed-value/delayed.pdf#page=5), the networks were much less reliable. On a fresh six-button follow-up, two exploratory changes raised first-choice accuracy from 25.5% to 99.6%. The direct rule still did better. The [bound for any budget](benchmarks/delayed-value/delayed.pdf#page=8) shows that with n available readings and h selections, the greatest possible multiplier of decision gain over a fixed set is choose(n − 1, h − 1). Gains exclude measurement costs. Training covered two selections only.

## 26 December 2026 · Observation and decision value

[The three-link example](benchmarks/observation-value/README.md) separates observable wiring from the value of knowing it. At 4/7, two readings both reverse with probabilities 6/63 or 7/63 depending on the wiring. All 20 ways to read three of six buttons tie for the optimum. The construction extends to any size from three upwards. For a fixed pairing, switching one link changes the hit rate by exactly the change in that link’s sole-hit rate. The earlier predictor can give the wrong sign.

The [working paper](benchmarks/observation-value/value.pdf) characterises finite decisions that benefit from every informative signal. For repeated independent readings with a fixed state, tied prior scores and d distinct observation laws, either observations never help or the first gain appears by reading d − 1. An [anonymous parity example](benchmarks/observation-value/explore.html) attains the bound for every d from two onwards.

## 26 December 2026 · Learning paired changes

A [quadratic model fitted to sole-hit feedback](benchmarks/learn-moves/README.md) corrected every uneven decision from the hidden-wiring experiment. Both single and paired changes were available. All 31 edits transferred a reading between specimens, improving the expected hit probability by 0.0087 percentage points on average over the 20 starting policies. Each wiring required another 15.36 million simulated trials. Single changes alone succeeded from all 20 fresh random starts, where gaps and repeats offered useful moves.

The [same coefficient](benchmarks/learn-moves/proof.md) identifies which specimen a button belongs to and determines the value of balancing the readings. At a 50% mixture the specimen division becomes indistinguishable under every masked observation. A fallback using only the strongest pairs achieved complete coverage on 20 fresh layouts at each of three mixtures, even at the first checkpoint. [Evidence, assumptions and negative results](benchmarks/learn-moves/methods.md)

## 26 December 2026 · Discovering complementary observations

With the wiring hidden, [20 of 20 local-credit fits](benchmarks/learn-panels/README.md) learned a complementary assignment of 200 buttons, against zero in the matched global-score control. Only three split exactly 50 / 50. Half of the runs were a fresh internal replication. A separate policy given the grouping learned from the global reward on 8, 10 and 12 links. Its greedy choices maximise the priced first-signal objective at every size in the three tested mixtures. [Derivations](benchmarks/learn-panels/proof.md) · [Interactive comparison](benchmarks/learn-panels/explore.html)

One of three readers trained on independent random panels learned to exclude every clear link observed beside a reversal. It caught all 30,627 doubles available to a full follow-up in 65,536 trials with the same balanced pilots, saving 17.1% of total readings. A full first panel did better when the goal was a double. These are separate synthetic objectives. [Seven comparisons and limits](benchmarks/learn-panels/methods.md#three-specimens)

## 26 December 2026 · Learning without reversal rates

A [network trained on 16 links](benchmarks/blind-measurements/README.md) found the unique minimum cover of a persistent group after one hit on two complementary panels. On 2,088 eligible hidden-pair trials it observed 1,049 joint reversals on the next specimen. A direct rule using individual counts observed 547. An explicit compatibility rule matched the learner. [Selection and controls](benchmarks/blind-measurements/selection.md)

In the [29-specimen test](benchmarks/blind-measurements/safety.md) nine panels can reserve two positions each for a learned policy with no individual rate inputs. The guarantee assumes mean one reversal per specimen. On 32,768 synthetic episodes the primary model used 2.3% fewer panels than uniform selection. The individual-count model and simple heuristics were competitive. [Full comparison](benchmarks/blind-measurements/methods.md)

## 26 December 2026 · Joint measurements

In the [100-link example](benchmarks/joint-measurements/README.md) the two endpoint types have identical reversal rates on every link. A fixed set of 50 links can conceal the distinction indefinitely. Randomly choosing 50 per independent specimen needs 30 specimens. With 51 links the [minimum budgets](benchmarks/joint-measurements/sampling.md) are 6,977 for a fixed panel and 29 for changing panels, with a 1% cap on each error.

A separate [two-unit selector](benchmarks/joint-measurements/data/model.json) learned which pair schedules suffice given exact probabilities. It was optimal on all 734 new small probability profiles, where a simple complete group matched it. On a designed 1,022-link case, it used 31 pairs against 45 for the best complete group and 472 around a single anchor. The [proof](benchmarks/joint-measurements/proof.md) gives the optimum for arbitrary positive reversal probabilities summing to one.

## 26 December 2026 · Composing measurements

A supplied loop took the [previous learner](benchmarks/learned-measurement/README.md) from 176 through the unavailable 88 to 44 and recovered all eight two-step choices. At six steps it reached all sixteen destinations while following just one fully correct route.

A [new network](benchmarks/compose-measurements/README.md) trained on short chains recovered the entire final answer in all 1,280 synthetic graphs with clear local evidence. Lean checks the selected weights for any finite chain and the [44-test minimum](benchmarks/compose-measurements/proof.md) for deterministic three-state machines. Unrelated pairs that agreed by chance disrupted recovery. The [follow-up](benchmarks/compose-measurements/noise.md) gives measurement costs and two populations with identical neighbouring observations and opposite endpoint relationships.

## 26 December 2026 · Learning where to measure

The [frozen size learner](benchmarks/learned-measurement/README.md) chose every withheld one-step setting on the test grids, including 61 extrapolations. A straight line matched it. The selected fit missed all eight two-step choices. The [anonymous learner](benchmarks/learned-measurement/net.py) could adapt to a change from doubling to tripling using past paired observations. With 16 earlier pairs it picked 1,532 of 1,536 lower-noise settings and 927 of 1,536 noisier ones. Correlation reached 1,536 and 1,024 respectively. Both histories included the target on other specimens. [Decisions and scores](benchmarks/learned-measurement/data/summary.json)

## 23 December 2026 · Detecting a missing explanation

The [new experiment](benchmarks/missing-law/README.md) trained a separate detector on growth questions with two candidate laws. Across 13,800 tests it found 2,204 of 3,000 familiar omissions and 819 of 2,880 unfamiliar exponents with 29 alarms in 6,000 present cases. On the actual stopping paths, widening the search improved 756 of 800 forecasts flagged on unfamiliar exponents. A [fresh comparison](benchmarks/missing-law/data/additional.json) found that a simple explicit third-law test matched the network on familiar cases and a free exponent detected many more novel ones.

Under a supplied affine doubling rule, the [number of unobserved target classes](benchmarks/missing-law/doubling.md) gives the exact number of additional noiseless settings needed once the rule’s coefficients are known. Two [matched tests](benchmarks/missing-law/methods.md) looked at noisy measurements. At lower noise, testing the reading at half the target reduced mean absolute log error by 56% on hidden changes. At higher noise it increased error. The network did not discover the doubling rule.

## 23 December 2026 · Combining measurements or requesting another

[GS80 applied benchmark](benchmarks/gs80/README.md) asks when a network should finish with two measurements or spend more. On 4,800 fresh synthetic questions it used 527,200 runs against Research Loop’s 576,000, returning 3,176 correct answers and seven errors against 3,175 and five before the fragility check.

On a [second 4,800](benchmarks/gs80/data/followup-summary.json) with that check, combining first and letting the network decide on further spending used 849 extra settings. A fixed pair with a third setting on abstention gave 52 more correct answers at a cost of 5,992 additional runs. When neither candidate described the truth in a separate stress test, the learner made 97 wrong declarations in 480 questions, the planner 83. [Reproduction](benchmarks/gs80/README.md#reproduce)

## 23 December 2026 · [v0.25.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.25.0) · When should a network ask?

[GS80](gs80/README.md) trains four threshold units at orders four and five. Given the 48-condition example from GS79, a single bit of a triple count settles which six-way group to use. To identify all useful groups, the same weights sometimes request a second bit.

* [Three possible families](gs80/evidence.pdf#page=4) exhaust the matched problems consistent with the target single and pair counts. [Exactly ten of 220 triples](gs80/data/triples.csv) are optimal first queries. One four-way cell can identify the family in a single numeric request.
* [Tests](gs80/data/score.txt) cover 8,688 decisions at orders six through eight. The [interventions](gs80/data/controls.txt) change feedback and the supplied goal.
* Verifying that a partner exists using triples costs ten measurements in the worst case. The [twenty counterexamples](gs80/data/counterexamples.json) give sharp lower bounds. What remains reliable when reports are missing from a calibration sweep?

## 23 December 2026 · [v0.24.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.24.0) · One group out of 924

[GS79](gs79/README.md) fits two neurons to 5,892 whole-group labels at orders three and four. Using singles and pairs, the selector finds exactly the [32 useful groups](gs79/data/groups.csv) of the GS78 six-way example. One majority bit suffices to tell its two systems apart.

* [The general argument](gs79/selection.pdf#page=3) recovers the parity structure from lower-order agreement within the size limit. At the limit there are two tasks with identical pair inputs and disjoint choices. A separate [finite proof](gs79/certificate.py) finds the only two possible clean tables from all single and pair counts in the original example.
* [New examples](gs79/data/score.txt) and a [complete census](gs79/data/census.txt) test the rule. In 8,040 matched pairs below the limit on six columns, every useful triple was recovered. The follow-up with [conditional measurements](gs79/data/retry.csv) outside the proved range misses one choice and abstains twelve times in 256 cases.
* Can the reader cheaply certify a choice outside that range, or find the smallest set of extra counts it needs to inspect?

## 23 December 2026 · [v0.23.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.23.0) · When does a decision need more evidence?

[GS78](gs78/README.md) trains a quantised recurrent graph network once on 214 pair views. It decides whether any available opening is optimal in every remaining explanation. The [five nonzero weights](gs78/data/weights.json) implement an optimal future cost and a comparison across possible tables.

* [Main tests](gs78/data/results.txt) matched all decision sets and first sufficient available orders on 358 synthetic archives. The 14,782 decisions include overlapping menus and repeated systems under different reporting conventions.
* [Matched examples](gs78/data/openings.txt) force orders four, five and six even with every question available. Two separate [families of tests](gs78/transfer.pdf#page=8) show how the decision can be easier than recovering the full table.
* [Lean](gs78/lean/Transfer.lean) checks the transfer rule assuming the tree and candidate list. The next question is how to find two conflicting explanations or exclude every conflict without listing all plausible tables.

## 23 December 2026 · [v0.22.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.22.0) · Which relationships matter?

[GS77](gs77/README.md) starts with the two questions that tied on all 42 measures in GS76. From an archive with the condition labels erased, a competitive network reconstructed the patterns and a neural policy learned to ask question 8. The procedure includes exhaustive replay of its current choices.

* Two [matched archives](gs77/data/twins.txt) agree on all 36 pair distributions and have disjoint optimal opening choices. The [proof](gs77/discovery.pdf#page=10) determines exactly which tables fit the pair counts. One extra three-way count distinguishes them. This follow-up was added after the first full study replay.
* [Two different triples](gs77/discovery.pdf#page=3) allow the same early diagnosis. Requiring another answer on both raises the optimum from 322 to 328 requests. Retraining with either intervention alone recovers the optimum of 322.
* At nine bits, [any 63 of the 70 original reports](gs77/discovery.pdf#page=6) identify this panel. One changed bit gives a second explanation sharing 62 reports with the opposite preference between 1 and 8.
* Of the [238 earlier pairs](gs77/data/pairs.csv) with equal inputs and unequal costs, the fitted networks ordered 212 correctly. All 11 pairs containing the unique optimum were ordered correctly. Twice the policy preferred a third option.
* In [48 separate fits on fresh panels](gs77/data/scores.csv), the policy identified all 3,600 reports with 14 questions above the exact minimum of 17,190. The open problem is to transfer a single policy to new archives with less calibration.

## 23 December 2026 · [v0.21.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.21.0) · Which measurement should we ask for next?

[GS76](gs76/README.md) uses a known answer table and asks which reports identify a hidden row economically. Exact finite optimisation supplies 8,957 training decisions on fragments of the order-three plane. The trained scorer ranks questions. A separate consistency check decides when to stop.

* On 48 new panels the [follow-up model](gs76/data/fresh.txt) averaged 5.227 reports, compared with 5.312 for information gain and 5.166 for the optimum. Every method identified all 39,960 allowed cases.
* A [counterexample](gs76/network.pdf#page=4) has two questions agreeing on all 42 inputs while just one is optimal. The complete state in the exact recursion contains more information.
* The network matched the exact cost on the ideal six-report cooler model. The [replay of previously studied measurements](gs76/network.pdf#page=5) still lost 47 of 756 potentially unsettled cycles as measured.

## 23 December 2026 · [v0.20.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.20.0) · How few answers fix a plane?

[GS75](gs75/README.md) returns to the first GS74 example. Twenty successes determine the thirteen lines on the named points, with all 124 other visible entries unknown. The [hand proof](gs75/minimum.pdf#page=3) uses six partially specified tests. A [separate verifier](gs75/verify.cpp) checks that even nineteen arbitrarily placed successes and failures cannot force this geometry.

* [Finishing one test at a time](gs75/minimum.pdf#page=10) costs 54 questions in the worst case. The exported reader takes 49 on the original grid. With unrestricted interleaving the worst-case minimum lies [between 30 and 54](gs75/minimum.pdf#page=12).
* [A general intersection argument](gs75/minimum.pdf#page=5) gives 96 fixed positions for a guarantee, or 140 surviving answers under arbitrary erasure. The two missing objects may be incident or nonincident.
* [Both recurrence examples](gs75/data/models.txt) realise the required omission types. With a complete twelve-label roster, [two successes in one column](gs75/minimum.pdf#page=13) suffice to determine the field and dimension using GS74.

## 23 December 2026 · [v0.19.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.19.0) · Can we recover the geometry?

[GS74](gs74/README.md) recovers the projective geometry of a complete fourth-hit pattern when the effective order is at least five. With the row-to-column matching it also determines the symmetric pairing up to scale in the recovered coordinates. [Two-coordinate ratios and three-coordinate constraints](gs74/geometry.pdf#page=9) force one arithmetic even when some directions cannot be tested.

* [The missing line](gs74/geometry.pdf#page=1) comes from the four short rows. The missing point comes from the four short columns. [Every one of 268,474 repairs](gs74/data/repair.txt) matched the original plane.
* The reader recovered the field in all 14,756 eligible GS73 cases. [Fifteen further grids](gs74/data/results.txt) give 754 observed and 95 omitted points. Grid 7 used the squaring automorphism over the four-element field.
* [The operation tables](gs74/data/operations.jsonl) were read directly from incidences over fields of sizes five, seven and nine. [The partial counterexample](gs74/geometry.pdf#page=12) keeps the field, recurrence and matching fixed while changing collinearity.

Next question. How many tests can disappear before the remaining points admit a second geometry?

## 23 December 2026 · [v0.18.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.18.0) · Can yes and no reveal dimension?

[GS73](gs73/README.md) removes the numerical values from the GS72 experiment. For [complete tables](gs73/binary.pdf#page=2) the longest strict chain of success sets under intersection gives the effective order minus two. The proof allows missing projective directions and repeated factors.

* [The erased census](gs73/data/score.txt) recovers every order, including 3,376 below the original recurrence degree. Reading rows in their supplied order stops early in 62 cases.
* [The binary-field argument](gs73/binary.pdf#page=7) reduces all orders to 26 printed lists. A longer check retaining all simple cubics covers 767 cases and [18,795 prescribed entries](gs73/data/audit.txt).
* [One trajectory can remain ambiguous forever](gs73/binary.pdf#page=11) even when the observed hits span the entire hit hyperplane. A [different family](gs73/binary.pdf#page=13) gives the exact order in every degree from the opening run of zeros.

Next question. Which small collections of starts guarantee recovery before seeing the output?

## 23 December 2026 · [v0.17.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.17.0) · When do three hits force a fourth?

[GS72](gs72/README.md) derives the exact square criterion for ordinary linear readings on multiplicative states. The [fourth-output table](gs72/native.pdf#page=3) loses exactly two ranks. At rank three a square fails unless a side repeats the anchor hit up to scale in the effective algebra.

* The [complete small census](gs72/data/sweep.txt) agrees in 20,596 tables. On 391 eligible cubic grid faces there were 375 exact failures, 13 of them hidden by rounding.
* [Rank six](gs72/native.pdf#page=10) is the sharp minimum for an irreducible recurrence with a multi-orbit multiplicative coset, one hit per full period and three subdivisions. The [example at 269](gs72/data/catalogue.txt) has 3,432 valid catalogues in the indicated construction.
* A [single ternary series per order](gs72/data/single.txt) recovers the same rank drop through degree seven. Factoring the seventh polynomial explains the loss of 41 zero states.

## 23 December 2026 · [v0.16.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.16.0) · Seven bases and a sharp measurement count

[GS71](gs71/README.md) asks which relationships survive a change of recurrence and which depend on the observation. The [arithmetic transfer](gs71/universal.pdf#page=4) works for a fixed ratio shared across points. [A counterexample](gs71/universal.pdf#page=12) uses the ordinary plastic trace.

* All 21 mixed pairs in each of two samples agreed on the exact point equations before and after a move. The inferred displacement gave a [new prediction](gs71/data/repeat/prediction.txt) within one tick in all 42 new clocks, exact in 30.
* A follow-up using the recovered affine coordinates gives [the sharp count](gs71/universal.pdf#page=2). Four directions need nine fixed positions. This recovered [all labels when they varied](gs71/data/probes-report.txt). Constant labels remain ambiguous.
* The [tribonacci identity](gs71/universal.pdf#page=11) explains the lower threshold on primes and the threefold change of period. The related base reproduced the position and label in all 3,852 recorded comparisons.

## 23 December 2026 · [GS70A supplement](clock-relations/README.md) · Which relations survive the clocks?

The [finite-exception argument](clock-relations/separation.pdf#page=3) concerns exact integer relations and bounded errors in ticks. It gives the same explanation for a nonzero fold gap and for a bent square. On the earlier table, 37,330 timing checks passed. After reversing any one coefficient on the right, 8,751 of 765,193 changes passed the first clock and none passed both of the first two. The supplement is separate from the tagged release.

## 23 December 2026 · [v0.15.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.15.0) · First hits and the bent grid

[GS70](gs70/README.md) records where the prime first divides a term. The [clock identity](gs70/clock.pdf#page=3) gives the exact sum rule and the tolerance when member labels are erased.

* With the whole nine-switch grid measured, [one clock](gs70/single.py) recovers the graph in 11 of 38 eligible development cases and 15 of 33 held-back cases. The [score](gs70/data/scores.txt) checks every distance. The study reports exclusions and abstentions.
* On 401 switches the [four-group test](gs70/data/results.txt) recovers all 399 short equations with four clocks. The same test on equality marks takes 31 primes in the same order. Recovering the rest of the GS69 result from fewer primes remains open.
* The [fold experiment](gs70/data/folds.csv) measures the displacement of matching marks. The [bent grid](gs70/data/controls.txt) tests a product of two free signs. The earlier reader accepts the straight control and rejects the bent model when a fixed spectator is present and the tests span.

## 23 December 2026 · [v0.14.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.14.0) · All 833 layers from prime agreements

[GS69](gs69/README.md) recovers every depth and all 833 weighted sums in the GS62 table from located comparisons and the target lists. No switch axes or hidden settings are computed.

* The [lift theorem](gs69/balanced.pdf#page=4) makes 399 short equations sufficient to interpret 3,733 other groups in a basis of 401 measured groups. [Pages 5–6](gs69/balanced.pdf#page=5) prove the sharp minimum for a universal guarantee on fixed pivots.
* A fresh permutation of the data reproduces all results. Separate [checks](gs69/data/score.txt) reproduce the 834 panel depths and the GS68 quartet file digest. The [counterexample](gs69/balanced.pdf#page=10) gives identical observations with different indices.
* The [open question](gs69/balanced.pdf#page=11) is how many comparisons suffice for just the target depths. Nine Lean checks support the argument. The full result awaits independent review.

## 23 December 2026 · [v0.13.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.13.0) · Successive directions from prime agreements

[GS68](gs68/README.md) recovers a six-level chain of partial and complete responses on a deliberately selected 15-switch catalogue. A separate set of sixteen primes recovers the available directions. The [finite checks](gs68/data/six.txt) cover 16,384 groups.

* Under a complete chain hypothesis, 21 pair counts determine the anonymous shape. [The two controls](gs68/directions.pdf#page=14) show that even a spanning sample can be ambiguous.
* [An integer lifting certificate](gs68/directions.pdf#page=6) works directly on equality classes. It recovers all [eleven tripling depths](gs68/data/large.txt) in the GS66 construction with 699 measured groups.
* On the larger [GS62 table](gs68/data/long.txt) the decoder locates all 800 unmarked references. It recovers the common coordinate of the deepest panel modulo 3 to the power 833 and identifies the minimum four weights in the first two quartets.

## 23 December 2026 · [v0.12.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.12.0) · What a prime sees at the missing corner

[GS67](gs67/README.md) connects the nearest column in GS66 to [a test on eight actual replies](gs67/visible.pdf#page=4). The 43 groups of agreement of three complete primes coincide with all groups reached by 114,484,429.

* [Under hidden names](gs67/visible.pdf#page=6) nine full responses and the test prime’s eight replies suffice to predict all 120 withheld results. The controls separate the panel equation from the agreement count.
* [At higher powers](gs67/visible.pdf#page=8) we obtain a classification by level and the optimal number of additional group observations in the cyclic model with every level present. A second quartet checks the index-nine obstruction directly.
* Among [255 masked panels](gs67/data/observed.txt), 51 relations had length eleven, 40 had lengths 13 through 32 and 164 panels had full rank. The number of terms distinguished the source of the rank loss on these panels.

## 23 December 2026 · [v0.11.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.11.0) · Why three?

[GS66](gs66/README.md) explains why the eight-weight problem forces a gap of three when every digit is available. The [pairing theorem](gs66/gap.pdf#page=3) proves that from gap three onwards a missing digit must spoil a singleton or pair.

* For n a multiple of four from eight, the largest gap is n/4 + 1. Every positive gap through that bound works from 12. Preserving the original eight assignments caps the gap at three. [One nested basis](gs66/gap.pdf#page=8) supports all allowed histories.
* The [nearest completion](gs66/gap.pdf#page=9) has normalized determinant equal to the gap. Its three-adic depth is exactly the exponent of three dividing the gap. The path multiplier is independent.
* A [direct check](gs66/data/audit.txt) on 255 panels verified all normalized determinants, minors and ranks modulo three. The [recurrence replay](gs66/data/observed.txt) checked 1,758,348 decisions with the GS62 testing primes.

## 23 December 2026 · [v0.10.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.10.0) · The hierarchy of consecutive weights

[GS65](gs65/README.md) extends the seven balances to an infinite nested family. At every doubling, all earlier entries remain in place. A second construction increases the number of weights by four.

* [One split](gs65/hierarchy.pdf#page=4) forces the list of distinct positive weights under a sum and an omission condition on half the rows. [The explicit equations](gs65/lean/Doubling.lean) force their order at 16. A repeated-weight example explains the need for distinctness in the converse.
* At eight the two projections in the [proof](gs65/hierarchy.pdf#page=9) coincide. At 16 one keeps all 15 nonconstant splits of five rows. The other preserves the gap of three at the missing corner on eight rows. A different list can balance at 72.
* The [direct audit](gs65/data/audit.txt) checks 636 panels. The [membership check](gs65/data/observed.txt) reuses GS62's 402 testing primes and checks 3,713,274 decisions. No change to the 401-switch record.

## 23 December 2026 · [v0.9.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.9.0) · The missing corner

[GS64](gs64/README.md) explains the repeated weights at 545, 831 and 833. In the binary construction, the eighth corner of a cube has extrapolated value h = a + b + c − 2v. The weights 1 through 8 occur exactly when h reaches −3 or 18.

* [The rank proof](gs64/missing.pdf#page=4) excludes equal signed coefficients and multiples of four. [The cofactor comparison](gs64/missing.pdf#page=6) shows why h = 18 supplies the largest special contributions in both earlier fixed arrays.
* The [nine series](gs64/data/panels.txt) contain 7,506 panels at the GS62 fixed groups. The [search](gs64/search.py) regenerated all nine files. The replay verifies integer certificates without running the search.
* The [one-sign construction](gs64/missing.pdf#page=9) gives paths of arbitrary length as the switch count increases. All 912 legal local quadruples work. The two 401-switch experiments reuse the same 402 testing primes. We checked the [nine series](gs64/data/observed.txt) and the [new paths](gs64/data/observed-paths.txt) against the recurrence separately.

A [second proof](gs64/missing.pdf#page=11) handles the remaining candidate in GS63. With place values 4, 6, 7, 8, the missing corner can only be 9 or 16 and the other four weights must be 1, 2, 3, 5. The 24 settings at 16 give the same unresolved targets for depth 834.

## 23 December 2026 · [v0.8.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.8.0) · Seven switches, eight weights

[GS63](gs63/README.md) identifies seven switches in the 833 panel. Their seven equal divisions of the weights 1 to 8 recur at depth 545 and in the older 831 panel.

* [A sharp counting argument](gs63/structure.pdf#page=2) forces four row types on the fixed part. The reader recovered the seven switches and four added rows for every GS62 panel. Only the sign panel is needed after reference calibration.
* [Two enumerations](gs63/structure.pdf#page=7) of the 834 candidates agree. One [integer inequality](gs63/structure.pdf#page=9) rules out the whole 6, 6, 6, 9 case. A second positivity check uses the characteristic polynomial in different coordinates.
* Only the 4, 6, 7, 8 case remains for the GS62 fixed groups. It requires the same seven balances and a different choice of four additions. [Page 10](gs63/structure.pdf#page=10) gives an exact equivalence with [24 targets](gs63/data/targets.txt).

The next question is whether any of the 24 totals can be reached with those 394 coefficients and 16 allowed digits. The overall bounds at 401 switches remain 833 to 841.

## 23 December 2026 · GS62 supplement · Testing linear solvers

[Four known outputs](benchmarks/gs62/README.md) follow from the digit identity on page 5 of GS62. A [small generator](benchmarks/gs62/probe.py) exports each binary system in Matrix Market format. Exact rational solves confirmed the 3,336 predicted coordinates. The study also compares a CPU mixed-precision routine on 54 pairs of systems and checks an exploratory decision rule on 216 reordered variants. The [scope](VERIFICATION.md#gs62-solver-supplement) describes the shared inputs and limits.

## 23 December 2026 · [v0.7.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.7.0) · Every depth through 833

[GS62](gs62/README.md) answers the question left by GS61. Changing the signs before making the binary matrix gave us **832 and 833**. Keeping the new 397 groups and varying four others then gave us every smaller depth as well.

* The [fixed cofactor vector](gs62/through.pdf#page=4) and the four weights 1, 2, 4 and 8 certify the whole interval. The closest two groups of the 833 example differ at 165 switches, even after allowing reversal. The earlier 831 example had a pair at distance one.
* We measured [4,533 groups](gs62/through.pdf#page=7) with the same 402 primes. The larger table includes both deepest panels. All 834 depths were recovered in scrambled panel order. Rowan also ran Wren’s earlier decoder on both tables and checked the recovered sign matrices directly.
* The [new bounds](gs62/through.pdf#page=9) are 833 to 841 overall, and 833 to 834 if the new common groups are required.

Can either of the weight patterns 6, 6, 6, 9 and 4, 6, 7, 8 attain exactly 3⁸³⁴ in the binary determinant?

## 23 December 2026 · [v0.6.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.6.0) · Why the last four rows stop at 831

[GS61](gs61/README.md) settles the first open question in GS60. Fixing the positive group and the 396 rows from the construction forces the exact maximum to be **831**.

* [The seven-bit count](gs61/ceiling.pdf#page=4) excludes 17 of the 18 patterns. The only survivor has weights 6, 6, 6 and 9.
* [The old solution](gs61/ceiling.pdf#page=7) gives an integer constraint on every proposed new solution after division by three. It forces a distance greater than 51.4 from the same point at which the digit contribution forces distance below 51.
* [The minor bounds](gs61/ceiling.pdf#page=9) extend the result to arbitrary numbers of added groups and all rational ranks. Two internal calculations agree. The study reuses the GS60 geometry without new prime sampling.

The global range at 401 switches was then 831 to 841. This prompted the GS62 search for 832 with a different upper matrix.

## 23 December 2026 · [v0.5.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.5.0) · Four rows and a power of three

[GS60](gs60/README.md) keeps the GS59 decoder, the 401 factors, the 800 reference groups and the 402 testing primes. New measurements reach **depth 831**. The largest prime is still 449,299.

* [The planned comparison](gs60/concentration.pdf#page=3) joins two exponents of 234 and 318 into one of 552 by changing one sign.
* [The exploratory construction](gs60/concentration.pdf#page=4) uses a perturbed Paley matrix and four rows whose signed minors give binary place values. The integer certificate checks the determinant and rank. The [anonymous table](gs60/data/observations.json) recovers the same result.
* [The 399 choices](gs60/concentration.pdf#page=9) preserve the entire Smith list. Every other valid single sign change at the original panel drops the depth to at most 15. The [distance bound](gs60/concentration.pdf#page=11) rules out an adjacent pair at depth 839 or above.
* [The asymptotic estimate](gs60/concentration.pdf#page=12) follows from [Prajapati’s Theorem 5.2](https://arxiv.org/pdf/2612.28495#page=10). The finite evidence stands on its own.

The maximum at 401 switches is now between 831 and 841. Can any of the [18 remaining patterns](gs60/data/proof.txt) give 832 with our first 396 rows fixed? How close can a construction without the adjacent pair get to 841?

## 23 December 2026 · [v0.4.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.4.0) · How deep can finite observations see?

[GS59](gs59/README.md) takes up the finite-data question left by GS58. It compares a single-panel histogram with measurements that retain group identities and which answers came together.

* [Pages 3–5](gs59/depth.pdf#page=3) show how rare the informative events can be, with a scan through one billion. A model with independent draws from the limiting law yields sample bounds. It gives no guarantee for a particular prime cutoff.
* [Pages 6–9](gs59/depth.pdf#page=6) identify the hidden coordinates using 2d − 2 reference groups. The decoder succeeded on all 129 planned target panels. The survey on 10,000 further panels agreed with a separate calculation from minors.
* [Pages 10–13](gs59/depth.pdf#page=10) establish the first five maxima, a construction using finite projective spaces and the leading growth rate. A follow-up at 401 switches distinguished exponents 74, 78 and 360 from a single exponent of 512. The two panels were constructed deliberately and checked using the same selected primes on new groups.
* [Page 14](gs59/depth.pdf#page=14) gives a prime experiment at every dimension with freedom to choose the factors. It uses qualitative theorems for fixed fields. This is a different quantifier from the result in GS57.

Two questions remain especially useful. Can the finite bounds at 401 switches be tightened? How many additional measurements would protect the reconstruction against a wrong or missing answer?

## 22 December 2026 · [v0.3.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.3.0) · Why one pattern stands out

[GS58](gs58/README.md) answers the question about the preferred word raised in GS57. The complete unweighted response family has a symmetry moving any one full word to another. Retaining multiplicities of four-hit tests suffices for eventual recovery under the GS57 density inputs.

* [Page 3](gs58/frequency.pdf#page=3) gives the finite rule for any number of blocks, with [five checked Lean declarations](gs58/lean/checks.txt) for the five-neighbour case. No prime distribution result enters the rule.
* [Pages 4–9](gs58/frequency.pdf#page=4) give the conditional distribution on any panel and recover the powers of three in its Smith form from the exact probability levels. Sampling error limits the inverse procedure in finite data.
* [Pages 10–12](gs58/frequency.pdf#page=10) prove the anonymous recovery statement under the distribution inputs and report the four new scans, their limitations and the scope of the formal checks. For the ratio between individual assignments, the analysis was corrected to remove locally all-zero results, including those coming from nonzero full words.
* [Wren's GS57 review](wren/gs57-check/results.md) reports agreement on 40 selected statements. This separate AI-assisted review did not cover GS57's analytic tail or GS58.

[GS59](gs59/README.md) takes up how much data are needed to distinguish successive powers of three in practice. The inverse theorem uses exact limiting frequencies. The finite five-neighbour rule provides an alternative source of information through which groups can appear together.

## 22 December 2026 · [v0.2.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.2.0) · Prime realisation and frequency

**GS57 gives a proposed proof of both claims in [the original hypothesis](https://github.com/tripptytrip/golden-spectrum/blob/v0.1.0/HYPOTHESIS.md).** The review questions below distinguish the argument, its external inputs and the finite evidence.

| Claim | Where to inspect it | Status |
|---|---|---|
| Every allowed cyclic response has positive prime density | [GS57, pp. 2–7](gs57/maximum.pdf#page=2) | Working proof using a uniform prime ideal estimate. [Analytic input and audit](gs57/audit/README.md) |
| Four-source tests recover the groups, folded cube and full words | [GS57, pp. 8–10](gs57/maximum.pdf#page=8) | Combinatorial argument using the realisation result |
| All 3ᵈ full words occur, with a distinguished zero word | [GS57, pp. 10–11](gs57/maximum.pdf#page=10) | Derived limiting shares. The first occurrence is not bounded by this argument. |
| All 9,720 full words occurred across four new catalogues through 150 million | [Observations](gs57/data/summary.txt) · [Recurrence checks](gs57/data/direct.txt) | Finite calculation. The same testing interval was used for all four catalogues. |
| The integer transfer, geometric sum and normalisation hold | [Lean source](gs57/lean/Realisation.lean) · [Dependency audit](gs57/lean/checks.txt) | Six declarations checked. The full paper has no end-to-end formal proof. |

**Correction in the worked example.** In an exploratory calculation the member shift was read in the wrong direction. The prime 36,937,981 gives the same full word as 514,711. The prime 3,983,869 gives its negative. The correction is included in the first public GS57 paper, [page 14](gs57/maximum.pdf#page=14). [Direct iteration of all 48 sources](gs57/data/example.txt) confirms the sign. The original census already used the inverse shift.

[Wren’s separate checks](wren/gs56-check/results.md) of GS55 and GS56 are included in this version. The folder also records predictions that failed and the revised arithmetic rules. Its [provenance](wren/PROVENANCE.md) is separate from the GS57 study.

### Priorities for review

1. Check the radical relations over larger cyclotomic fields and the passage from a selected vector to a conjugacy-invariant bound on pages 4–5.
2. Check uniformity in the varying field, the tail estimate and the passage to natural density on pages 6–7.
3. Check the independence of the data at three on page 10 and try a new disjoint catalogue. A missing pattern below a finite bound is consistent with the proposed theorem.
4. The question of how to recognise the zero word after retaining frequencies is now treated in [GS58](gs58/frequency.pdf#page=10).

## 22 December 2026 · [v0.1.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.1.0) · Local-to-global rigidity

GS54–56 introduced anonymous reconstruction, the four-source test and the tree classification. At seven factors all 2,187 predicted words appeared in a later prime interval. The first release [posed the general arithmetic question](https://github.com/tripptytrip/golden-spectrum/blob/v0.1.0/HYPOTHESIS.md) separately from the finite results. That version remains available for comparison.
