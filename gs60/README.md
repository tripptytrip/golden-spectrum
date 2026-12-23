# GS60 · Four rows and a power of three

[Read the 13-page paper](concentration.pdf) · [Open the offline explorer](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.5.0/explore.html) · [Download the study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.5.0/gs60.zip)

**The same 402 testing primes used in GS59 recover a depth of 831.** The catalogue has 401 switches. The largest testing prime is 449,299. There are 397 digits in 3⁸³¹. That power belongs to a single Smith entry of the recovered sign matrix.

A group consists of three recurrence sequences. A testing prime chooses a member when it divides a term of that sequence. We keep together the choices made by each prime and scramble the member names at each group. The old decoder sees an array of ternary answers, the reference indices and which groups form each panel. We give it neither the primes nor the switch settings. [Page 8](concentration.pdf#page=8) explains the rank and reference assumptions.

| Panel | Positive Smith exponents at three | Depth |
|---|---|---:|
| [GS59 construction](https://github.com/tripptytrip/golden-spectrum/blob/v0.4.0/gs59/depth.pdf#page=13) | 512 | 512 |
| Two separate blocks | 234, 318 | 318 |
| One sign changed to join them | 552 | 552 |
| Four final rows | 831 | **831** |

The middle two panels differ in just one group and have equal absolute determinant. The last panel uses a new construction. The [smaller replay](onepanel.py) discards both comparisons. Its 402 rows and 1,201 columns still suffice. Of these columns, the 800 references and one target are shared with the GS59 extended table. The other 400 target columns are new measurements.

## What is proved?

* [Pages 2–6](concentration.pdf#page=2) give a binary square of order 400 with absolute determinant 3⁸³¹ and rank 399 modulo three. A simple border turns it into the 401-switch panel with absolute determinant 2⁴⁰⁰ × 3⁸³¹. The matrix certificate checks an integer null vector, its primitive scale and a dot product.
* [Page 7](concentration.pdf#page=7) proves optimality at 831 among nonsingular completions with the first 396 rows and seven lower columns fixed. The remaining 1,572 bits are free. Letting all four lower rows vary leaves 832 as the only possible improvement for this upper section. [Eighteen absolute weight patterns](data/proof.txt) pass necessary conditions. None has been shown to attain 832 here.
* [Pages 9–10](concentration.pdf#page=9) explain **2³⁹⁹ distinct panels on labelled groups** with identical Smith entries. Two anchor rows add to twice one coordinate. Subtracting that sum from any subset of the other 399 rows changes just one switch in each chosen group. We observed both choices for every pair and proved that every mixture works. The construction makes no assertion that these are inequivalent under all symmetries.
* At the original panel, every one of the [160,400 changes outside that switch](data/neighbours.txt) leaves depth at most 15. Three attain 15. In the special column 399 changes preserve 831 and two give duplicate groups. These are changes in the design. An erroneous answer from a measuring instrument would be a different experiment.
* [Page 11](concentration.pdf#page=11) gives **831 ≤ D(400) ≤ 838** and **831 ≤ D(401) ≤ 841**. The former follows by deleting an anchor and a coordinate from the sign matrix. Only the 401-switch catalogue was used in the prime experiment. At depth 841 all pairs would have to differ in at least 34 switches even after sign reversal.
* [Page 12](concentration.pdf#page=12) derives a sharper asymptotic estimate from [Jitendra Prajapati, Theorem 5.2](https://arxiv.org/pdf/2612.28495#page=10). His preprint inspired the cofactor and rounding approach. The finite certificate stands independently of that theorem. We have not audited the whole preprint or established priority.

## Reproduce from this folder

On Linux use Bash, GNU core utilities and Python 3.10 or newer with assertions enabled. Python uses the standard library. The full run took about 75 seconds on our machine and used about 200 MiB of memory.

~~~sh
sha256sum -c SHA256SUMS
python3 certificate.py
python3 recover.py data/observations.json result.json
python3 -c "import json; print([[x for x in s if x] for s in json.load(open('result.json'))['spectra']])"
bash replay.sh --quick
bash replay.sh
~~~

The decoder command needs only [recover.py](recover.py) and [the anonymous table](data/observations.json). It returns the full Smith exponents including zeros. In file order the positive parts are **[831], [234, 318], [552]**. The quick replay also regenerates the two observation tables from the saved prime coefficients, checks the signs and recomputes the entire single-change map. The full run walks the recurrence independently for all groups and repeats the one-panel decoding. When the GS59 folder is beside this one, [compare.py](compare.py) checks reuse of the prime list, decoder and observation columns.

| Material | What to inspect |
|---|---|
| [Local plan](plan.md) · [Checksums](plan.sha256) | The two-block comparison was planned. The 831 witness, single-panel replay, family, changes and distance bounds were exploratory. The plan has no independent timestamp. |
| [Design](design.py) · [Witness](inputs/witness.json) · [Cofactors](inputs/cofactors.txt) · [Certificate](certificate.py) | The permutation and 397 digits determine the matrix. The 397 signed integers accelerate the proof. Verification uses exact arithmetic. The discovery search is described on page 13 and need not be repeated. |
| [Prime coefficients](inputs/primes401.txt) · [Observation generator](observe.py) · [Scoring](score.py) | The first line lists the catalogue factors. Each further line gives the prime, its eligible index and its ternary coefficient word. [Scoring](data/results.txt) checks all signs up to orientation and permutation. |
| [Two endpoints](data/family.json) · [Pair recovery](family.py) · [Results](data/family.txt) | The second table contains 800 references and 800 target groups. Its two endpoints share the anchors. The masked signs identify 399 pairs along a single axis. |
| [Main recurrence walk](data/direct.txt) · [Family walk](data/family-direct.txt) | The tables overlap. Their union contains 2,001 groups. The unique checks total 2,001 × 402 × 3 = **2,413,206**. |
| [Single-change algorithm](neighbours.py) · [Saved map](data/neighbours.hex) | Each of 401 lines covers columns 1 through 400. Each byte stores the two exponents as hexadecimal digits, smaller first. Column 0 follows from the anchor identity. |
| [Viewer template](viewer.in) · [Generator](build.py) · [Browser test](browser.cjs) | Run `python3 build.py` to regenerate the self-contained [explorer](explore.html). The optional browser test uses Playwright Core and Chrome. Extract the ZIP to keep the PDF links working offline. |

## Formal and other checks

[Five Lean declarations](lean/Completion.lean) verify the majority rule, the odd multiplier bound, the carry equations and two dot product bounds. [The audit](lean/checks.txt) lists their axiom dependencies. The proof as a whole uses written arguments and finite computations. The decoder, observation generation and scoring are internal checks. Independent review remains open.

With Elan installed, run the following inside the lean folder. Initial setup downloads the pinned Mathlib. An existing Lake project using that version may be supplied by absolute path to `bash check.sh`.

~~~sh
lake update
lake exe cache get
bash check.sh .
~~~

For the paper, run pdfLaTeX twice on [concentration.tex](concentration.tex).
