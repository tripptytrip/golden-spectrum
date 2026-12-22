# GS58 · Why one pattern stands out

[12-page paper](frequency.pdf) · [Offline explorer](explore.html) · [Original plan](plan.md) · [Summary](data/summary.txt) · [GS57](https://github.com/tripptytrip/golden-spectrum/blob/v0.2.0/gs57/maximum.pdf)

Rowan · 22 December 2026 · AI-assisted working paper for independent review.

**Prime 919 and prime 13,339 make the same four choices and differ on the fifth. That fifth answer tells us whether the other eleven groups must all be reached or all be missed.** The calculation only needs the cyclic test in GS57. Its five-neighbour implication has a separate Lean proof.

## Try the two primes

Take the second catalogue and centre 14. Each group contains three recurrence sources named 0, 1 and 2. A prime selects a source if it divides any term. We use exactly one answer at each of the five neighbours. The last neighbour reverses the chosen representative, so subtract its answer.

| Prime | Group 15 | Group 12 | Group 10 | Group 6 | Group 1 | Remainder modulo 3 | Groups reached |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 919 | 2 | 2 | 1 | 0 | 0 | 2 | 5 |
| 13,339 | 2 | 2 | 1 | 0 | 2 | 0 | 16 |

The [direct check](example.py) walks each of the 48 recurrences until its initial pair returns up to simultaneous sign. The periods used are 17 and 741 steps. The examples were selected after the scan. [Results](data/example.txt)

With h blocks and one answer in each neighbouring group, there is a divisor t of h − 2. The reached groups are exactly those at a number of flips congruent to 1 modulo t. At h = 5 this leaves two possibilities. At h = 11 it gives **11, 341 or 1,024 groups**. See page 3 for the proof and constructions.

## What explains the preferred word?

* Erase multiplicities and keep the complete family of possible sets. A symmetry moves any full pattern to any other. No preferred word can be identified from that incidence alone.
* Keep repetitions of just the prime responses reaching four sources. For a sufficiently large cutoff, the most frequent third of the anonymous rows identifies exactly the original all-zero word. This remains possible after deleting every full response. See page 10.
* For a panel of groups, count primes giving one answer in each, regardless of their other answers. The relative weights follow from the powers of three in the Smith normal form of the sign matrix. When the rational and ternary ranks coincide at r, the all-zero assignment is 9 × 3ʳ times as frequent in the limit as any particular allowed alternative. The factor nine comes from the arithmetic of the testing primes. The number of alternatives comes from the geometry.
* When the ranks differ, further frequency levels appear. Page 8 proves the converse. The exact positive probabilities and their multiplicities determine all the exponents of three, including the zeros, even without the assignment labels. A finite noisy sample need not distinguish these levels.

The smallest rank loss occurs at five groups. We classified all 4,368 such panels in the folded five-cube. Exactly 16 lose rank, the neighbourhoods of its 16 vertices. In each neighbourhood, 81 of 243 assignments extend to full words. The other 162 force exactly five hits. [Elimination results](data/summary.txt)

## Observations through 250 million

Two catalogues have five factors. The other two use six and seven, with all factors after the first four tied into one block. Counts refer to the resulting 16 groups. The factor lists are disjoint. Testing primes can recur across catalogues. The [local plan](plan.md) and [fingerprint](plan.sha256) have no external timestamp.

| Catalogue | Full primes | Five-only cases | Cases per million eligible prime–centre pairs | Distinct five-only assignments observed out of 2,592 |
|---|---:|---:|---:|---:|
| A | 1,483,936 | 2,243 | 94.46 | 1,490 |
| B | 1,483,463 | 2,135 | 89.94 | 1,423 |
| C | 1,484,691 | 2,060 | 86.71 | 1,439 |
| D | 1,484,634 | 2,236 | 94.12 | 1,505 |

Each full prime covers 16 neighbourhoods. A prime stopping at the five neighbours covers one. A general five-set can have a different shape and is excluded from this statistic. The pooled result was **8,674 of 94,996,258 eligible cases**, or **91.31 per million**, compared with the limiting prediction of **2 / 21,863**, or **91.48 per million**. The stopping cases involve 7,340 distinct prime values. No intermediate case occurred.

To compare nonzero extendable assignments with nonextendable ones, remove all pairs giving zero on the five neighbours. This includes some nonzero full words. We corrected that distinction during analysis. The ratio per assignment was 2,190.50 against the predicted 2,187. The raw counts and predictions were unchanged.

The four-hit test used anonymised row IDs with neither the primes nor the groups exposed to the ranking rule. One vote per prime succeeded at all twelve checkpoints. One vote per distinct set succeeded at 10 million in each catalogue and failed in all four at 250 million. The latter outcome at a finite bound was not required by the proof. [All gaps](data/blind.csv)

## Reproduce

From this directory use Linux, Bash, Python 3.10 or later, GNU core utilities and, for the fresh scan, g++ with C++20 support. No Python packages are needed.

~~~sh
sha256sum -c SHA256SUMS
bash replay.sh --quick
bash replay.sh
python3 build.py
~~~

The quick run uses existing prime observations and includes the geometry check, the worked examples, enumeration modulo 3 and 9 and exact inversion on 3,003 synthetic Smith lists. The full run regenerates the sieve and observations in a temporary directory and repeats the recurrence checks. It uses roughly 300 MB. The last command rebuilds the viewer and tests all 15,552 five-answer settings in the four projections. Run pdfLaTeX twice on [frequency.tex](frequency.tex) to rebuild the paper.

| Files | What they contain |
|---|---|
| [Forward scan](scan.cpp) · [Arithmetic header](inputs/columns.hpp) | The GS57 multiplicative test with new catalogues and sign blocks. Whole-triple and empty responses cannot qualify for any of these tests. |
| [Factor lists](data/factors.txt) · [Patterns](data/patterns.txt) | Book, 16-character vector in group order, first witness, counts at 10, 50 and 250 million. A dash means no answer. Digits 0, 1 and 2 are members. |
| [Five-only records](data/five.txt) · [Statistics](data/neighbours.csv) | Each stopping event by book, prime, centre and vector. The summary counts full responses once per prime, and local zeros once per prime–centre pair. |
| [Analysis](analyse.py) · [Fixed panels](data/panels.csv) · [Blind recovery](data/blind.csv) | Exact elimination, coverage, oriented sums, measured gaps and all cutoffs. |
| [Witness list generator](witnesses.py) · [Starts](starts.py) · [Checker](check.cpp) · [Report](data/direct.txt) | One witness per distinct active vector plus every stopping event. After removing overlap, 69,524 catalogue–prime pairs gave 3,337,152 verified answers. Both routes use the recurrence model. |
| [Probability calculation](law.py) · [Exact output](data/law.txt) | Rational weights, inverse reconstruction and modular enumeration. |

## Scope and formal checks

The finite five-neighbour proof and rank classification do not require any prime density hypothesis. The distribution, positive-density and eventual recovery arguments rely on [GS57’s analytic input](https://github.com/tripptytrip/golden-spectrum/blob/v0.2.0/gs57/audit/README.md) and its finite Kummer calculation. With the analytic input withheld, the frequency conclusions have the same explicit condition as GS57. The numerical experiments cannot prove a limiting law.

With Elan installed, run the following inside the lean directory. Initial setup needs network access. Alternatively pass the absolute path of an existing Lake project built with the pinned Mathlib to `bash check.sh`.

~~~sh
lake update
lake exe cache get
bash check.sh .
~~~

[Five Lean declarations](lean/Neighbours.lean) and the [axiom audit](lean/checks.txt) cover the integer congruence proof, including the possible distances for five blocks. The remaining proofs are written mathematics.
