# Can a learner discover which two changes belong together?

26 December 2026 · Synthetic experiment following [complementary observations](../learn-panels/README.md)

**It corrected all 17 uneven splits and left the three perfect ones alone.** The model chose 31 two-button edits in total. Each moved one reading to the other specimen, preserved complete coverage and improved the true score. We supplied the choice of making one or two changes. The learner inferred which buttons to change together.

[Try the replay](explore.html) · [Proof and limits](proof.md) · [Experimental record](methods.md) · [Counts](data/summary.json) · [Reproduce](#reproduce)

Save the HTML and open it locally. Start at **54 / 46** and select **Apply move** four times. Change the starting point to compare different populations.

## One real decision from the simulation

There are 200 anonymous buttons, two for each link. One reads it on specimen A and one on B. The wiring stays fixed within a run. The [earlier learner](../learn-panels/README.md) chose 100 readings, one per link. In run 2, 54 happened to belong to A and 46 to B. Every possible single change lowers the expected score.

| First proposed edit in run 2 | Expected change in net points per 10,000 future trials |
|---|---:|
| Turn on button 1 | −7.449 |
| Turn off button 47 | −3.283 |
| Change both together | **+1.768** |

Those two buttons read the same link. The instructor supplied no pairing or specimen labels. The learner estimated how the buttons interact. The evaluator computed the numbers above afterwards.

**The practical gain is small.** On the 20 earlier decisions, the mean chance of finding a first signal increased by 0.0087 percentage points at unchanged reading cost. Training the additional predictor took another 15.36 million synthetic trials per wiring. The interest here is how a combination can be discoverable even when its parts are individually counterproductive.

## What the learner used

Each trial draws a new pair of links. With probability p the pair reverses together on half the specimens. Otherwise one random member reverses on each specimen. Specimens are independent given the pair and mechanism. Each two-panel plan earns one point for seeing any reversal, less one point per 300 readings at 100 links.

The model trained on independent fair button presses. It observed which buttons it pressed and which button supplied the **only** visible reversal, if there was one. No hit and multiple hits gave the same empty feedback. The model received no p, target sizes, true scores of candidate edits or examples of good moves.

We supplied an interaction model with two structural assumptions. A button may have an unusually strong relationship with one other button. We also allow a single hidden division of the buttons into two groups. The data determine the relationships, the division and whether separation helps. At each step we search all 200 single changes and all 19,900 pairs. Even changing the total number of readings is legal.

| Policy at the full budget, p = 75% | Earlier complementary starts | Fresh random starts |
|---|---:|---:|
| Single changes with the fitted model | 3 / 20 | 20 / 20 |
| Single and paired changes, unpooled estimates | 7 / 20 | 13 / 20 |
| Strong relationships alone | 3 / 20 | 4 / 20 |
| Both learned relationships, singles and pairs | **20 / 20** | **20 / 20** |
| Reassign fitted buttons randomly | — | 0 / 20 |

Cells count globally optimal final masks. The starting point matters. From random starts, single changes could repair gaps and repeats while improving the split. Once every link was covered exactly once, those opportunities disappeared. [Paths and controls](methods.md#what-the-starting-point-changes)

## When the hidden division disappears

The model recovered both the pairing and the specimen division on all 20 earlier wirings and all 20 fresh ones at the full budget. In this experiment there is a precise boundary.

| Probability p | Best complementary split | Is specimen membership identifiable in principle? |
|---|---|---|
| 25% | All on one specimen | Yes, up to a global swap |
| 50% | Any split | No, even with every raw outcome |
| 75% | Equal halves | Yes, up to a global swap |

At exactly 50%, exchanging the two buttons of any one link preserves the entire observation law. The coefficient that makes specimen membership useful in the objective vanishes at the same point. [Why these coincide](proof.md#the-exact-blind-point)

A second [result](proof.md#why-local-search-can-finish) concerns every starting mask. Given the correct relationships and a checkable inequality on the fitted coefficients, any stopping point under the full menu is globally optimal. We checked those conditions against the simulator for all 40 principal full-budget fits. This guarantee is conditional on what the fit learned. There is no guarantee that training finds those relationships in finite time.

## What to do with too little evidence

At 240,000 trials, the full model damaged 14 of the 20 earlier decisions. We added a consistency check and a simpler fallback. If the inferred division conflicts with the strongest pairs, the fallback can still use the pairs.

On **20 more random layouts** tested at each mixture, this fallback covered every link exactly once in all 60 cases at 240,000 trials. That alone was optimal in every neutral case. At 15.36 million trials it reached the optimum in all 60 cases, retaining the simpler model in the neutral population. These are [follow-up experiments](methods.md#using-partial-evidence) on matched layouts. The check can accept a wrong but internally consistent fit.

## Scope and release review

This is a synthetic, fixed-wiring result. It recovers an artificial grouping using repeated, freely randomised measurements and unusually precise feedback about sole hits. A new wiring requires a fresh fit. There is no external data source, device interface or live experiment controller. All released wiring permutations and observations are simulated. Repeated measurements can reveal relationships that the individual observations do not disclose, so any application to sensitive data would need a new review. The result gives no reliability guarantee for noisy or changing systems.

## Reproduce

Use Python 3.12 with the pinned NumPy and a C++17 compiler. Run from this folder.

```sh
python3 -m venv /tmp/moves-env
/tmp/moves-env/bin/python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/tmp/moves-env/bin/python verify.py
/tmp/moves-env/bin/python verify.py --lean --full
```

The full replay uses two files in the adjacent [earlier benchmark](../learn-panels/data/) and the optional Lean check uses the pinned Lean 4.35 toolchain. [Checks and file guide](methods.md#reproduction)
