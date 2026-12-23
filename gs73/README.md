# GS73 · Can yes and no reveal dimension?

[14-page paper](binary.pdf) · [Download the offline experiment](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.18.0/explore.html) · [Census results](data/score.txt) · [Lean proof of the lower bound](lean/Staircase.lean)

**Yes, for a complete grid of invertible hits.** Erase the prime, every term, all timing information and the names of both axes. Even repeated rows and columns can go. Each cell records whether three hits correctly predicted a fourth zero. Keep the arrangement of those answers.

| Row | A | B | C | D |
|---|---|---|---|---|
| 1 | Yes | Yes | Yes | Yes |
| 2 | No | Yes | No | No |
| 3 | Yes | Yes | No | No |
| 4 | No | Yes | No | Yes |

Start with all columns. Choose row 3 and keep A and B. Choose row 2 and keep B. That is two cuts. A first cut always leaves at most two columns here, and B can never be removed. So two is the longest chain. Add two to recover **effective order four**. Starting with row 2 would give only one cut. This example is record 2,201 of the [erased tables](data/bits.txt).

## What is guaranteed?

[Theorem 1](binary.pdf#page=2) applies to a linear recurrence over a finite field with invertible time step and a nonzero linear output. Settings multiply in its polynomial algebra. Fix an invertible zero state X. For every pair Y, Z of invertible zero states, including repeats, ask whether the output on Y times Z divided by X is zero. Rounded hits do not suffice.

The longest chain of strict cuts has length exactly two less than the effective order. This order is the rank of the Hankel matrix of ordinary terms and can be smaller than the supplied recurrence degree. One dimension disappears when we require a zero. A second disappears because adding a multiple of the normalised anchor changes none of the answers. Every strict cut needs an independent direction. [Pages 4–9](binary.pdf#page=4) prove that the allowed states always supply enough of them, even when some directions cannot occur.

The triangular lower bound for a zero pattern is established mathematics. See Johnson and Link, [The extent to which triangular sub-patterns explain minimum rank](https://doi.org/10.1016/j.dam.2007.08.040). The question addressed here is its sharpness for these recurrence tables. If all directions occur and the cut count is at least two, [page 6](binary.pdf#page=6) also recovers the field size. That extra assumption matters.

## Why one sequence can be different

The following two sequences repeat forever modulo seven. They have the same zero pattern in every period and agree on every binary fourth-hit test along their trajectories.

| Effective order | One period | Zero times mod 8 |
|---|---|---|
| 4 | 0 1 2 1 0 0 5 0 | 0, 4, 5, 7 |
| 5 | 0 1 1 1 0 0 4 0 | 0, 4, 5, 7 |

Even the observed hits span the respective hit hyperplanes. [The two determinants](binary.pdf#page=11) reveal what was erased. Insert m − 1 zeros after every term to get orders **4m and 5m** with the same mask and least period 8m. [Theorem 2](binary.pdf#page=12) proves this for every positive m. A partial table gives a lower bound. Waiting longer may never settle the order.

In contrast, [the ternary family](binary.pdf#page=13) with d − 1 initial zeros and then a 1 attains the bound in every degree. The order-twelve trajectory visits just 2,243 out of 88,573 possible hit lines. Ten strict cuts suffice. The [single-sequence tests](data/orbits.txt) cover orders two through thirteen. At thirteen the reader uses a shifted binary mask in place of a square with over 70 billion cells.

## Census with the answer key withheld

The [plan](plan.md) was recorded locally before the new binary tests. The GS72 counts and table sizes were already known. The checksum has no external timestamp. [The generator](sweep.cpp) rebuilds those numerical tables. It includes every monic polynomial with nonzero constant term in degrees 2–6 at prime 2, 2–4 at primes 3 and 5, and 2–3 at prime 7. Outputs run through all projectively distinct nonzero forms vanishing at the normalised anchor.

[Preparation](prepare.py) reduces 11,520,436 cells to 860,140 bits by keeping zero status, dropping duplicates and shuffling. A separate process [reads](reader.py) just this file and commits its estimates to a local output file before [scoring](score.py). Many inputs have equivalent patterns.

| Method | Correct orders out of 20,596 |
|---|---:|
| Longest strict chain plus two | 20,596 |
| Smallest positive loss, first row in a tie, plus two | 20,596 |
| Strict cuts in supplied order plus two | 20,534 |
| Rank of the bit matrix over the two-element field plus two | 7,030 |

In 3,376 cases the effective order fell below the supplied degree. In 232 cases the grid lacked some projective directions. Exact search uses memoisation over subsets and can be expensive. The success of the smallest-loss heuristic is empirical.

## Reproduce

Run in this directory with Bash, GNU core utilities and Python 3.10 or newer using the standard library. Full replay also needs g++ with C++20. Keep assertions enabled.

~~~sh
sha256sum --check --quiet SHA256SUMS
python3 reader.py data/bits.txt /tmp/gs73-predictions.txt
python3 score.py /tmp/gs73-predictions.txt
bash replay.sh --quick
bash replay.sh
~~~

Quick replay reruns the binary decoder, checks every saved witness, compares the printed list with its data file, checks the trajectories and rebuilds [explore.html](explore.html). Full replay also regenerates the census, all permutations and both lists of binary certificates.

| File | Contents |
|---|---|
| [bits.txt](data/bits.txt) | Each line is one table of space-separated rows. Zero is success and one is failure. |
| [read.txt](data/read.txt) | Three estimates in order of exact chain, smallest loss and bit rank, each with the two added back. Then zero-based row and column indices in pairs. Each chosen column fails on its paired row and succeeds on every earlier chosen row. |
| [key.txt](data/key.txt), [sweep.txt](data/sweep.txt) | Prime, degree, effective order and original side length per table. The grouped counts use the GS72 format. |
| [small.py](small.py), [small.txt](data/small.txt) | The 26 binary cases on [page 9](binary.pdf#page=9) in local bases. Each pair is a hexadecimal row and column. The 104 pairs give 350 prescribed entries. |
| [binary.py](binary.py), [binary.txt](data/binary.txt), [audit.py](audit.py) | Longer check retaining all simple cubic factors. The first four numbers give coefficient masks for the scalar field, the quadratic and the two cubic fields in increasing polynomial encoding. Zero omits a field. The fifth is the free block size. Remaining pairs are indices in lexicographic order among admitted words. The separate verifier uses polynomial convolution and long division. [Audit](data/audit.txt) |
| [orbits.py](orbits.py), [single.py](single.py) | Ternary words, cut certificates, the two order-four and order-five cycles and seven stretch factors. |
| [build.py](build.py), [viewer.in](viewer.in) | The HTML runs offline. Optional [browser.cjs](browser.cjs) accepts a Playwright Core path and an existing screenshot directory for testing Chrome at three widths. |

## Proof checks and limits

[Staircase.lean](lean/Staircase.lean) proves independence from a triangular pattern of evaluations and the associated dimension bound over a field. [The audit](lean/checks.txt) records the axioms. The recurrence reduction, the converse, the finite lists and the orbit examples are outside this formalisation. Use `bash lean/check.sh /path/to/project` with the pinned mathlib environment, or run `lake update`, `lake exe cache get` and `bash check.sh .` in the lean directory.

Compile [binary.tex](binary.tex) twice with pdfLaTeX. This is an AI-assisted working paper for independent review. The full-coverage hypothesis refers to how the states were selected. The answers alone cannot certify that coverage.
