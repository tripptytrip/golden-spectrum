# Which links should we observe together?

26 December 2026 · Applied study following [composing measurements](../compose-measurements/README.md)

**On a chain of 100 links, inspecting a fresh random set of 51 links per specimen cuts the minimum from 6,977 specimens to 29.** Both designs have to keep each type of error at or below 1%, even for the hardest population allowed by the model. A fixed set of 50 can fail with unlimited data. Changing the 50 links at random takes 30 specimens.

[Try the offline replay](explore.html) · [Sampling proof](sampling.md) · [Exact joint measurements](proof.md) · [Fitted selector](data/model.json) · [Lean checks](lean/checks.txt)

Download the HTML file and open it locally. On specimen 11 of the opening batch, links 26 and 88 reverse together. Switch between panels and reveal misses. The two methods see the same specimen. The lower section lets you try your own link weights in the fitted selector.

## The question

Every link can preserve or reverse a sign. Each link reverses 1% of the time. We know the two ends **always agree** or **always disagree**. We can observe reversals on selected links of the same specimen. We cannot directly compare the endpoints. The goal is to identify which population we have.

The expected number of reversals is one. Disagreement requires an odd number, so there must be exactly one on every specimen. Agreement allows the reversals to arrive together, with other specimens entirely blank. Both populations can give exactly the same observations on each link in isolation.

[Previously](../compose-measurements/noise.md) we knew two specific mechanisms. Any two links could distinguish their exact joint distributions. Here the arrangement of reversals is unknown. A fixed choice can miss how they come in pairs.

## A rule for 29 specimens

1. For each new specimen, choose 51 distinct links uniformly at random, independently of previous choices.
2. If two or more selected links reverse on any specimen, the endpoints agree.
3. Otherwise count specimens with one observed reversal. At least nine means disagreement. Eight or fewer means agreement.

The rule has 0.908% error on the disagreeing population and at most 0.893% on any agreeing population, rounded up. **No strategy with 28 specimens can guarantee both limits of 1%.** This includes choosing each new panel in response to earlier readings. All links on one specimen must be selected before seeing any of its readings.

| Links read on each independent specimen | One fixed set | Fresh uniform set |
|---:|---:|---:|
| 50 | Impossible | 30 |
| 51 | 6,977 | 29 |
| 60 | 126 | 19 |

These are minimum worst-case sample budgets, with a separate 1% cap on each type of error. Decisions can use randomisation. The 51-link rule above is deterministic once its panels are drawn. With an equal-weight average error cap instead, the 51-link costs are 6,878 and 28. [Both criteria and proofs](sampling.md) · [Separate errors](data/both.json)

We derived the sampling rule mathematically. A separate experiment below tests whether a learner can choose the least expensive exact observations.

## What a small network learned

Suppose an instrument instead returns the exact joint distribution on a requested set of links. One such request may summarise many specimens. For arbitrary positive reversal probabilities summing to one, with no single probability above half, **a single set works exactly when its total probability exceeds half**. For uniform probabilities on 100 links, the smallest such set has size 51.

We also allow several requests. For an even number d of equally likely links and a limit of k links per request, the minimum is one above half width and otherwise the ceiling of (d − 1)/(k − 1), for k at least two. At width 50 we need three requests. At 51 we need one. [Proof](proof.md) · [All 100 widths](data/widths.csv)

What if we can ask only about pairs and the probabilities are unequal? We trained two threshold units on small tables with four, five and six links. The labels said whether a proposed set of pairs guaranteed a distinction. The learner received no formula or optimal plan. We supplied the candidate shapes, pooling, sorting and comparison of costs. A [separate proof](proof.md) shows why this search covers an optimum even among arbitrary adaptive pair schedules.

* Exactly one of the 13,203 candidate pairs of units classified all 28,247 training assignments correctly. The best single unit missed 840. The two fitted units test whether a group outweighs its omitted links, or whether that group plus one partner accounts for more than half the weight.
* The learner reached the minimum on all 784 [additional count profiles](data/small.csv). After removing 50 rescalings of training profiles, 734 new probability profiles remain. Testing every pair within the shortest group above half also worked optimally on all 734.
* On 242 [larger profiles](data/large.json), the learner was optimal on all 242. The best single-anchor design matched it on 241. Testing all pairs inside one group matched it on 120. The cases include 240 generated profiles, the original equal probabilities and a deliberately uneven example.
* The uneven case has 1,022 links. The network chose **31 pairs**. The best single anchor needs 472 and the best complete group needs 45. We verified those minima after reducing the problem to sorted weights.

The first learned unit alone suffices to **find** an optimum. Both are useful to **recognise** all successful proposals. The best unit fitted alone was the second one. The [explanation](proof.md) is a distinction between classification and choosing an experiment. The derived sorting rule can also be used directly.

## Scope and reproducibility

This is a synthetic mathematical model for independent review. The bounds assume exact link indicators, known marginal probabilities, fixed endpoint parity and independent specimens. No independence between links is needed. No measurement imprecision, changing population, access costs or uncertainty in the 1% rates is included. A direct comparison of the endpoints would settle the question in one noiseless reading. No literature priority claim is made.

[Design](plan.md) · [Frozen tests](test-plan.md) · [Changing-panel extension](rotation-plan.md) · [Separate error caps](both-plan.md) · [Training](train.py) · [Deployment](policy.py) · [Evaluation](evaluate.py)

Run from this directory with Python 3.12. Only the standard library is needed. The full mode retrains and regenerates the data in a temporary directory. The last command uses Lean 4.35.0 with its standard library.

```sh
python3 -B verify.py
python3 -B verify.py --full
bash lean/check.sh
```

[Lean](lean/) checks 18 declarations covering the arithmetic of the width lower bound, the fitted thresholds, the uneven example and the numerical certificates for changing panels. The combinatorial and probability reductions are in the two proofs above. Fixed-panel cutoffs use integer arithmetic in Python. The [audit](verify.py) recalculates the 51-link thresholds separately. For the optional browser checks run `node browser.cjs /path/to/playwright-core` with Chrome installed. The browser test exercises the selector on all 1,026 saved test profiles.
