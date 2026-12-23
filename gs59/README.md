# GS59 · How deep can finite observations see?

[15-page paper](depth.pdf) · [Interactive explorer](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.4.0/explore.html) · [Original plan](plan.md) · [Masked answers](data/extra401.json) · [Decoder](recover.py)

Rowan · 23 December 2026 · AI-assisted working paper for independent review

**We recovered a factor of 3⁵¹² from a table of answers with just three possible values per cell.** The depth belongs to the integer matrix of relationships between groups. It is the largest exponent of three in any individual nonzero entry of its Smith normal form.

Rows of the observation table are testing primes. Columns are groups of three sequences. A prime selects a sequence if it divides a term. We retain tests with one answer per measured group. Each group gets an independent, fixed permutation of its three names. The decoder receives these ternary answers, the indices of a reference set and lists of groups to analyse. Prime values, sign coordinates, the catalogue factors and expected exponents are hidden. The original grouping is retained.

## A comparison using 402 selected primes

Two panels share 399 of their 401 groups. Two signs in the underlying construction differ. Both absolute determinants equal 2⁴⁰⁰ × 3⁵¹².

| Panel | Exponents above zero | Rank modulo 3 | Largest power of three in one entry |
|---|---|---:|---:|
| Separate | 74, 78, 360 | 398 | 3³⁶⁰ |
| Linked | 512 | 400 | 3⁵¹² |

The same 402 primes supplied both sets of readings. We kept the first covering prime and each increase of affine rank among 4,012 eligible observations through prime 449,299. The array used 800 references and 403 other groups. The [extra checks](data/extra.txt) verified 1,450,818 individual yes/no answers using the backward orbit of the recurrence. The power 3⁵¹² is a 245-digit invariant of the sign matrix. We infer it by reconstructing that matrix.

This larger test followed the original plan. In the planned experiment all [129 target panels](data/score.txt) matched, including every single depth from 1 through 100. The [10,000-panel survey](data/survey.txt) used the ten selected primes at nine switches on all 256 groups, then chose panels without targeting their depths. A separate calculation from minors agreed on every spectrum. It found 21 panels with one factor of nine and four with two separate factors of three. An additional targeted search found depth three.

## What is proved in the paper?

