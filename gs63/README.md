# GS63 · Seven switches, eight weights

[Read the 11-page paper](structure.pdf) · [Download the interactive balances](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.8.0/explore.html) · [Download the complete study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.8.0/gs63.zip)

**If 834 is possible with the 397 fixed groups of [GS62](https://github.com/tripptytrip/golden-spectrum/blob/v0.7.0/gs62/through.pdf), it has to use the same seven balances as 833.** The roles of the rows would change. The measured maximum remains 833, with upper bounds of 834 for this fixed set and 841 over all 401-switch designs.

## A small object inside a large panel

In a single 401 by 401 sign panel, connect two switches when their absolute inner product exceeds 100. Seven switches stand out. Three connect to all of the other four, and every other switch is isolated. No other seven switches can have rank four after deleting four rows. The [uniqueness proof](structure.pdf#page=4) uses a general fact about ranks of sign matrices.

Read only those seven switches in the 833 panel. There are four types of rows repeated many times and four individual exceptions, allowing sign reversal. Keep one row of each type. Give those eight rows weights 1 through 8 in the right order. After choosing signs, every switch divides the weights into two sets adding to 18. There are exactly seven such divisions and every one appears.

| Depth | Signed coefficients of the four fixed types | Weights of the four additions |
|---|---|---|
| 545 | −6, −3, −5, −7 | 1, 2, 4, 8 |
| 831 in GS60 | 7, 5, 6, 3 | 1, 2, 4, 8 |
| 832 | 2, −1, 3, 5 | 1, 2, 4, 8 |
| 833 | 3, 6, 7, 5 | 1, 2, 4, 8 |
| 834 if it exists here | Any permutation of −2, 1, 3, 5 under consideration | 4, 6, 7, 8 |

The [reader](recognize.py) recovered the seven switches and the four additions in [all 834 panels](data/reader.txt), taking one sign panel at a time. We calibrated the axes once on the GS62 observations. We also isolated the 833 panel with just its 800 references and repeated the whole recovery. The 545 example shows why the local geometry alone cannot determine the depth.

The [older 831 panel](earlier.py) contains the very same balances and an extra isolated edge. Removing isolated edges lets the reader identify its seven switches too. The 18 on each side comes from halving 1 + 2 + ⋯ + 8. We have no proof that it is tied to the multiplier in the recurrence.

## Why these weights

The eight-row matrix has rank seven. The primitive integer relation between its rows has an absolute coefficient sum at most 36. Only the weights 1 through 8 attain that maximum. The [exact enumeration](profiles.py) recovers 143 possible profiles, agreeing with the count in [OEIS A155745](https://oeis.org/A155745). See also [da Silva on cube hyperplanes](https://www.sciencedirect.com/science/article/pii/S0024379504004562). We make no claim of priority for the classification.

Of 70 ways to choose four rows for the additions in this maximum profile, [12 preserve the seven column types](data/profiles.txt). Only the choice at 833 gives every digit from 0 to 15. The required choice at 834 is the only one with total 25.

## What is left to prove

[Two enumerations](structure.pdf#page=7) agree on the 32 lists of seven digits left by the first bounds. A single [quadratic inequality](structure.pdf#page=8) eliminates the eight lists with weights 6, 6, 6, 9. It combines an integer constraint on changes of digits with the permitted range of each digit.

For 4, 6, 7, 8, [24 targets](data/targets.txt) remain. The coefficients are the absolute values of [the signed cofactors](inputs/cofactors.txt) excluding four special positions, with the absolute value of their original full sum appended. Each of the resulting 394 coefficients can be multiplied independently by any of the 16 digits

~~~text
0  4  6  7  8  10  11  12  13  14  15  17  18  19  21  25
~~~

Reaching one target exactly would construct an 834 panel. Ruling out all 24 would prove 833 optimal for the fixed set. [Page 10](structure.pdf#page=10) proves both directions, including the rank condition. Neither conclusion has been established.

## Reproduce

Run on Linux with Bash, GNU core utilities and Python 3.10 or newer. Keep Python assertions enabled. The main checks require only the standard library.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
~~~

Both modes check the previous bounds, all profiles, the [corner lists](data/corners.txt), the [integer certificate](quadratic.py), the 24 targets and the saved table. Quick mode tests the reader at four depths. Full mode also verifies 5,466,798 recurrence decisions and scores the reader on all 834 panels.

The GS60/61 witness and the GS62 inputs, table and four scripts [design](design.py), [certificate](certificate.py), [observations](observe.py) and [calibration](recover.py) are included to make the replay self-contained. The search in [find.py](find.py) uses numerical optimisation to find the coefficients. The proof verifies their integer values directly. The local [plan](plan.md) preceded the computations. The recognition theorem and cube comparison were exploratory.

## Additional checks

* With python-flint 0.9.0, run `python3 audit.py`. This [second calculation](data/audit.txt) rebuilds the binary square directly and checks the signs of all 399 characteristic coefficients for the inequality in unshifted coordinates.
* To repeat the optional search, use NumPy 2.5.5 and SciPy 1.18.1. Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 find.py`. The initial centre comes from a smoothed distance estimate. A log barrier then adjusts positive multipliers of the interval and integer inequalities. The code passes its output through the integer check without overwriting the saved certificate. Numerical results may vary by environment.
* [Seven Lean declarations](lean/Seven.lean) verify local algebra and inequalities. The [dependency audit](lean/checks.txt) uses Lean 4.35.0 with the Mathlib revision in the Lake file. With Elan installed, run `lake update`, `lake exe cache get` and `bash check.sh .` in the lean folder. An absolute path to a matching Lake project can replace the dot.
* Run pdfLaTeX twice on [structure.tex](structure.tex) to rebuild the paper. Open [explore.html](explore.html) locally. The optional `node browser.cjs` checks seven balances and all 12 divisions at three widths using Playwright Core and Chrome. Set CHROME to use a different browser executable.

AI-assisted working paper for independent review. The formal checks cover parts of the argument. The finite enumerations and the full proof still need independent review.
