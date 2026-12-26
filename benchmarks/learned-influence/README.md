# Learning the price of a reading

26 December 2026 · A synthetic study following [When to stop reading](../learned-stopping/README.md)

**Can a network discover how to measure influence without being given the formula?** In this experiment the learner saw an outcome table, a bundle of readings for sale, a price and the payoff for one randomly chosen action. We never supplied the value of a reading or offered a single button during training. Changing the reward produced two different learned measures. One recovered the conditional variance effect used in the previous study.

[Ten-page paper](influence.pdf) · [Interactive example](explore.html) · [Saved networks](data/discrete.json) · [Exact bounds](data/bounds.json) · [Reproduce](#reproduce)

Download the HTML and open it locally. Switch between **One best guess** and **Two tickets** without changing the evidence. Then flip a cell or move the slider. The example runs all 20 final models and calculates the exact prices separately.

## The result

All 20 final fits learned to keep the colours outside an offer separate and average over the colours inside it. They started with equal probabilities of doing either in each role. The ten networks for each reward learned what that grouping was worth.

| Normalised price, mean of ten fits | One best guess | Two independent tickets |
|---|---:|---:|
| Learned value at a 1-to-3 split | 0.493 | 0.755 |
| Exact value at that split | 0.500 | 0.750 |
| Mean absolute error on every two-button table | 0.00257 | 0.00215 |
| Strict rankings recovered by every fit | 36,188 of 36,188 | 46,268 of 46,268 |
| Uniform error bound for one four-colour reading | 0.00722 | 0.00657 |
| Uniform error bound for any finite bundle | 0.01224 | 0.02623 |

Bounds are rounded up and apply to the mean bid under each reward. They concern the supplied **complete binary outcome table** with independent uniform colours. There is no restriction on the number of buttons. Individual runs can be less accurate. The worst individual two-ticket error for one four-colour reading was 0.07855 rounded up.

### What the rewards mean

The buyer commits before any colours arrive. Buying reveals enough to answer perfectly and earns one point less the price. Declining reveals all the colours outside the offer. A separate forecaster uses the practice records consistent with them.

* With **one guess**, the forecaster chooses the more likely sign.
* With **two tickets**, the forecaster draws two independent guesses from its predicted probabilities. It wins if either is right. The buyer cannot coordinate them.

For a fixed outside setting, let p be the fraction of positive answers among the remaining possibilities. A calibrated forecaster loses with probability min(p, 1 − p) in the first game and p(1 − p) in the second. Normalising by the cost of resolving a fair guess gives two curves.

**One guess** gives 2 min(p, 1 − p). **Two tickets** give 4p(1 − p), the variance of the hidden sign coded as ±1. Average the appropriate curve over the possible outside settings. The second average is precisely our earlier total variance effect. The training environment only sampled responses, guesses and wins. These formulas are evaluation and analysis.

The final networks learned piecewise linear functions of the grouped sign frequencies. Once we checked their two learned gates, a calculation with rational versions of their actual coefficients gave [the uniform error bound](influence.pdf#page=8). The worst two-ticket fraction is 5/6, absent from practice offers of 16 or 64 settings.

### Why the reward matters

For the old hidden routes each button is either irrelevant or leaves a fair sign once everything else is fixed. Both measures agree there. The old task cannot distinguish them.

With two four-colour buttons, all 65,536 binary rules produced **zero strict reversals**. Exactly 10,848 rules had a strict preference under just one reward. Parity explains why.

With three such buttons we constructed a [sharp reversal](influence.pdf#page=5). The same evidence gives the following prices.

| Reward | A | B | C | Winner |
|---|---:|---:|---:|---|
| One guess | 0.625 | 0.500 | 0.250 | A |
| Two tickets | 0.625 | 0.750 | 0.250 | B |

Both winning margins are ⅛. The increase in any normalised price lies between 0 and ¼, so the smaller of two opposite margins cannot exceed ⅛. All 20 final fits chose the appropriate winner. This example concerns the price of a last missing reading. Choosing a first observation in a general sequential problem is a different question.

## How the experiment changed

1. The [first plan](plan.md) followed exploratory pilots. The initial shared model learned how much to mix colours in each role. Its five-fit two-ticket average had mean error 0.00795. Letting the model favour arbitrary colour names increased that to 0.06744. A shuffled control attained perfect strict rankings with mean error 0.35833. Scores expose errors that rankings miss. [Models](data/fits.json) · [Full comparisons](data/scores.json)
2. A [scale test](stress.md) found that a tiny amount of mixing accumulates. On a product of 635 balanced signs and a spare button, the average of the first five two-ticket networks valued the spare most. We verified this as the first reversal in that family. Rounding the mixing weights to hundredths fixed the leakage on those five models. Only six of ten fresh fits met the same condition. [Certificate](data/certificate.json) · [Additional runs](data/repeat.json)
3. In the [discrete experiment](discrete.md) we restricted each role to a learned choice of copying or averaging. All 20 runs learned the correct grouping. The models had a shared set of operations, a supplied offer mask, two piecewise linear functions with 13 heights each and a linear price term for each action. We designed these restrictions. [Fit code](discrete.py) · [All weights and traces](data/discrete.json) · [Rational envelopes](bounds.py)

These are local, staged experiments. The last architecture is a response to the earlier failures. The results are internal checks and an AI-assisted working note for independent review. We make no claim of priority. [Research context and limitations](influence.pdf#page=10)

## Transfer to sequential decisions

The price learners practised on three or four buttons, buying two or three at once. Each fit used 1,536,000 practice offers, each with a complete table of 64 or 256 entries. The separate forecaster trained from 4,194,304 sign draws per seed. In the transfer experiment the price networks were frozen. We reused the earlier three decision coefficients and substituted the learned bids for the original formula.

| Seven-button layouts | Withheld cases | Exact routes and correct guesses per final model |
|---|---:|---:|
| 20 from the previous study | 163,840 | 163,840 |
| 12 fresh extended layouts | 98,304 | 98,304 |

Each layout required a separate outcome predictor fitted to 8,192 complete labelled vectors. The predicted signs were correct on all entries in this synthetic test. The learner saw only requested colours of the live case. We enumerate predictions for all possible continuations. This becomes expensive with increasing dimension. The bound does not cover errors in the supplied table. A complete table also permits a direct calculation of influence.

[New predictors](data/predictors.json) · [First transfer](data/routes.json) · [Final results](data/bounds.json) · [Direct checks](audit.py)

## Reproduce

Use this folder with the companion [learned-stopping](../learned-stopping/) folder beside it. We used Python 3.12.3 and NumPy 2.5.5 on Linux x86-64, with one numerical thread per worker. The optional checks use Lean 4.35.0 and pdfTeX 1.40.25 on TeX Live 2023/Debian.

```sh
python3 -m venv /tmp/influence-env
/tmp/influence-env/bin/python -m pip install -r requirements.txt
/tmp/influence-env/bin/python -B verify.py
/tmp/influence-env/bin/python -B verify.py --full --jobs 8 --lean --paper
```

* [Replay](verify.py) checks [file hashes](evidence.sha256), the chart, viewer, rankings, route tests, the parity example and the exact interpolation bounds. It also checks 120 numerical derivatives, 336 comparisons with dense attention and 131,072 end-to-end decisions starting from blank histories without a reference route.
* Full mode refits 58 price networks and the 12 new outcome predictors. It compares their selected weights exactly, permits an absolute difference under 1e−10 on numerical summaries, and checks the exact rational strings. Numerical library changes may affect training reproducibility.
* [Ten Lean declarations](lean/Influence.lean) cover the two-ticket loss identity, the gap and reversal inequalities, four-colour parity, the concrete witness and a finite averaging bound. Training, probability reductions and the trained coefficient checks are outside Lean.
* Rebuild the [paper](influence.tex) with `bash render.sh /tmp/influence.pdf`. Run the [optional browser checks](browser.cjs) using `node browser.cjs /path/to/playwright-core` and set CHROME to a Chromium executable if needed.