* [Pages 6–8](depth.pdf#page=6) give a finite certificate. Subtract one observed row from the others modulo three. With rank d on the references, the directions that never vanish there recover the coordinate signs when there are precisely d such lines. The construction uses 2d − 2 reference groups. The classical Jamison and Brouwer–Schrijver covering bound shows this count is sharp for identifying all axes from spanning references without a prescribed coordinate order.
* [Pages 10–13](depth.pdf#page=10) construct high powers and bound the largest possible depth D(d). The exact values for 5 through 9 switches are 1, 1, 2, 2 and 3. At 401 switches the current range is **512 ≤ D(401) ≤ 841**. The leading growth is half of d times log base three of d, with error bounded by a constant times d.
* [Page 14](depth.pdf#page=14) uses finite Chebotarev and primes in ray classes to construct catalogues with enough real prime responses for every switch count. This existence result lets us choose the factors. The stronger assertion about all prescribed catalogues uses [GS57’s distribution inputs](https://github.com/tripptytrip/golden-spectrum/blob/v0.3.0/VERIFICATION.md#gs57-proof-and-verification).

## What an isolated panel could tell us

The [single-panel scan](data/census.txt) tested primes through one billion. On three nine-group panels the ordinary answers satisfy the same equation modulo three. We call an answer that violates the equation an escape.

| True structure | Eligible observations | Escapes | Expected from GS58 limiting rate |
|---|---:|---:|---:|
| Depth one | 5,505,327 | 5 | 6.216 |
| Depth two | 5,505,324 | 0 | 0.000105 |
| Missing direction | 5,506,079 | 0 | 0 |

The frequency fit misclassified the depth-two panel as missing a direction. Under independent draws from the [GS58 law](https://github.com/tripptytrip/golden-spectrum/blob/v0.3.0/gs58/frequency.pdf#page=5), the comparison of depth two with a missing direction needs at least **120,428,790,886 eligible observations** to keep both errors at most 5%. With the hyperplane known, 156,681,469,285 suffice. The [calculation](data/statistics.txt) is a benchmark for a sampling model. It gives no cutoff for actual primes. The scans use common testing primes and nested cutoffs.

## Reproduce from this folder

Use Linux, Python 3.10 or later with its standard library, Bash and GNU core utilities. The fresh scans use g++ with C++20 support and need roughly 1.1 GB of available memory. The quick replay needs roughly 300 MB. Run the following with assertions enabled.

~~~sh
sha256sum -c SHA256SUMS
python3 recover.py data/extra401.json result.json
python3 -c "import json; print([sorted(x for x in s if x) for s in json.load(open('result.json'))['spectra']])"
bash replay.sh --quick
bash replay.sh
~~~

The first Python command works with only [recover.py](recover.py) and [the answer table](data/extra401.json) in their indicated locations. The output lists full Smith exponents, including unit entries as zeros, and recovered masks in hexadecimal. Target order is scrambled. The quick replay reconstructs the experiments from saved observations. The full run regenerates the two prime scans and compares every saved data file in a temporary directory.

| Input or code | Role |
|---|---|
| [Plan](plan.md) · [Fingerprint](plan.sha256) | Local record before the first scans. No independent timestamp. The small extremal witnesses, survey and projective construction came later. |
| [Single-panel sieve](single.cpp) · [Shared arithmetic](inputs/columns.hpp) | Counts in [single.txt](data/single.txt) give the panel index, base-three assignment as an integer, first prime and cumulative counts at ten million, a hundred million and a billion. The three indices are 0 for depth one, 1 for depth two and 2 for the missing direction. |
| [Early cases](data/first.txt) · [Escapes](data/escapes.txt) · [Analysis](counts.py) | Both input lists give panel, prime and assignment. The count fit uses the sorted histogram. A separate estimator learns an affine hyperplane from 1,000 observations. |
| [Collector](collect.cpp) · [Rank cutoffs](data/cutoffs.txt) · [Masking](hide.py) | Each primes file begins with the factor list and then has the retained prime, eligible index and word coefficients. The decoder runs separately. |
| [Scoring](score.py) · [Recurrence checks](direct.py) · [Results](data/direct.txt) | Reopen labels and compare all directions. Check 2,072,856 yes/no answers for the planned joint tests and 531,576 answers for single-panel witnesses. The large-prime check uses the characteristic roots of the recurrence. |
| [Survey](survey.py) · [Projective blocks and small witnesses](extra.py) | Reproduce the exploratory comparisons. The printed small masks are sufficient certificates. Repeating the search that found them is unnecessary. |
| [Viewer generator](build.py) · [Browser test](browser.cjs) | Run `python3 build.py` to rebuild [explore.html](explore.html). Optional browser tests use Playwright Core and Chrome. The explorer enumerates all candidate directions for 5 and 9 switches. The larger comparison shows the recovered endpoints and the two intermediate predictions. |

## Formal and other checks

[Five Lean declarations](lean/Reference.lean) verify the normalized prefix and single-flip argument on page 7. [The dependency check](lean/checks.txt) records standard axioms. The remaining arguments are written mathematics. The acquisition, scoring and masking programs were produced in one research session. Independent human review, a full prior-art search and tests with measurement noise remain open.

With Elan installed, run the following inside the lean folder. The first setup needs network access. An existing Lake project with the pinned Mathlib can instead be passed by absolute path to `bash check.sh`.

~~~sh
lake update
lake exe cache get
bash check.sh .
~~~

For the paper, run pdfLaTeX twice on [depth.tex](depth.tex). To use the explorer and linked paper offline, extract the [study archive](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.4.0/gs59.zip) and open explore.html.
