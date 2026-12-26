# Can a network learn the value of a first reading?

26 December 2026 · Synthetic experiment following [Observation and decision value](../observation-value/README.md)

**Yes, under controlled conditions.** A first reading can leave the odds exactly at 50% and still tell us which question to ask next. Five policies trained on three to five buttons found the right first button on all 512 new layouts at six, eight, twelve and sixteen buttons at the main calibration budget. A direct empirical calculation matched the result.

[Read the ten-page working paper](delayed.pdf) · [Try the interactive example](explore.html) · [Test plan](plan.md) · [Frozen results](data/scores.json) · [Follow-up](follow-up.md) · [Reproduce](#reproduce)

Download the HTML and open it locally. Try starting with B and then A. Select **All pairs tie** to see how much difference the first decision can make when every fixed pair has the same value. The first example runs the [first fitted policy](data/fit-201.json) on exact input probabilities.

## The experiment

You get two readings to guess a hidden sign. Each button gives a colour. In the simplest layout the first colour from B tells you whether to read A or C and whether to keep or reverse the sign you get there. Reading B alone leaves a fair guess. Reading A or C first uses up the chance to choose between them. Every button has the same number of equally likely colours.

We shuffled the button and answer names for each layout. Each network saw sample averages of the target sign for each pair of answers on independent labelled calibration objects. The architecture can rate a different follow-up for each possible first answer. A supplied majority vote makes the terminal guess. The only training reward for the policy is whether that guess was right. There is no preferred first action in the training labels.

| Buttons | Calibration labels per layout | Best fixed pair | Trained choices | Direct rule |
|---:|---:|---:|---:|---:|
| 6 | 12,000 | 60.000% | 100.000% | 100.000% |
| 8 | 43,904 | 57.143% | 99.984% | 99.984% |
| 12 | 255,552 | 54.545% | 99.980% | 99.980% |
| 16 | 864,000 | 53.333% | 99.979% | 99.979% |

These are **expected final accuracies**. Each row averages over all possible replies, 128 new layouts and five frozen fits. Weights transferred without retraining. Every layout still required its own labelled data. Each fit used 38,400 training layouts, 92,569,600 calibration labels and 38,400 final rewards.

At sixteen buttons, using just 108,000 labels per layout lowered the network to 62.27% and the direct calculation to 63.42%. The direct method takes the largest estimated benefit among follow-ups for each potential first answer, then averages over those answers. [Methods and transfer, pages 2–4](delayed.pdf#page=2)

## The harder test

What if every fixed pair is equally useful? We gave one button a different useful partner for every group of answers. The other buttons can use any partner on one group and have no useful partner on the remaining groups. The useful opportunities overlap. Their totals are identical.

The networks all solved this problem through six buttons with exact input tables. With 3,072,000 calibration labels per six-button layout they chose the right first action only **22.5%** of the time. The direct rule chose it in all 128 layouts. Inspection of the weights revealed two problems.

1. Learned offsets in the eight units flatten weak signals. The five [exact cutoffs](data/thresholds.json) imply last successful sizes of 12, 7, 154, 21 and 6 buttons in this family, under exact arithmetic with population means.
2. Averaging the alternative follow-ups can shrink the difference between first choices quadratically as the signal weakens. Taking the strongest one keeps a larger difference.

After these observations we ran an [exploratory comparison](data/follow.json) on 256 fresh six-button layouts at the same high budget.

| Policy | Best first button | Expected final accuracy |
|---|---:|---:|
| Original network | 25.55% | 50.313% |
| Select the strongest follow-up | 66.80% | 50.569% |
| Also remove the learned offsets | 99.61% | 50.849% |
| Direct rule | 100.00% | 50.870% |
| Exact optimum | 100.00% | 50.909% |

On a second variant with less overlap, the same two adjustments raised first-choice accuracy from 19.53% to 95.86%. The direct rule reached 98.83%. With less calibration the changes often did little. These follow-ups were designed after the main results. [Explanation, pages 5–7](delayed.pdf#page=5)

## An exact bound beyond the networks

With **n** available readings and a budget of **h** distinct readings, the gain from adapting can be at most **choose(n − 1, h − 1)** times the gain from the best fixed set. Gains are measured over the best decision made without readings, before measurement costs. This assumes a finite decision problem in which the outcomes exist before selection and reading does not change them.

The first button is fixed. Count all sets of the allowed size containing it. For each such set, replay the adaptive strategy using only answers in that set. Revert to the blind decision as soon as it requests anything unavailable. On each object exactly one of these replays completes. Its gain is the adaptive gain, and all others add zero. The gain from each replay is bounded in expectation by the best fixed set.

The [construction on pages 8–9](delayed.pdf#page=8) attains this ceiling for every budget, even when **all fixed sets at that budget tie and all smaller sets are useless**. With five buttons and three readings, every fixed triple gains 1/2160 over guessing and adapting gains 1/360. The multiplier is six. [Complete outcome checks](data/audit.json)

## Context and limitations

This is an AI-assisted working paper for independent review. The task belongs to the literature on active feature acquisition, including [Shim, Hwang and Yang](https://proceedings.neurips.cc/paper/2018/hash/e5841df2166dd424a57127423d276bbe-Abstract.html) and [Valancius, Lennon and Oliva](https://proceedings.mlr.press/v235/valancius24a.html). They provide context for the question. We make no claim of priority or superiority over their implementations.

All data are synthetic. The supplied two-step architecture, labelled pair tables, uniform answer law and terminal guess rule are material assumptions. Without labels, every layout produces the same distribution of observable colours. The network has no evidence for choosing a particular first button in that case. No policy was trained for three or more readings. The combinatorial theorem covers those budgets separately.

## Reproduce

The reference environment is Python 3.12, NumPy 1.26.4 and a single numerical thread per worker. Run in this folder.

```sh
python3 -m venv /tmp/delayed-env
/tmp/delayed-env/bin/python -m pip install -r requirements.txt
/tmp/delayed-env/bin/python -B verify.py
/tmp/delayed-env/bin/python -B verify.py --full --lean --paper
```

* The quick check verifies [checksums](evidence.sha256), 120 gradient coordinates, the generated viewer, [complete outcome enumeration](audit.py), [weight certificates](thresholds.py), all 14 population cases and one sampled test.
* Full mode reruns [training](train.py) with the [shared policy](policy.py), all [44 primary conditions](evaluate.py) and all [six exploratory conditions](follow.py). It uses temporary files and up to five workers. It compares recorded numeric results with absolute tolerance 1e−10 and relative tolerance 1e−11. Variations in numerical libraries can change stochastic paths.
* [Eleven Lean declarations](lean/check.sh) use the pinned Lean 4.35.0 standard library. They check the finite partition and sum argument given the set count and fixed-set bounds, the activation identity, a comparison inequality and the signs and thresholds of five integer-rescaled weight tables. [Translation from the saved weights](certificates.py) is checked separately. The probability arguments, simulation reduction and link to policy behaviour remain in prose.
* The PDF check compares a fresh build of [delayed.tex](delayed.tex) byte for byte using pdfTeX 1.40.25 on TeX Live 2023/Debian. Alternatively use `bash render.sh /tmp/delayed.pdf`. Optional [browser tests](browser.cjs) use Node and Playwright Core via `node browser.cjs /path/to/playwright-core` with the CHROME environment variable pointing to a Chromium executable.
