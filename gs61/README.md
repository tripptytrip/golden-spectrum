# GS61 · Why the last four rows stop at 831

[Read the 10-page paper](ceiling.pdf) · [Explore all 18 patterns](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.6.0/explore.html) · [Download the study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.6.0/gs61.zip)

**None of the eighteen GS60 patterns can reach depth 832.** Fix the 397 groups specified on [page 2](ceiling.pdf#page=2). The largest exponent of three in one nonzero Smith entry of any panel containing them is exactly **831**. The earlier [GS60 witness](https://github.com/tripptytrip/golden-spectrum/blob/v0.5.0/gs60/concentration.pdf#page=6) attains it.

This result holds even if we allow more groups or a drop in rational rank. Across **all** designs on 401 switches the interval remains **831 to 841**. Reaching 832 requires replacing at least one of the fixed groups. No additional observations of the 402 primes were needed for this exclusion.

## What blocks the last step?

The four lower binary rows have 1,600 free bits. The first simplification is to retain seven positions per row. These positions determine the weights used to expand the determinant and limit the contribution available from the other 393 columns.

| Stage | Exact calculation | Outcome |
|---|---|---|
| [GS60 control](data/control.txt) | 59 residual triples and 179 sorted weight lists | 18 possible patterns |
| [Seven special positions](data/corners.txt) | 635,376 distinct normalized sets of four rows, testing both signs | 17 patterns fall short |
| [Weights 6, 6, 6, 9](ceiling.pdf#page=5) | Eight surviving orientations, four divided digit lists | The maximum exceeds the target by about 3.77% |
| [Distance certificate](data/separation.txt) | One common point tested against all four cases | The target requires distance below 51 and above 51.4 |

The determinant magnitude would have to equal 3⁸³² exactly. Dividing the surviving weights by three gives the same target dot product as the earlier 831 witness. The difference between the two digit vectors must then be an integer combination of the fixed rows. The exact geometry of those rows supplies the lower distance bound. The small amount of contribution the digits can afford to lose gives the upper bound. [Pages 6–8](ceiling.pdf#page=6) prove these bounds. [Page 9](ceiling.pdf#page=9) covers smaller minors and panels of arbitrary size.

## Reproduce from this folder

Use Python 3.10 or later with assertions enabled, Bash and GNU core utilities. The main calculation uses only the Python standard library. It takes a few seconds.

~~~sh
sha256sum -c SHA256SUMS
bash replay.sh --quick
bash replay.sh
~~~

The quick run repeats all proof checks. The full run also rebuilds the offline explorer and compares its bytes. When the GS60 folder is alongside this one, the replay compares both inputs, the construction and the initial certificate with GS60.

| Files | Purpose |
|---|---|
| [Plan](plan.md) · [Checksums](plan.sha256) | Local record without an independent timestamp. The plan proposed the seven-bit comparison. The two distances and the all-ranks extension came later. |
| [Permutation and digits](inputs/witness.json) · [Cofactors](inputs/cofactors.txt) | The two unchanged GS60 inputs. These specify the fixed geometry and the 831 witness. |
| [Construction](design.py) · [Initial check](certificate.py) | Rebuild the original matrix, prove its cofactor scale and check the earlier bounds. |
| [Enumeration](corners.py) | Normalize each seven-bit row by complementing all its bits when needed. Repeated normalized rows have insufficient weight. Compute both signed maxima for the remaining cases in integers. |
| [Distance and lower ranks](bounds.py) | Check the 396-row sign geometry, the upper bound, the rational approximation and its residual. Use the smaller minors for deficient rank. |
| [Second route](audit.py) · [Results](data/audit.txt) | Rebuild the original array, enumerate 23,751 sets of four nonzero residuals up to sign, and solve for the centre directly over the rationals. |
| [Generator](build.py) · [Template](viewer.in) · [Browser test](browser.cjs) | Run `python3 build.py` for the [explorer](explore.html). Browser tests use Playwright Core and Chrome. The 25 slider positions were calculated in integers with outward rounding. The paper uses 5,500. |

## Formal and other checks

The optional second route uses python-flint 0.9.0. With that package installed, run `python3 audit.py` and compare with [data/audit.txt](data/audit.txt). Both routes were developed in the same study. Numerical exploration informed the choice of centre. The proof comparisons are exact.

[Six Lean declarations](lean/Separation.lean) verify the determinant interval, the coordinate and summed upper bounds, the norm inequality, the weighted lower estimate and the final contradiction. See the [dependency audit](lean/checks.txt). The integer basis reduction, matrix construction and enumeration are separate mathematical and computational arguments. Independent human review remains open.

With Elan installed, run the following in the lean folder. The first setup needs network access. An existing Lake project using the pinned Mathlib can also be supplied by absolute path to `bash check.sh`.

~~~sh
lake update
lake exe cache get
bash check.sh .
~~~

Run pdfLaTeX twice on [ceiling.tex](ceiling.tex) to rebuild the paper. Open the HTML from the extracted archive to use the PDF links offline.
