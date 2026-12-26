# When to stop reading

26 December 2026 · Synthetic experiment following [The value of a first reading](../delayed-value/README.md)

**Can a network learn a whole sequence of observations, including when to stop?** We gave it seven unmarked buttons, a charge for each reading and a point for a correct final guess. It received no route, target length, or signal that a particular button was worth reading. Each reply could change which button mattered next.

[Ten-page working paper](sequence.pdf) · [Interactive example](explore.html) · [Transfer results](data/transfer.json) · [Exact checks](data/audit.json) · [Reproduce](#reproduce)

Download the HTML and open it locally. Try examples 1 and 4 on the same fitted network, then change a reply yourself. Switch to **If read next**. At the start every button has essentially zero immediate value. Switch back to **If read last** and one button stands out.

## What happened

On 20 new layouts a three-coefficient decision layer trained on a single two-reading task followed the exact route, stopped at the first decisive opportunity and gave the right answer on all **163,840 withheld cases**. A direct planner using the same practice data matched it. We fitted a separate outcome model for each layout and supplied a mathematical measure of interactions. The decision layer alone transferred unchanged.

| Required readings | Withheld cases | Exact route and correct answer |
|---:|---:|---:|
| 2 | 82,146 | 82,146 |
| 3 | 40,788 | 40,788 |
| 4 | 28,689 | 28,689 |
| 5 | 12,217 | 12,217 |

The full population includes the practice half. Across all 327,680 layout–case pairs, the system took 2.825 readings on average. It achieved the optimal payoff of 0.85875 at a cost of 0.05 per reading. The two underlying mechanisms have different optimal payoffs. On the longer one, even an adaptive policy committed to a fixed number of readings earns at most 0.75. Knowing when to stop raises the optimum to 0.85625. [Proof and comparison](sequence.pdf#page=3)

## How the answer can stay hidden

Each button returns one of four equally likely colours. Its secret coding converts that colour into a sign and a branch. The branch chooses the next button. At a terminal the sequence ends with no visible flag. The hidden answer is the product of the signs along the route. Every unrevealed required sign keeps the final answer perfectly balanced.

On the tenth withheld case of layout 4100, the fitted policy asked C, A, B, D and F. The true odds remained 50–50 through the fourth reply. After F the network stopped and guessed minus. On another case it stopped after C and G. [Worked example](sequence.pdf#page=1)

## Why the useful button stands out

Imagine a button is the last unknown colour. Vary it, measure the variance of the predicted answer, then average over the possible values of the other unknown colours. This is a total variance effect. We introduced it after the first model struggled on longer paths.

For the true function in this family, the effect **equals the probability that the button is still needed**. Fix every other colour. If the path skips that button the answer stays constant. If it visits, the button's independent sign makes the answer evenly split. This gives two consequences.

* The next essential button scores one. Every later button in these layouts scores at most 5/8. With conditional root mean squared prediction error at most 0.10 on each true route prefix and the stated score inequalities, the policy always follows the path to the end. We checked all 3,876 prefixes with exact arithmetic. The worst error was 0.073802 rounded upwards.
* Adding the effects of unread buttons gives the **expected number of readings left**. No length labels were used. In an additional diagnostic, the fitted sum came within 0.018 of a reading at every prefix. This is an average over possible continuations. It cannot tell which branch a future colour will choose.

[Proof and certificate](sequence.pdf#page=7) · [Integer enumeration](audit.py) · [Lean components](lean/Sequence.lean)

## What we supplied

* Each layout randomly recodes one of two branching mechanisms. The ceiling of seven distinct readings, available buttons and two stop actions were given. We knew the replies were independent and uniform. At test time the model can use only the colours it asks for.
* Practice consists of 8,192 distinct vectors randomly chosen from the 16,384 possible seven-colour vectors, with a random guess and terminal right/wrong bit per record. In a two-answer task this reveals the correct label. Full practice records are a substantial advantage. Training and test halves within a layout are disjoint.
* The first model fitted action values by replaying partial views of the practice cases. The second used 24 products of learned features to predict the final sign. Its decision rule uses the mean prediction to score each guess and the supplied variance effect to score each reading. We trained three coefficients on layout 1300 from final reward less the price of readings. The rule receives no length estimate.
* The original full-price run stopped without reading. We made practice readings free initially and introduced the price gradually. The first amended run was fixed before testing the 20 new layouts. We retained the failed run and four more seeds per schedule. Any coefficients inside the proven region would also work. [Learning procedure](sequence.pdf#page=6)

Replacing the effect with the immediate change in prediction kept all 163,840 final guesses correct but left only 30,061 exact routes. Average use rose from 2.823 to 3.794 readings. This tests the input to the same frozen policy. It does not compare two separately optimised policies.

## What failed along the way

| Test | Withheld cases | Correct | Exact route and correct |
|---|---:|---:|---:|
| Original network, first fit per layout | 98,304 | 98,279 | 90,201 |
| Average action scores of five fits | 98,304 | 98,304 | 97,559 |
| Five fits with a check for immediate completion, new layouts | 98,304 | 98,304 | 98,304 |
| Same procedure, five-reading cases on four harder layouts | 4,212 | 2,388 | 0 |

The direct empirical planner solved the difficult cases as well. On a separate 12-layout test, keeping six random replies per practice case gave the 24-product model 99.26% accuracy and 94,309 exact successes in 98,304 attempts. Keeping five gave 84.32% and 13,697. A smaller model reached 92.42% accuracy on five replies and the direct planner reached 93.61%. The original two-reading source task still used complete records. [Missing-data results](data/gaps.json)

There is also a hard limit. In the standard family two rules can agree on the joint distribution of every three revealed colours and the label while disagreeing on one quarter of all answers. With fresh independent practice cases, at most three readings per case and equal prior odds on the rules, even an unlimited number of such cases allows at most 87.5% average accuracy on a fresh case. The sampling condition matters. [Proof](sequence.pdf#page=9)

## Evidence in order

These are internal tests with local plans, developed in stages. The first pilot, the finish check, the choice of the interaction model and the change to gradual pricing informed later experiments.

| Stage | Method | Records |
|---|---|---|
| [Original plan](plan.md) | [Generator](world.py), [fit](fit.py), [protocol](protocol.py), [evaluation](evaluate.py) | [Results](data/results.json), [204 networks across stages](data/policies.npz) |
| [Follow-up](extension.md) | [Lookahead](follow.py), [missing replies](partial.py) | [Results](data/follow.json) |
| [Fresh cases](confirmation.md) | [Standard and extended layouts](confirm.py) | [Results by length](data/confirm.json) |
| [Interaction model and amendment](interactions.md) | [Predictor and decision layer](product.py), [pricing comparison](cost.py), [transfer](transfer.py) | [First attempt](data/head.json), [both schedules](data/cost.json), [20 selected predictors](data/outcomes.npz), [results](data/transfer.json) |
| [Coverage test](gaps.md) | [Integrated prediction and direct planner](gaps.py) | [Results](data/gaps.json) |

The [paper](sequence.pdf#page=10) relates the experiment to active feature acquisition, fitted action values, Sobol’ variance effects and influence-based decision trees. This is an AI-assisted working note for independent review. No claim of priority, neural superiority or transfer to real data is intended.

## Reproduce

The reference environment is Linux x86-64, Python 3.12.3 and NumPy 2.5.5. Run these commands from this folder. Use a fresh environment for this experiment.

```sh
python3 -m venv /tmp/sequence-env
/tmp/sequence-env/bin/python -m pip install -r requirements.txt
/tmp/sequence-env/bin/python -B report.py
/tmp/sequence-env/bin/python -B verify.py
/tmp/sequence-env/bin/python -B verify.py --full --jobs 8 --lean --paper
```

* [Report](report.py) prints the main counts, worked example, errors and comparisons from the study files.
* [Replay](verify.py) checks the [manifest](evidence.sha256), viewer and 216 numerical derivatives. It scores the saved models, verifies the integer certificates and refits the separate coverage experiment. The default is four worker processes with one numerical thread each.
* Full mode also refits all 204 action networks, the source decision layers and the transfer predictors. It compares selected weights and recorded results exactly. Changes in numerical libraries or processor can affect exact reproducibility. No test label enters training or restart selection.
* The optional Lean check uses Lean 4.35.0 with its standard library. [Eleven declarations](lean/check.sh) cover the four-colour variance, finite summation, price and score comparisons and a bound given the disagreement rate. The probabilistic reduction, error projection, network training and link to the numerical data remain outside Lean.
* The optional paper check compares a new build of [sequence.tex](sequence.tex) byte for byte using pdfTeX 1.40.25 on TeX Live 2023/Debian. Use `bash render.sh /tmp/sequence.pdf` to build separately.
* The [browser test](browser.cjs) uses Node, Playwright Core and Chrome. Run `node browser.cjs /path/to/playwright-core`, setting CHROME to a Chromium executable as needed. It checks all 245 possible route histories for layout 4100, four example paths, altered replies, the coverage table and four screen widths.
