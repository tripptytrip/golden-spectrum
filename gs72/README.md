# GS72 · When do three hits force a fourth?

[14-page paper](native.pdf) · [Download the interactive demonstration](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.17.0/explore.html) · [Lean proof of the rank drop](lean/Native.lean) · [Results](data/check.txt)

**The plastic recurrence at prime 211 predicts the fourth position exactly and still gets the full tick wrong.** At the predicted tick the recurrence gives 118. The actual zero comes three ticks later.

| Reading | Origin | Side A | Side B | Prediction | Measured |
|---|---:|---:|---:|---:|---:|
| Position | 27 | 30 | 18 | 21 | 21 |
| Full tick | 83 | 90 | 55 | 62 | 65 |

The full tick is three times the position plus the sequence label. Add the side readings, subtract the origin and wrap around the period. [Page 8](native.pdf#page=8) describes this example and a contrasting tribonacci example.

## Which recurrences have the rule?

The state is an element of the polynomial algebra of the recurrence over a prime field. A time step multiplies the state by a fixed unit. An ordinary output is linear in the state, such as a coefficient or the ordinary trace. The settings in a square multiply, so the product of two opposite settings equals the product of the other two. This assumption fixes the meaning of a square.

Form a Hankel matrix from consecutive scalar terms, placing term i + j in cell (i,j). For a recurrence of degree d use the first 2d − 1 terms, starting at zero. Let r be the rank. This measures the effective order, which can be lower than d. Use the ordinary one-step sequence for this measurement even when testing a longer stride.

Fix one invertible state with output zero. Use the other invertible zero states to index the rows and columns of a second matrix. Each entry is the actual scalar output at the predicted fourth tick. [Theorem 1](native.pdf#page=3) gives its rank as **r − 2**.

* At rank two every triple of hits forces the fourth hit.
* At rank three, an exact square requires one side to return to the same hit up to scale in the effective algebra. In an irreducible cubic this connects to [planar Singer difference sets](https://page.mi.fu-berlin.de/szabo/PDF/singer.pdf).
* Above rank two there is always some failure when every invertible start is allowed. At rank one no invertible start hits. A zero output functional is excluded.

The result concerns exact zeros. Uniqueness in a period, the geometry on a subset of settings, and whether the coarser positions identify the full ticks are separate questions. The nonlinear cubic determinant used in [GS71](../gs71/README.md) falls outside the linear output condition on cubic states.

## The return of exact timing

[Theorem 2](native.pdf#page=10) asks for a multiplicative coset of settings with at least two distinct time orbits, exactly one hit per projective period, a period divisible by three and agreement on every square of the coset. The minimum degree is **six for an irreducible recurrence** and **four if splitting is allowed**. Irreducibility refers to the field of measurement.

We chose an irreducible polynomial, a prime and a family of starts to exhibit the minimum. The output is the ordinary trace. At prime 269 there are 13 distinct cycles with 21 rotations each. Each of the 273 starts has a unique hit. All 74,529 checks at a fixed origin agree. Of the 72,631 projective origins in the specified three-dimensional subspace, 44,616 work. These give 3,432 different catalogues. See [the explicit example](native.pdf#page=12) and [the count](data/catalogue.txt).

The construction also works at every prime congruent to 269 modulo 273. [Dirichlet’s theorem](https://math.mit.edu/classes/18.785/2021fa/LectureNotes18.pdf) supplies infinitely many such primes. **The recurrence can vary with the prime.** Whether suitable clocks occur for infinitely many primes with a single prescribed recurrence is open here.

## Experiments and evidence

* [The initial plan](plan.md) precedes the GS72 tables. The GS71 example at prime 223 was already known. [The extension](extension.md) records the broader sample after every eligible cubic face in the first test came from that prime. The records have local checksums and no external timestamp.
* [The census](data/sweep.txt) includes 20,596 translated output tables and 11,520,436 actual entries over primes 2, 3, 5 and 7. It includes all feedback coefficients in the listed degrees with nonzero constant term, plus every projectively distinct nonzero linear output that vanishes on 1. Translating a unit hit to 1 accounts for all normalisations. Exactly 880 tables give universal closure.
* [Initial face counts](data/face-summary.txt) and [additional completely split cubic primes](data/extra/face-summary.txt) use the 256 starts in each of the first four GS71 systems. The [unchanged definitions](gs71_model.py) give the generators and masks. Of 391 eligible cubic faces, 16 closed exactly and every one of those had a repeated projective hit on a side. Of the 375 failures, rounding hid 13. These counts include shared settings and selected primes.
* [One sequence per order](data/single.txt) starts with zeros and one final 1. Add the first two terms of the current window modulo three and advance by one. The whole period up to scale has 4, 13, 40, 121 and 364 terms for orders two through six. At order seven the polynomial splits and 41 of the 364 candidate zeros become unavailable. [Page 13](native.pdf#page=13) accounts for the observed 323.
* The six-term example and the one-sequence tests are exploratory. The minimum theorem needs the closure of the full multiplicative coset. The count of starting directions refers to a specified subspace. There is no claim about greedy digit expansions or priority.

## Reproduce the study

Run from this directory on Linux with Bash, GNU core utilities and Python 3.10 or newer. Full replay adds g++ with C++20. Python uses only the standard library. Keep assertions enabled.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
~~~

Quick mode checks the recorded census, independently walks the example squares, reruns the single-series tests, repeats the degree-six and split examples, counts the origins again and rebuilds the HTML. Full mode also enumerates the census, reruns both face samples and checks every face table using a separate scalar recurrence walk.

| Files | How to read them |
|---|---|
| [sweep.cpp](sweep.cpp), [sweep.txt](data/sweep.txt) | Grouped by prime, degree, Hankel rank, span of the original unit hits, measured rank of the fourth outputs and universal closure. The remaining fields count tables, rows, cells, nonzero cells and discrepancies in the full-rank cubic check. |
| [faces.py](faces.py), [first sample](data/faces.txt), [extension](data/extra/faces.txt) | Each line records the observation and period T, counts of grid settings by hit multiplicity and counts of eligible faces. “Collapsed” means that a side repeats the anchor hit up to scale. “Open” counts the rest. “Hidden” means the full prediction fails and the rounded test passes. “Distinct” requires four different projective hits. |
| [audit.py](audit.py), [output](data/audit.txt) | Generates ordinary scalar terms independently from the same starting elements. Consecutive scalar windows identify projective hits. The [initial examples](data/examples.json) and [additional examples](data/extra/examples.json) include mask IDs, ordered hits, positions and normalised state coordinates. |
| [catalogue.py](catalogue.py), [cycles.txt](data/cycles.txt) | Each line is one of the 13 trace sequences before rotation. The script supplies six initial terms to the scalar recurrence, checks two periods per rotation, and counts all possible origins inside the subspace. |
| [single.py](single.py), [single.txt](data/single.txt) | Projective periods and zero counts through degree 13. The square matrix is measured directly through degree seven. A dash indicates an unmeasured quantity. |
| [build.py](build.py), [viewer.in](viewer.in) | Rebuild [explore.html](explore.html) for offline use. Optional [browser.cjs](browser.cjs) accepts a Playwright Core path and an optional existing screenshot directory. It exercises the controls at three widths using Chrome. |

## Proof checks and limits

[Native.lean](lean/Native.lean) proves the general rank drop for a symmetric form, applies it to a product pairing and checks a change of representatives. The [audit](lean/checks.txt) reports the axioms. The unit-spanning lemma, subfield argument, minimum degree and computations are outside the formal proof. Run `bash lean/check.sh /path/to/project` with the pinned mathlib environment, or run `lake update`, `lake exe cache get` and `bash check.sh .` in the lean directory.

Compile [native.tex](native.tex) twice with pdfLaTeX. The paper is an AI-assisted research draft for independent review.
