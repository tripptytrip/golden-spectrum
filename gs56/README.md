# GS56 · Local-to-Global Rigidity of Ternary Equations on Folded Cubes

[Golden Spectrum](../README.md) · AI-assisted working paper · 22 December 2026 · [Open the interactive study](explore.html) · [Read the 19-page working paper](local.pdf) · [Find a witness](data/rectangle.csv) · [View the prediction record](before-later.md)

A prime accepts a source when it divides some term of the recurrence with multiplier 18. GS55 recovered the possible one-third responses using tests with only four positives each. Here we ask how much of that geometry follows just from the consistency of those local relationships.

**The ordinary cubes leave room for many different answers.** An additional test on diagonal rectangles selects exactly the one-third family of the GS35 arithmetic model. The proof assumes a folded cube and, for the additional test, the correct rectangle supports. The recovery of that graph from incomplete observations is a separate finite result.

## How the tree enters

There are three possible members at each group. On a square, any three corners must determine the fourth. On each three-dimensional cube, choosing any corner and its three neighbours freely must give consistent answers on all six faces.

For a folded cube with d ≥ 5 named directions, up to changing the member names separately at every group, these systems correspond exactly to trees with d named edges and one of the two vertex colours marked. If k vertices are marked, there are 3ᵏ full patterns. The tree arises because, on the ordinary cube, the allowed sign functions give d + 1 binary words with exactly one pair differing in each direction. Join those pairs. No cycle can use a direction just once.

At seven factors [the enumeration](data/trees.json) gives 65,536 systems. A path gives 81 full patterns. A star gives either 3 or 2,187. Only the star with the leaves marked achieves the maximum. A pair of groups is tied when one answer always determines the other. A group belongs to a class of 2^(d−k) tied groups including itself. Some examples hide the first ties at the greatest possible distance.

The stronger test compares all ways to read rectangles inside eight groups obtained by dividing the switches into four nonempty blocks and flipping whole blocks. A path would allow all 81 assignments on a diagonal that can hold only 27. This forces the star. Reading the same rectangle from two different lifts forces the negative return sign. See pages 9–10 for the argument and [the finite checks](data/diagonals.json) for all four-block partitions through seven factors. Page 11 explains what can change when the graph itself is unknown.

## A test with fresh catalogues

We used the first five, six and seven factors from 191, 199, 211, 229, 239, 241, 251. Each panel contains all distinct sets of exactly four positive sources through its bound. Reconstruction used anonymous row sets. It saw neither primes nor catalogue positions. No one-third patterns were used for fitting.

| Factors | Four-sets through 100 million | Through 300 million | Predicted full patterns | Seen above 300 million through 350 million | Prime occurrences in later sample |
|---|---:|---:|---:|---:|---:|
| 5 | 3,138 | 5,070 | 243 | 243 | 277,111 |
| 6 | 5,419 | 10,095 | 729 | 729 | 276,408 |
| 7 | 5,921 | 13,853 | 2,187 | 2,187 | 276,155 |

The two cutoffs gave identical predictions in each catalogue. Every distinct later pattern was predicted and every predicted pattern appeared. The original method for finding triples stalled in three of the six fits. We then used frequency to propose one representative of each group and certified the proposal by pair co-occurrences. The fallback and the subsequent all-cube analysis were exploratory.

At seven factors with the smaller panel, only 68 of 336 squares had a unique law in isolation. Starting again with just the recovered graph, the triples and anonymous observations, [two rounds of consistency checks](data/rounds.json) gave 68 → 292 → 336 fixed squares. The loop sign was negative. The initial intermediate estimate of 16 applied to [the stricter common-edge-sign test](data/coherent.json). Using every compatible cube, the product of remaining list sizes after one pass was 3,606,947,894,919,168. These products bound the number of joint choices from above. Both calculations gave the same single system after two passes.

[The plan](plan.md) and [the freeze](before-later.md) have local checksums. The catalogues overlap, the samples are nested, and generation shares the GS35 forward model. A separate recurrence calculation checked 4,373,808 source answers, covering one prime per distinct retained pattern. This checks the witnesses. Completeness of the interval scans relies on the forward computation. Independent replication remains open. We predict which patterns are possible, leaving the choice made by a specific prime unresolved.

## One missing pattern found

On the five-factor rectangle with group addresses 0, 1, 6, 7, prime 450,811 gives members 2, 0, 2, 0. The early sample supplied 26 of the 27 allowed assignments. We [recorded the missing case](rectangle.md) as 2, 0, 1, 2 and then found it at **425,821,969**. Its one-based source IDs are 3, 4, 20, 24. We iterated all 48 recurrences for each of the 27 witnesses until their initial pairs returned. The [periods and first zero indices](data/rectangle.csv) use zero-based term numbers. This separate follow-up checks one rectangle. Existence of witnesses for every abstract pattern in arbitrary catalogues would require additional arithmetic input.

## How to reproduce

Use Python 3.10 or later with the standard library, Bash, GNU coreutils and a C++20 compiler named g++. The full run took about 29 seconds here and needs roughly 0.5 GB available for the largest sieve. Commands run inside the extracted gs56 directory.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
python3 build.py
~~~

The quick run starts from the supplied panels, regenerates the six fits, scores the frozen predictions and runs the mathematical checks. The full run regenerates the prime panels, checks the source terms, searches for the extra witness and walks all 27 periods as well. Temporary results are compared with the saved files. The last command rebuilds the offline viewer with its fonts embedded. Optional display checks use Node, Playwright Core and Chrome via `node browser.cjs`. The paper builds with two runs of `pdflatex local.tex`.

| Files | Purpose |
|---|---|
| [scan.cpp](scan.cpp), [prepare.py](prepare.py) | Prime observations, deduplication and anonymous row shuffles |
| [recover.py](recover.py), [basics.py](basics.py), [fitted summary](fitted/summary.json) | Anonymous reconstruction, including failures of the first method |
| [score.py](score.py), [validation](data/validation.json) | Later responses, recovered graph and checks against the hidden key |
| [starts.py](starts.py), [check.cpp](check.cpp), [direct counts](data/direct.txt) | Independent recurrence initialisation and witness checks |
| [cubes.py](cubes.py), [theory.py](theory.py), [trees.py](trees.py) | Two cube counts, consistency passes, graph variants, sharp distance and tree census |
| [shapes.py](shapes.py), [diagonals.py](diagonals.py), [counts](data/shapes.csv) | All four-answer supports in the cyclic model and the eight-group test |
| [extra.cpp](extra.cpp), [rectangle.py](rectangle.py), [walk.cpp](walk.cpp) | Separate follow-up and direct verification by iterating the recurrence |

The tree here records allowed sign functions. A connection to the earlier trees in the determinant problem remains unproved. A useful next question is how few observed diagonal relations suffice to force the star and its marking when most rectangles are missing.
