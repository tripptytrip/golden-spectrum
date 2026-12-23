# GS75 · How few answers fix a plane?

[15-page paper](minimum.pdf) · [Download the interactive experiment](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.20.0/explore.html) · [Counts](data/counts.txt) · [Lower-bound verification](data/verify.txt) · [Adaptive strategy audit](data/audit.txt)

**Twenty individual successes determine every line of the thirteen-point plane.** The twenty entries below come from the first [GS74 grid](https://github.com/tripptytrip/golden-spectrum/blob/v0.19.0/gs74/README.md). Leave the other 124 visible cells unknown. Test numbers only tell us which observations belong together. Each test stands for a different line.

| Test | Keep these successes | Forced line |
|---|---|---|
| 3 | B D I | B D I J |
| 4 | C D E | C D E F |
| 7 | B K L | B C K L |
| 8 | F H K | F H J K |
| 11 | E G J L | E G J L |
| 12 | A B F G | A B F G |

Try the first row. The line through B, D and I has to meet E G J L. Adding E would repeat the pair D E on test 4. Adding G would repeat B G on test 12. Adding L would repeat B L on test 7. **Only J remains.** The [rest of the pencil-and-paper proof](minimum.pdf#page=3) recovers all thirteen lines, including the absent line A E I K.

Remove B on test 7 and [two different planes](minimum.pdf#page=9) fit. Remove B on test 3 instead and twelve fit. The [global lower bound](minimum.pdf#page=7) covers every possible set of nineteen positions, including mixtures of successes and failures. It is a computer-assisted proof for review.

## What is being counted?

The reader gets twelve distinguishable point labels and twelve distinct test labels from a projective plane of order three. There is one missing point M and one missing test. Both incidence choices for the missing pair are allowed. The labels on the two sides can be independently shuffled. We want the thirteen lines as sets of named points. This also determines every collinearity on the visible points. Unused test names, a matching between axes and the original recurrence parameters are outside the target.

| Observation rule | Individual answers | Reason |
|---|---:|---|
| Select evidence after knowing the table | **20** | [A certificate works for every labelling](minimum.pdf#page=3). Blank cells carry no information. |
| Ask in any adaptive order | **30 to 54** | [The exact worst-case minimum is open here](minimum.pdf#page=12). |
| Finish each test before starting another | **54** | [Optimal worst case](minimum.pdf#page=10). The exported reader takes 49 on the example. |
| Fix every question in advance | **96** | [Eight complete tests work](minimum.pdf#page=6). Fewer positions can hide a swap with M. |
| Guarantee recovery however the cells were erased | **140** | Any four erasures are safe. Five particular erasures suffice to hide a change. |

With the complete recurrence rosters known, even two successes in one test already force field size three and quotient dimension three. [Pages 13–14](minimum.pdf#page=13) use GS74 and rule out the binary alternative. A sample drawn from an unknown larger roster lacks this promise. The counts apply to the incidence experiment after merging patterns. They exclude the cost of finding the distinct classes.

## What extends beyond this plane?

Two different projective planes of order q on the same points must differ in **at least 2q lines**. For q at least three, equality comes only from exchanging two points. [The argument](minimum.pdf#page=5) counts old lines meeting one new line other than once. With a point and a line deleted, the minimum fixed sample in this model is (q² + q)(q² − q + 2) cells. The distance between observations from different point geometries is at least 2q − 1, with equality possible.

The six-whole-line minimum and its 1,170 defining sets are established results of the design literature. See [Greenhill and Street, Theorem 4.1](https://web.maths.unsw.edu.au/~csg/papers/SmallDefiningSets.pdf#page=8). Among the twelve available tests, 630 of 924 six-test choices work. Of 792 seven-test choices, 36 fail. Every eight-test choice works. [Héger and Takáts](https://arxiv.org/abs/1207.5469) provide background on separation in incidence graphs. We make no claim of priority for the results in this note.

## Reproduce

Use Linux, Bash, GNU core utilities, gzip, Python 3.10 or later with its standard library and a C++20 compiler such as g++. Keep assertions enabled. In this folder run

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
~~~

Quick mode checks the supplied proof, repeats the counts, reconstructs the adaptive decisions and checks the viewer. Full mode also regenerates the proof stream using the witness finder and repeats minimisation without grouping possible lines or informative questions within a test. Both runs compare against the stored records. The [local plan](plan.md) predates the new searches. Its checksum has no external timestamp. The adaptive study, the intersection bound and the particular certificates were developed during exploration.

| Files | Purpose |
|---|---|
| [plane.py](plane.py), [certify.py](certify.py) | Numbering, independent pair cover, all whole-test subsets and [twenty removal experiments](data/drops.json). |
| [symmetry.py](symmetry.py), [orbits](data/orbits.txt) | Check the 5,616 collineations used and cover every distinguished set of light rows. |
| [verify.cpp](verify.cpp), [tree](data/tree.txt.gz), [rivals](data/rivals.txt.gz) | Check the exclusion proof without calling [search.cpp](search.cpp). |
| [serial.py](serial.py), [short](data/serial.txt) and [expanded](data/serial-all.txt) | The same 46 state costs from 24,567 and 443,213 candidate pools. Both versions identify equivalent states at column boundaries. |
| [audit.py](audit.py), [decisions](data/policy.json), [hard case](data/hard.json) | Check every exported decision and reconstruct an input attaining depth 54. The last label in the hard case is the omitted test. |
| [models.py](models.py), [results](data/models.txt) | Check both omission types from polynomial recurrences. Check the intersection count in orders two, three and five. |

### How to read the exclusion proof

[Pages 7 and 8](minimum.pdf#page=7) reduce the problem to three profiles of marked rows. The input order is the orbit file, then profile order 0, 1, 2 whenever applicable, then the acyclic starts generated in the verifier. The proof stream gives a row letter followed by a reference for each as yet uncovered mask in increasing bit order. A positive integer names a one-based entry in the library. Zero is followed immediately by a subtree. Each library word has thirteen point images and thirteen test images with A first. A reference must prove that all unassigned rows can be left entirely unchanged as well as respecting every specified cell. The reader reconstructs the alternative table and tests that the unordered line system actually differs.

The finder uses small column permutations, cycle tests and matching as shortcuts. Its two final explicit candidate pairs were found by filling lines and mapping a frame. Every candidate is checked under the same rule. The [3,225,121 references](data/verify.txt) use 21,995 distinct permutation pairs. Multiple permutations can describe the same geometry.

## Proof checks and limits

[Five local Lean lemmas](lean/Minimum.lean) cover the profile arithmetic, two secants, the line count, the fixed-sample arithmetic and the adaptive depth inequality. The [audit](lean/checks.txt) checks their dependencies. The geometric steps, program correctness and search are outside this formalisation. These are AI-assisted working results awaiting independent review.

For a separate Lean check use the pinned toolchain in [lean](lean/lean-toolchain) and a matching mathlib environment. Run from this study folder.

~~~sh
(cd lean && lake update && lake exe cache get)
bash lean/check.sh
~~~

To rebuild the offline viewer run `python3 build.py data explore.html`. The optional `node browser.cjs /path/to/playwright-core` uses Chrome, with `CHROME` available to set its path. The [browser record](data/browser.txt) checks the twenty omissions, whole-test controls, the original, the worst case and 500 seeded shuffles at each width. Compile [minimum.tex](minimum.tex) twice with pdfLaTeX to rebuild the paper.
