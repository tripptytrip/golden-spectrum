# GS16 · Why eighteen prime tests are optimal

21 December 2026 · [Eight-page proof](optimal.pdf) · [Eighteen primes](primes.csv) · [Try the decoder](../gs15/repair.html) · [Lean checks](lean/Bounds.lean)

**Seventeen fixed prime tests cannot guarantee recovery of one wrong answer alongside one missing answer. Eighteen suffice.** The lower bound allows every prime and permits replacing all the tests of GS15. The argument uses no prime-density estimates or GRH.

The source is one of 1,536 reflection pairs at labels $b^3,4b^3$, where $b=11\cdot19\cdot29\cdot31\cdot41\cdot59\cdot61\cdot71\cdot79\cdot89$. Each answer records whether that prime ever divides a term of the sequence $u_{n+2}=18u_{n+1}-u_n$. The chosen tests are fixed in advance. The location of a missing answer is known. The location of the error is unknown.

## What changed

GS15 established that the specific 16-test list needed two more primes to reach distance four. The new lower bound covers **every list of seventeen**. It works even if we allow arbitrary binary tests satisfying the same restriction on triples.

| Guarantee for this catalogue | Minimum fixed prime tests |
|---|---:|
| Identify the pair with clean answers | 11 |
| Recover one missing answer | 13 |
| Correct one wrong answer, or recover two missing | 16 |
| Correct one wrong answer and one missing, or recover three missing | **18** |

The last row also guarantees rejection of exactly two wrong answers when all positions are present and the decoder accepts only matches within one flip. The fingerprints identify the reflection pair. They do not determine which reflected sequence was used. This proof leaves adaptive testing and separate check bits for recorded data outside its scope.

## The proof in outline

Two distinct fingerprints must differ in at least four positions. Otherwise one erased position can leave the two sources close enough to produce a common observation after at most one error each. Four differences also suffice.

The catalogue consists of 512 triples. [Page 2](optimal.pdf#page=2) derives the restriction on each prime. A common column gives the same answer to all three members of each triple. A unit column gives at most one yes in each triple. That distinction limits how much separation a prime can provide.

Let $t$ be the number of unit columns in a proposed length-17 list. The proof combines two counts. First, remove a position to leave disjoint sets of single-error records and count them by how many marked answers are positive. Second, group triples by their common answers. Nearby groups have to leave space for one another.

| Unit columns | Reason for failure |
|---|---|
| [0–5](optimal.pdf#page=3) | Three pairs within a triple need 12 disagreements. At most ten are available. |
| [6](optimal.pdf#page=3) | 16,896 records compete for 15,360 places. |
| [7](optimal.pdf#page=4) | The ten-dimensional cube needs 5,120 neighbor incidences. At most 4,864 fit. |
| [8](optimal.pdf#page=5) | Filling one weight layer forces 2,304 records into another layer of capacity 2,048. |
| [9](optimal.pdf#page=6) | Counting point pairs bounds neighboring groups. The resulting weighted count must be at least 45,664 and at most 44,544. |
| [10–17](optimal.pdf#page=3) | Marking any ten unit positions forces a weighted count of at least 15,360 with capacity 14,272. |

The nine-column case has a useful geometric picture. Four triples in the same group partition nine positions like the rows, columns and two directions of diagonals on a three-by-three grid with wraparound. Every pair of positions is used together exactly once. That forces any occupied neighbor to have a member with no yes answers on its unit columns. The proof uses only the pair count. It needs no classification of grids.

[GS17](../gs17/README.md) checks all twelve lines against the Geometry Atlas and identifies the two tetrahedra in the successful eighteen-prime design.

## Evidence and reproducibility

- [witness.py](witness.py) starts with ten generators and 18 primes, verifies the supplied square roots and exact orders, and derives every occurrence bit from the arithmetic. All [1,536 words](words.csv) agree with GS15. Of the [1,178,880 distances](distances.csv), the minimum is four, attained 53,760 times. Read the answer strings as text to preserve leading zeros.
- [bounds.py](bounds.py) checks the [24 shapes](layers.csv), the [possible neighboring triples](adjacency.csv) and the local restrictions used in the proof. It fixes one representative per shape by permuting the positions. The [check record](bounds.txt) includes all 12 compatible sets of four partitions after fixing the first partition.
- [Bounds.lean](lean/Bounds.lean) checks 19 lemmas about the integer inequalities, including the final contradictions. [The audit](lean/checks.txt) lists their dependencies. The [paper](optimal.pdf) supplies the number theory and the derivation of the counting hypotheses. These steps and the upper-bound computation are outside Lean.

For the default replay use Bash and Python 3.10 or later. Run from the gs16 folder. The script regenerates the data in a temporary directory and compares them with the included files.

~~~sh
bash replay.sh
bash replay.sh --project --paper --lean
~~~

The optional project check compares against the included GS15 catalogue and both starts of each reflection pair. The paper check uses pdfLaTeX and pdftotext to rebuild the [TeX source](note/optimal.tex) and compare the printed tables with the calculations. The Lean check uses Lean 4.35.0 and its standard library. Any combination of these flags works.

[Full replay record](replay.txt) · [GS15 decoding experiment](../gs15/README.md) · [GS14 clean identification](../gs14/README.md)
