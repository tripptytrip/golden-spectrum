# GS17 · Where the Geometry Atlas reappears

21 December 2026 · [Full illustrated paper](geometry.pdf) · [GS16 proof](../gs16/optimal.pdf) · [Line comparison](correspondence.csv) · [Pairings](matchings.csv) · [Checks](checks.txt) · [Interactive comparison](geometry-match.html)

**The nine-point configuration in the proof is exactly the affine plane of order three recorded at Geometry Atlas Stop 5.** Changing the point numbers from 0–8 to 1–9 makes every line coincide. The successful eighteen-prime list has its own geometry. One prime, **372,121**, selects between the two tetrahedra inscribed in the Atlas cube.

The two findings play different roles. The plane occurs in the argument excluding a hypothetical list of seventeen tests. The solids describe actual answers in the [eighteen-prime catalogue](../gs16/words.csv). All comparisons below are for the GS16 setup of 1,536 reflection pairs arranged into 512 triples. The tests ask whether a prime divides any term of a sequence.

## The same nine points

[GS16, page 6](../gs16/optimal.pdf#page=6) considers a possible list with nine unit tests and eight common tests. In a cell with four triples, all four have identical common answers. Each triple partitions the nine unit positions into three sets of three, one set for each of its three members. Every two sets from different partitions intersect once. This is the most a single cell could hold.

[Atlas Stop 5](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/docs/stop-05-report.md) recorded the incidence data for $AG(2,3)$ on the grid $0,1,2$ in each direction. For row $x$, column $y$, the Atlas index is $3x+y$. The number in the GS16 diagram is $3x+y+1$.

| Direction in GS16 | Atlas blocks | Positions in GS16, grouped by line |
|---|---|---|
| Rows | 9, 10, 11 | 123 · 456 · 789 |
| Columns | 0, 1, 2 | 147 · 258 · 369 |
| Diagonals with constant $y-x$ modulo 3 | 3, 4, 5 | 159 · 267 · 348 |
| Diagonals with constant $x+y$ modulo 3 | 6, 7, 8 | 168 · 249 · 357 |

Each digit is a position. For example, Atlas block 4 is the line through points 1, 5 and 6. Adding one gives positions 2, 6 and 7 in the proof, including the wrap across the grid boundary. Every pair of points occurs together exactly once.

### Could a different geometry have passed the same test?

We checked both directions independently.

1. Using only the GS16 distance condition, form all 280 partitions of the nine positions into three unlabelled triples. Two partitions are compatible if every pair of their blocks differs in four positions. Every partition has 36 compatible partners and occurs in 12 groups of four mutually compatible partitions. Each group is counted four times, giving $280\cdot12/4=840$ labelled systems.
2. Apply all $9!=362,880$ permutations of the nine points to the stored Atlas lines. The **set of twelve-line systems** equals the first set exactly. Each system occurs 432 times, agreeing with the Atlas symmetry count from [Stop 5](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/docs/stop-05-report.md) and [Stop 6](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/docs/stop-06-report.md). The 12 completions reported by GS16 held the first partition fixed.

There is a third check against [Stop 58](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/docs/stop-58-report.md). The third point on the line through distinct points $P,Q$ is $-P-Q$, evaluated coordinate by coordinate modulo 3. The formula also returns $P$ when $P=Q$. For all 840 systems the resulting table has each point exactly once per row and column, agreeing with the Atlas count of Steiner quasigroups.

## What the actual eighteen tests do

The [prime list](../gs16/primes.csv) has twelve common tests and six unit tests. The latter occupy positions 12, 13, 14, 15, 16 and 18. The six positions are vertices. Join two when some fingerprint answers yes to both. Each fingerprint has exactly two positive unit answers.

**Octahedron.** Every possible edge occurs except the pairs $A=(12,13)$, $B=(14,15)$ and $C=(16,18)$. These are opposite vertices. The remaining twelve edges form the Atlas octahedron, each used by 128 fingerprints. In order, the six positions map to Atlas vertices 0, 5, 1, 4, 2 and 3. [All twelve edge correspondences](unit-edges.csv)

**Cube.** Each triple uses three disjoint edges covering all six positions. Such a pairing must use one edge between each pair of groups $AB, AC, BC$. Number the members of each opposite pair 0 and 1. Every pairing has the form

$$
 \{A_a B_b,\ A_{1-a} C_c,\ B_{1-b} C_{1-c}\},\qquad a,b,c\in\{0,1\}.
$$

Two distinct pairings share an edge exactly when their three-bit labels differ in one bit. The eight pairings are therefore the eight corners of a cube. All eight occur, each in 64 triples. The twelve adjacencies match the [Atlas edge data](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/data/shapes/README.md) using corner number $4a+2b+c$. This correspondence uses disjoint-edge pairings of the octahedron. A face of the octahedron has three edges that meet, so the correspondence differs from ordinary face duality.

**Two tetrahedra.** [The Atlas shape study](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/docs/shapes/relations-report.md) found two tetrahedra in the cube. Their vertex sets are the corners of even and odd bit parity. The two sets here are $\{0,3,5,6\}$ and $\{1,2,4,7\}$. Position 17, the test for **372,121**, is zero on the first and one on the second. This is an identity on the whole catalogue. With $s_i=1$ for a conjugated generator and 0 otherwise, in GS16 generator order,

$$
 a=1\oplus s_1\oplus s_7,\quad b=s_6\oplus s_7,\quad
 c=1\oplus s_7,\qquad a\oplus b\oplus c=s_1\oplus s_6\oplus s_7 .
$$

The last expression is exactly the common answer at position 17. The [verifier](compare.py) checks the four equalities on all 512 sign patterns. This role depends on the chosen prime list and catalogue.

### A geometric explanation of distance four

The twelve common answers identify the triple. Their minimum pairwise distance is two. All 3,840 pairs at that distance map to distinct corners within one tetrahedron. Each of the twelve tetrahedron edges occurs 320 times. The [fifteen possible changes](changes.csv) to the common positions each change exactly two cube bits.

Different corners of one tetrahedron share no octahedron edge. Thus each comparison across two such triples has at least two further disagreements in the unit positions. Within a triple, disjoint edges already differ in four positions. The remaining distinct triples differ in at least four common positions. This recovers the separation guarantee from the shapes.

| Source of distance four | Count of unordered pairs |
|---|---:|
| Two members of the same triple | 1,536 |
| Two different common answers and two different unit answers | 23,040 |
| Four different common answers and identical unit answers | 29,184 |
| **Total** | **53,760** |

For two triples, the number of identical, intersecting and disjoint edge pairs is respectively $(3,0,6)$, $(1,4,4)$ or $(0,6,3)$ when the cube distance is 0, 1 or at least 2. These contribute 0, 2 or 4 unit differences. The [joint counts](separation.csv) reconstruct the full [distance histogram](../gs16/distances.csv), verified against all 1,178,880 comparisons.

A further check uses the [Atlas 16-cell](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/data/shapes/README.md). At fixed position 17, positions 1–4, 5–8 and 9–11 each have fixed parity, respectively $1-s,s,1-s$ where $s$ is the answer at 17. All $8\cdot8\cdot4=256$ combinations occur. In each four-position group, every word except itself and its opposite is two steps away. That is the vertex graph of a 16-cell. The last group gives a tetrahedron. Joining common strings at distance two thus yields two copies of the Cartesian product of the two 16-cell graphs and the tetrahedron graph.

## A closed formula for the distances

[Page 7 of the paper](geometry.pdf#page=7) derives the complete distance polynomial from the three parity groups and the cube. Its inputs are the geometry and the number of triples. [The expansion](enumerator.py) predicts the six nonzero counts before comparing them to the measured histogram. The same script checks every common mask and unit formula in the paper against the 27,648 occurrence bits.

## Reproduce and inspect

Run `bash replay.sh` from gs17 with Python 3.10 or later. It uses the [Atlas extract](atlas.json) and the neighboring GS16 files. Add `--atlas` to compare the JSON extract to the original Parquet and JSON tables. Set `ATLAS_DIR` to the [pinned Geometry Atlas checkout](https://github.com/PolyLabs-research/geometry-atlas/tree/2527e45f6f7f4eac2a9931bae88a82455dd4fda0) and `ATLAS_PYTHON` to a Python interpreter with PyArrow. Add `--witness` to reconstruct every prime occurrence from the GS16 arithmetic. Use `--paper` to typeset the [paper](note/geometry.tex) with pdfLaTeX and Python Cairo. All three options were run here. The Atlas checkout remained read-only. Run `python3 -B browser_test.py` with Python Playwright and Chromium to compare all the diagram options to the CSV tables at four screen widths. [Full replay record](replay.txt)

The source project requests the citation Michael Kerr and Claude, [Wythoffian polytopes and the second eigenspace of their edge graphs](https://github.com/PolyLabs-research/geometry-atlas/blob/2527e45f6f7f4eac2a9931bae88a82455dd4fda0/docs/symmetry/note/wythoff-theta2.pdf), 2026, note-v1.0. The comparisons here use the accompanying datasets.

Geometry Atlas data © 2026 PolyLabs Research, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The local extract selects relevant records and converts them to JSON. It includes source file hashes. The checkout used was revision `2527e45f6f7f4eac2a9931bae88a82455dd4fda0`. The [extraction script](extract.py) reads data from Stops 5, 6, 58 and the shape study. The Atlas tables predate this comparison. The links to GS16 were checked retrospectively.
