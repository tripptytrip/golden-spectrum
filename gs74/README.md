# GS74 · Can we recover the geometry?

[16-page paper](geometry.pdf) · [Download the interactive plane](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.19.0/explore.html) · [Hidden-coordinate comparisons](data/results.txt) · [Four local Lean results](lean/Incidence.lean)

**A and E never succeed together on any recorded test. Yet we can tell that A, E, I and K are on the same line.** The line itself was absent. So was a point.

| Recorded test | Successful points | Recorded test | Successful points |
|---|---|---|---|
| 1 | B E H | 7 | B C K L |
| 2 | D G K | 8 | F H J K |
| 3 | B D I J | 9 | F I L |
| 4 | C D E F | 10 | A C J |
| 5 | A D H L | 11 | E G J L |
| 6 | C G H I | 12 | A B F G |

The original grid has an all-success row and column for zero, set aside here. Its longest chain of strict cuts has length three, so we are in a projective plane. [At most two points can be missing](geometry.pdf#page=3) in this model. Twelve visible points therefore require a plane of thirteen. Every point belongs to four lines and every line contains four points.

Four rows lack one success. They give the missing line **A E I K**. Four columns lack one success. They locate the missing point **M on lines 1, 2, 9 and 10**. M misses the new line. In [one coordinate system](geometry.pdf#page=14) that line is the equation “second coordinate equals third coordinate” and M is (1, 0, 1).

## The general reconstruction

[Theorem 1](geometry.pdf#page=2) uses the same complete experiment as GS73. Start with an invertible state X giving zero in a linear recurrence over a finite field with an invertible time step. Try every pair of invertible zero states Y and Z. Mark success when the output on Y times Z divided by X is exactly zero in the recurrence algebra. Include repeated choices. Independently shuffle the axes and merge repeated patterns. The decoder receives the arrangement of successes and failures alone.

Let k be the maximum number of strict cuts by success sets. [GS73](https://github.com/tripptytrip/golden-spectrum/blob/v0.18.0/gs73/binary.pdf) gives effective order k + 2. The projective dimension is k − 1.

| Quantity | What is determined |
|---|---|
| Field size | [For k at least two](geometry.pdf#page=8), even if some directions are missing |
| Coordinates | [For k at least three](geometry.pdf#page=9), up to a common field automorphism and a change of basis, with the dual change on the other side |
| Projective incidence | All points, hyperplanes, lines, planes and higher subspaces in the quotient, including placements of observed labels and missing directions |
| Symmetric pairing | [With the row-to-column correspondence](geometry.pdf#page=11), up to overall nonzero scale in the chosen coordinates |

Two-coordinate tests distinguish ratios. Three coordinates force multiplication of ratios. A single equation with three coefficients equal to one tests addition. [Page 13](geometry.pdf#page=13) explains how to read the two operations directly. The full-space background is the [fundamental theorem of projective geometry](https://euclides.ugent.be/fgaf/resources2019/notes/FGaF-complete-lecture-notes.pdf#page=52). The issue addressed here is rigidity on the potentially incomplete point and hyperplane sets supplied by invertible recurrence hits.

## What remains ambiguous?

* With the matching removed, two [order-six recurrences over the binary field](geometry.pdf#page=11) have the same incidence grid up to independent permutations. In one all 15 nonzero directions succeed against themselves. In the other only seven do.
* Four selected points can span the entire space, have their matching supplied and still hide whether three are collinear. [Page 12](geometry.pdf#page=12) gives both sets of points in the same recurrence over the same field. Try moving D in the viewer.
* For a projective line, incidence alone can fail to determine coordinates. The field size conclusion survives. The arithmetic of the quotient does not select the original time generator or a preferred basis.

## Checks

* The [inherited patterns](data/bits.txt) are byte copies from GS73. The reader identified the field in all 14,756 eligible cases of 20,596 and reconstructed coordinates in all 1,022 cases with k at least three. These last cases are binary.
* [Fifteen new coordinate tests](data/results.txt) span fields of sizes 2, 3, 4, 5, 7 and 9. One common semilinear transformation per grid carries the inferred points, equations and absent directions into the original ones. Together they contain 754 observed and 95 missing points. All 31,307 pairs of observed points give the correct visible line membership. The simple rule using just shared successes fails for 135 pairs. Two additional grids test the field size on a projective line.
* [Directly recovered field operations](data/operations.jsonl) on grids 9–11 pass the field law checks. In the order-nine case the recovered characteristic is three. Names in these tables are arbitrary. For example, the label 2 need not represent 1 + 1.
* [Plane repairs](data/repair.txt) cover 268,474 cases, every independent deletion of zero, one or two points and equally many lines in the four standard planes of orders 2 through 5. Some damage exceeds what arises naturally.
* [The extra degree-five check](data/stress.txt) enumerates every effective order-five instance at field sizes two and three and every possible polynomial type allowing omissions at size four. With the anchor normalised to 1 and outputs taken up to scale, all 5,294 grids pass. In 314 of them some directions are missing.
* The [plan](plan.md) records the initial question and prior knowledge. The checksum has no external timestamp. Specific examples were selected and explored during development. These counts give reproducibility checks without estimating population frequencies.

## Reproduce

Use Bash, GNU core utilities and Python 3.10 or later with the standard library. Keep assertions enabled. Run in this directory.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
~~~

Quick mode decodes every stored grid in a process without the answer key, compares results, reconstructs the operations, checks the matched forms and partial samples, repairs planes through order four and rebuilds the viewer. Full replay adds generation of the new grids, all deletions in the plane over the five-element field and the independent enumeration of actual unit hits in the degree-five check. The earlier GS73 census has its own generator.

| Files | Role |
|---|---|
| [recover.py](recover.py), [fields.py](fields.py) | Read one table per line, rows separated by spaces. Zero means success. The general proof is for finite fields. The numerical implementation supports prime fields and explicit fields of sizes four and nine. Searching for axes and field names can be expensive. |
| [generate.py](generate.py), [grids.txt](data/grids.txt), [truth.jsonl](data/truth.jsonl) | Each hidden record has field size, quotient dimension, monic polynomial and output coefficients in increasing powers, pairing matrix, points, dual points, correspondence and omitted directions. |
| [check.py](check.py), [predictions](data/predicted.jsonl), [census key](data/key.txt) | Infer k and field size first. For k at least three, the inferred coordinates identify projective points up to scale. The checker compares both sides, including holes, with one transformation. Census key fields are prime, degree, effective order and original side length. |
| [operations.py](operations.py) | Derive addition and multiplication from the three-axis incidence tests on grids over fields of size at least five with k at least three. No field arithmetic tables enter this calculation. |
| [paired.py](paired.py), [form checks](data/paired.txt) | Supply the hidden matching after inference and solve linear conditions for a symmetric form. Test the two different kinds of ambiguity. |
| [repair.py](repair.py), [stress.py](stress.py) | Restore damaged planes using only incidence counts. The second program enumerates actual projective unit hits before quotienting. |
| [build.py](build.py), [viewer.in](viewer.in) | Generate the [offline example](explore.html) from the first anonymous grid. The figure uses an affine chart and four points at infinity. Optional [browser.cjs](browser.cjs) accepts a Playwright Core path and an existing screenshot directory. It checks all 78 pairs at three widths. |

## Proof checks and limits

[Incidence.lean](lean/Incidence.lean) verifies four local algebraic implications. [The audit](lean/checks.txt) reports their axioms. The existence of suitable axes, global rigidity, field recognition, geometric repair and computational checks remain outside this formalisation. Use `bash lean/check.sh /path/to/project` with the pinned mathlib environment, or run `lake update`, `lake exe cache get` and `bash check.sh .` in the lean directory.

Compile [geometry.tex](geometry.tex) twice with pdfLaTeX. This is an AI-assisted working paper for independent review. It makes no claim of priority.
