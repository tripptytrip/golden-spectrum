# GS66 · Why three?

[Read the 12-page paper](gap.pdf) · [Download the interactive explanation](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.11.0/explore.html) · [Download this study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.11.0/gs66.zip)

**Three is the first gap at which a missing digit must show up in a split of one or two fixed weights.** The original eight-weight problem forces gap three if every nonconstant split must work and the available digits must fill their range.

## The pairing argument

Take the weights 1 through n. The positive and negative sides of a balance each weigh T = n(n+1)/4. Divide the labels into fixed and free sets. Let B be the total free weight. The gap is g = T − B. A digit is a sum of some free weights, including zero for the empty sum.

When a nonempty proper subset of fixed weights goes on the positive side, its sum minus g must be available as a digit. For example, with fixed weights 3, 4, 6, 8 and free weights 1, 2, 5, 7, the gap is three. The fixed pair 3 and 4 needs 3 + 4 − 3 = 4. The free weights cannot make 4.

If every singleton works, all weights below g are free. Suppose the first missing digit is d. The free labels up to d sum to exactly d − 1. Pair the labels from g to d from the ends inwards. Every pair sums to g + d, so a pair of fixed labels would require d. If every pair works, at least one member of each pair is free. Together with the smaller labels, they weigh at least g(d − 1)/2. That exceeds d − 1 for g ≥ 3. [Page 3](gap.pdf#page=3) gives the proof and [page 4](gap.pdf#page=4) gives counterexamples at one and two.

[Lean](lean/Gap.lean) proves the general implication in `Golden.Gap.coverage`. Each free label contributes its own value, each fixed label zero. The hypotheses say all labels below g are free and every pair of fixed labels can obtain its required digit. The conclusion covers every integer from zero to the total free weight.

## Which gaps can occur?

Here the two sets have equal size and n is divisible by four. Require every nonconstant split and all digits.

| Weights | Fresh choice of sets | Preserve the original eight assignments and add pairs |
|---|---|---|
| 8 | 3 | 3 |
| 12 | 1 through 4 | 1 through 3 |
| 16 | 1 through 5 | 1 through 3 |
| 32 | 1 through 9 | 1 through 3 |
| 104 | 1 through 27 | 1 through 3 |
| 320 | 1 through 81 | 1 through 3 |

* [Fresh splits](gap.pdf#page=5) admit every gap from 1 through n/4 + 1 for n ≥ 12. From n = 16, the number of assignments attaining the maximum is p(n/4 + 1) − 1, where p counts integer partitions.
* [Inherited assignments](gap.pdf#page=7) have 3 as their smallest fixed label. The next four weights can preserve the gap or change it. At 32 weights, only 64 of 4,096 permitted histories keep three throughout. The [same nested matrices](gap.pdf#page=8) work for all these histories.
* [Exact counts](data/checks.txt) come from the [census](gaps.py) and [checks](checks.py). The study uses the original signs and helper functions from GS65.

## Connection to powers of three

The closest column at the missing corner puts all fixed weights together and all free weights opposite. Appending this column to the GS65 sign matrix gives [normalized determinant exactly g](gap.pdf#page=9). The last Smith entry is 2g. Only gap three among the inherited choices loses rank modulo three at this completion.

The [path construction](gap.pdf#page=10) allows any subsequent integer multiplier b ≥ 2. After e steps the normalized determinant is g times b to the power e. We tested all combinations of five gaps with multipliers 2, 3, 5, 7 and 11. The [direct determinant and rank audit](data/audit.txt) covers all 255 panels and their designated minors. The [prime replay](data/observed.txt) recovered all 401 columns up to signs and order and checked 1,758,348 yes-or-no decisions. It reuses the 402 testing primes and 800 reference positions from GS62 with the decoder and masking code from GS65.

The arithmetic claim depends on the specified completion. Choosing a different column can change the determinant. The gap requires a designation of fixed rows. The checks do not explain the three member names in the prime observations or the recurrence multiplier 18.

## Reproduce

Use Python 3.10 or newer, Bash and GNU core utilities on Linux. Leave assertions enabled. In this folder run

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --decode
bash replay.sh
~~~

The quick replay checks the census, explicit examples, nested matrices, path arithmetic and offline demonstration. The next mode adds the masked observation replay. The full mode checks the recurrence decisions. All three use the Python standard library.

* With python-flint 0.9.0, run `python3 audit.py` for the direct calculations. It computes determinants from sign differences using integer arithmetic and ranks over the field of three elements.
* [Twelve Lean declarations](lean/Gap.lean) cover the threshold and supporting steps. See the [dependency audit](lean/checks.txt). In the lean folder with Elan installed, run `lake update`, `lake exe cache get` and `bash check.sh .`. An absolute path to another Lake project using the same Mathlib may replace the dot.
* Use pdfLaTeX twice on [gap.tex](gap.tex) to rebuild the paper. Open [explore.html](explore.html) locally. The optional `node browser.cjs` uses Playwright Core and Chrome to check every digit in the four examples and every size and arithmetic control. Set CHROME to select a different browser executable.

The [local plan](plan.md) predates the computations. The pairing theorem, exact partition count and closest-column result arose during the study. AI-assisted working paper for independent review. The general matrix and counting proofs remain outside Lean. No claim of priority.
