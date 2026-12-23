# GS65 · The hierarchy of consecutive weights

[Read the 12-page paper](hierarchy.pdf) · [Download the interactive example](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.10.0/explore.html) · [Download this study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.10.0/gs65.zip)

**The seven balances at eight weights extend to an infinite nested family.** A column assigns a plus or a minus to each row. The positive and negative sides must have equal total weight. Our columns determine the weights uniquely up to scale. The smallest positive integer solution, in order, is 1 through n.

## Start at sixteen

There are 657 ways to split 1 through 16 into equal halves of 68, counting a split and its reverse once. The [15 selected divisions](data/standard16.txt) are independent. Their top left block is the [original eight-row matrix](data/standard8.txt). Row 3 is positive throughout.

* Column 1 puts 1, 2, 3, 4, 8, 9, 12, 13 and 16 on one side. The original total 18 has gained 50.
* Column 8 keeps that first group of five and replaces 9, 12, 13 and 16 by 10, 11, 14 and 15. Both sides still weigh 68.
* [Lean](lean/Doubling.lean) checks that the 15 equations hold **if and only if** every weight is its row number times the first weight. The [comparison script](lean_model.py) verifies the equations against the sign file.

## Why it keeps working

[Page 5](hierarchy.pdf#page=5) proves the induction. Extend each old column with the same balanced signs. Make the new columns by reversing specified subsets of those signs. Each subset introduces one fresh position in a suitable ordering. After subtracting signed copies of row 3, the new part of the matrix is triangular with pivots of magnitude two. Deleting row 1 gives a determinant of magnitude 2 to the power n − 2 for every n.

* [Adding four](hierarchy.pdf#page=6) gives one nested family for 8, 12, 16, 20 and every subsequent multiple of four.
* [Doubling](hierarchy.pdf#page=7) gives a second family for 8, 16, 32, 64 and onward. At each level it uses exactly one column per nonconstant split of a smaller set of rows. With 16 weights these rows are 3, 5, 6, 7, 9. Their 15 splits are all present. The two constructions can differ at the same size.

## What forces the weights

At 16 fix the rows 3, 5, 6, 7, 9, 12, 13, 16. The other weights total 65. Every nonconstant split of the fixed rows is possible. The constant split is impossible, since 71 exceeds 68 by three. [This gap of three](hierarchy.pdf#page=3) persists when we assign the outer pair from each new group of four to the fixed rows and the inner pair to the other rows.

The [converse on page 4](hierarchy.pdf#page=4) concerns any n distinct positive integer weights split into equal-sized sets, with n a multiple of four from eight onwards. Assume the other set omits 3 and sums to n(n+1)/4 − 3. If a balance puts the smallest fixed weight opposite every other fixed weight, then the weights must be 1 through n. We need only this one split given the hypotheses. The full matrix determines their order as well.

Two [counterexamples](hierarchy.pdf#page=9) limit the conclusion. The [repeated weights](data/repeat16.txt) still give 68 per side. The [larger example](data/larger16.txt) replaces 9 with 17 and gives 72 per side, so the old maximum property does not persist. This second example keeps all 15 splits on the five selected rows. It lacks the required singleton balance on the eight fixed rows.

## Connection to the earlier panels

[Pages 11 and 12](hierarchy.pdf#page=11) keep all earlier levels in place while one sign changes at each depth. A 401-switch panel contains all six levels from 8 through 256 across depths 0 to 48. The column order is given. Other choices of the largest level give [six paths and 636 panels](data/panels.txt) in total. The [direct audit](data/audit.txt) checks every determinant and rank modulo three.

The [measurement replay](data/observed.txt) reuses the GS62 input, GS59 decoder and GS64 masking procedure. With 402 testing primes it recovers all 401 sign columns from masked answers with reference positions, up to signs and order. It checks 3,713,274 yes-or-no answers against the recurrence. These are designed witnesses. No frequency law, arithmetic explanation of 18 or improvement over depth 833 is claimed.

## Reproduce

Use Linux, Python 3.10 or newer, Bash and GNU core utilities with assertions enabled. From this folder run

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --decode
bash replay.sh
~~~

Quick mode checks the sign files, independent minors, projections, sums and paths, compares the Lean equations to the 16-row file, and regenerates the offline example. The next mode adds the masked observations. The full replay also checks divisibility against the original recurrence. These modes use the Python standard library.

* With python-flint 0.9.0, run `python3 audit.py` to reproduce the [direct determinant and rank calculations](data/audit.txt).
* [Nine Lean declarations](lean/Doubling.lean) include the 16-row equivalence and the ordered-list inequality. See the [dependency audit](lean/checks.txt). In the lean folder with Elan installed, run `lake update`, `lake exe cache get` and `bash check.sh .` with the pinned toolchain. An absolute path to another Lake project with matching Mathlib may replace the dot. The general matrix construction, its hypotheses and the depth proof are outside this formalisation.
* Run pdfLaTeX twice on [hierarchy.tex](hierarchy.tex) to rebuild the paper. Open [explore.html](explore.html) locally. With Playwright Core and Chrome, `node browser.cjs` tests the eight sizes, all 128 cuts including the missing one, the two counterexamples and the depth control. Set CHROME to select a different executable.

The [local plan](plan.md) preceded the calculations. The extension by four, the two sizes of projection, the singleton criterion and the depth paths were exploratory. AI-assisted working paper for independent review. No priority claim.
