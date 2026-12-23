# GS67 · What a prime sees at the missing corner

[13-page paper](visible.pdf) · [Download the interactive explanation](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.12.0/explore.html) · [Download this study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.12.0/gs67.zip)

Three primes agree on exactly **43 of 128 groups**. On every remaining group the three give different answers. A fourth prime reaches precisely the 43 groups of agreement. It chooses the same member as the first three in 16 of those groups and a different member in 27.

| Prime | Panel answers | Weighted sum modulo 3 | Groups reached |
|---:|:---:|---:|---:|
| 15,139 | 20011210 | 0 | 128 |
| 412,219 | 20011210 | 0 | 128 |
| 562,519 | 20011210 | 0 | 128 |
| 114,484,429 | 01020122 | 1 | 43 |

A group holds three sequences. A prime chooses a member if it divides a term. Each sequence obeys the recurrence in the [definition](visible.pdf#page=2). A prime covers a panel if it chooses exactly one member of each indicated group. A full response covers every group.

## Two consequences of one rank loss

Use [the eight rows and orientations](visible.pdf#page=5) of the nearest completion in GS66. Multiply the eight answers by 1 through 8 respectively, add, and take the remainder modulo three.

* A dependence among rows forces the result to vanish for all full primes. The direction lost among columns gives three full extensions for each passing word in the algebraic model. The extensions agree exactly at distances 1, 4 and 7 from group 90.
* [The index-three theorem](visible.pdf#page=4) proves the converse for every covering prime. Passing means full. Failing determines all 43 choices and 85 misses. The argument uses the forward reduction of GS57 and the exact lattice index. It requires no theorem on prime density.
* [Recovery under renaming](visible.pdf#page=6) uses nine spanning full responses. With eight answers from the fourth prime the calculation predicted all 120 withheld answers. This was a retrospective test on selected witnesses.
* [The controls](visible.pdf#page=7) keep the seven balanced columns fixed. Thirteen last columns give the same equation but different agreement counts. Only the original has 43. In the two standard GS65 extensions the fraction stays 43/128 at every size.

## What happens deeper

At index nine the same equation can pass for a partial prime. [Four more primes](visible.pdf#page=9) all give 02012000. One extra question at group 2 identifies the partial response of 117,753,211. It reaches 44 groups and agrees with the three full primes on just 15.

For a cyclic quotient of order 3 to the power a, a passing word allows at most 2a + 1 complete records. When all levels are represented, [the optimal worst case](visible.pdf#page=10) is the ceiling of log₂(a + 1) additional group questions in the finite cyclic model. The tripling construction supplies every level. At depth eleven there are 23 alternatives and four questions suffice. These are possibilities in the model. A claim of prime witnesses for every alternative would also need GS57's separate realisation argument.

On the [255 masked panels](visible.pdf#page=12) of GS66 the length of the unique relation distinguishes a gap of three from rank loss due only to the multiplier. In the latter 40 cases it also gives the step and gap residue. This uses the particular construction. Generic panels need not obey the same length rule.

## Reproduce

Use Bash, GNU core utilities and Python 3.10 or newer on Linux with assertions enabled. Full mode also uses g++ with C++20 support.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --rank
bash replay.sh
~~~

* Quick mode checks the [18 saved recurrence records](data/direct.txt), [eight-switch calculations](data/eight.txt), [level search](data/levels.txt) and rebuilt offline demonstration. The code compares the saved records to the mathematical predictions.
* Rank mode adds the masked experiment without using the reference groups for classification. [The output](data/observed.txt) gives the counts by relation length. Steps and residues are reported only for losses due exclusively to the multiplier.
* Full mode also repeats the [search to 150 million](scan.cpp), regenerates the [selected answers directly](direct.cpp) and checks 1,758,348 recurrence decisions in the 401-switch experiment. The search uses about 150 MB for the sieve. [The scan log](data/scan.txt) contains the first partial control at index two, the 24 distinct partial primes encountered across the seven additional index-nine panels, the index-three witness and totals. The second field on a Nine line is the first matching zero-based panel in the source.
* [Eight Lean declarations](lean/Visible.lean) check the response equation from the subgroup and row hypotheses, the member formula and supporting steps. See the [dependency audit](lean/checks.txt). In the lean directory with Elan installed run `lake update`, `lake exe cache get` and `bash check.sh .`. An absolute path to a Lake project with the pinned Mathlib can replace the dot.
* Run pdfLaTeX twice on [visible.tex](visible.tex) to rebuild the PDF. Open [explore.html](explore.html) locally. With Playwright Core and Chrome, `node browser.cjs` checks both examples at three viewport widths. Set CHROME to choose the browser executable.

## Provenance and scope

The [local study plan](plan.md) predates the search. The prime witnesses, controls, deeper observation theorem and exact relation lengths arose during the study. GS57 supplies the eight-factor catalogue, reflected starts, full representative table and arithmetic routines. GS66 supplies the balanced matrix construction, 401-switch panels, GS62 testing primes and GS59 observation and recovery code. The 401-switch trials reuse these inputs. The four examples at each index were also checked by walking all 384 recurrences independently of the membership calculation.

AI-assisted working paper for independent review. The complete lattice, prime and optimality arguments are written proofs. No claim of priority.
