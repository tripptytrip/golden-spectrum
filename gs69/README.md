# GS69 · All 833 layers from prime agreements

[11-page paper](balanced.pdf) · [Interactive equations](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.14.0/explore.html) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.14.0/gs69.zip)

**Four values, each indivisible by three, combine to give a sum with 832 trailing zeros in base three.** At one common scale the last nonzero layer is

> −4 x(831) + 2 x(1032) + 8 x(2627) − x(3808) ≡ 3⁸³² (mod 3⁸³³).

Reverse any single sign and the sum becomes indivisible by three. Open the offline page in a browser to try this on any of the 833 layers. The numbers in parentheses are anonymous group positions starting at zero.

## Which comparisons suffice?

A group has three recurrence sequences. A prime chooses a sequence if it divides a term. Keep the partition of the same 402 complete prime tests by equality of answers at each of 4,533 groups. Keep the lists defining the 834 panels of interest. We assume an independent sign model with dimension equal to the panel size. [Page 2](balanced.pdf#page=2) explains the model and why pairwise totals across groups lose essential information.

The [decoder](decode.py) never assigns switch axes, builds sign rows, reconstructs distances or orders a hidden path. The earlier GS68 answer for this table recovered the switch settings internally. Here the variables are measured groups. That distinction concerns the calculation. The underlying signs may still be identifiable.

| Step | Outcome |
|---|---|
| [Choose independent groups and check 399 short relations](relations.py) | 401 pivots and 399 extra groups certify the integer lift |
| [Read the remaining 3,733 rows](balanced.pdf#page=4) | Each contains 163 to 399 nonzero coefficients, all equal to 1 or −1 |
| [Eliminate 397 common groups](balanced.pdf#page=7) | Four variables remain. Exact integer determinants give each depth from 0 through 833 once |
| [Match a unit and its triple](data/report.txt) | No solutions through radius 7. Two opposite solutions at 8 give the absolute weights 1, 2, 4, 8 |
| [Find powers at that one scale](data/decoded.json) | Unique signed ordering for each of 833 quartets. Four zeros on the terminal panel |

The [sharp bound on pages 5–6](balanced.pdf#page=5) is for a fixed set of pivots to give balanced coefficients on **every possible additional sign row in every compatible full linear model**. The minimum number of groups is twice the dimension minus two. It is 800 in this example. The search used all 4,533 groups. Recovery of a specified depth may demand fewer observations. [Two indistinguishable models](audit/ambiguity.py) give a seven-switch example where even full rank leaves depths 1 and 2 indistinguishable.

Only layers 0 through 6 appear as the first nonzero digit of individual measured groups. The 833 combinations in this study are witnesses in an additive quotient. There is no claim of observing 833 partial primes.

## Reproduce

Use Python 3.10 or later with the standard library. The two longer commands also require g++ with C++20 support. Run from this directory with assertions enabled.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --decode
bash replay.sh
~~~

* Quick verifies the saved pair candidates on the full columns, the short relations, 798 deliberate certificate failures, all 4,533 equations at the recovered scale, all 833 powers, the seven-switch ambiguity and the offline page. It trusts the saved values and candidate list for those checks.
* Decode additionally compiles the [pair screen](prefix.cpp) and recomputes the complete [answer](data/decoded.json) and [report](data/report.txt) from the anonymous table in a temporary directory. Only the Python reader, column arithmetic, screen and anonymous table go into that calculation.
* The default also [shuffles the observations](checks.py) and repeats the inference. The separate [scoring program](audit/check.py) then checks the result against the original construction, the digest of the previous [GS68 file](https://github.com/tripptytrip/golden-spectrum/blob/v0.13.0/gs68/data/quartets.json) and 5,466,798 recurrence decisions. See [permutation and error checks](data/checks.txt) and [scores](data/score.txt). The recurrence check is on the same primes and groups used before.

### Optional second calculation

With python-flint 0.9.0 available, run `python3 smith.py` from this directory. [The script](smith.py) shares the ternary relations with the main computation and uses different integer arithmetic. Panel 693 has determinant −1 in the observed basis. Its rows therefore give another integer basis. Once the 397 common rows are set to zero, the last four columns of the inverse suffice. The script solves for them, checks all group values from those four and computes every four-row Smith form directly. [The result](data/smith.txt) agrees at all 834 depths. The standard replay has no dependency on this library.

### File format

[anonymous.json](inputs/anonymous.json) has just two fields. Each string in `groups` encodes the equal-answer classes in first-occurrence order across tests. Each entry in `panels` is a sorted list of group positions. With the full repository, regenerate it using `python3 prepare.py ../gs62/data/ladder.json copy.json` and compare using `cmp copy.json inputs/anonymous.json`.

In the output, `values` contains decimal strings in group order. Each `results` entry gives the depth and ordered signed weights in input panel order. Remove the groups common to every panel and sort the four remaining positions before applying the weights. The empty weight list marks the terminal quartet. [build.py](build.py) shows how to read these files.

## Proof checks and scope

[Nine Lean declarations](lean/Balanced.lean) cover four signs, monotonicity, uniqueness, the telescoping calculation on chains of arbitrary length, a scalar update and the divisibility of a layer witness. See the [dependency audit](lean/checks.txt). With Elan installed enter `lean/`, run `lake update`, `lake exe cache get` and `bash check.sh .`. An absolute path to a project with the pinned Mathlib can replace the dot.

Compile [balanced.tex](balanced.tex) twice with pdfLaTeX. The optional [browser checks](browser.cjs) use Node, Playwright Core and Chrome. Run `node browser.cjs` where Playwright Core is installed and set CHROME for a different executable. Viewing [explore.html](explore.html) only needs a browser supporting BigInt.

This is a reanalysis of the selected GS62 table. The [local plan](plan.md) has no external timestamp. The earlier result was known. The first prototype used the GS68 search radius of eight. The final version searches upwards from one. The 24-entry pair screen and post-inference design and recurrence checks reuse GS68 code. The lower bound uses the polynomial argument from GS59 after proving that universal balance forces uniqueness of the coordinate lines. No claim of priority. The structural proofs and end-to-end experiment await independent review.
