# GS71 · How much of the clock can we recover?

[12-page paper](universal.pdf) · [Download the interactive example](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.16.0/explore.html) · [Results A](data/results.txt) · [Results B](data/repeat/results.txt) · [Nine-position check](data/probes-report.txt)

**We can erase which sequence the prime chose and still read the missing label.** At prime 150,211 the golden system has a period of 8,345. Its first-hit positions at the origin, step one and step five are 6,429, 545 and 2,041. Subtract five times the second reading from the third, then add four times the first. The result is three below a multiple of 8,345. [The carry table](universal.pdf#page=2) identifies the first two labels as 2 and 0.

## What is universal?

* **A sharp measurement count.** On an affine clock with three subdivisions and known period at least seven, exactly **2r + 1** fixed positions suffice in dimension r. Measure the origin, each unit direction and five steps along each direction. Whenever the label varies this gives the entire ordered clock. If the label is constant, all coarse positions still follow. The common label remains ambiguous. [Page 3](universal.pdf#page=3) proves that no smaller fixed design works for every affine clock on the integer lattice.
* **An arithmetic condition.** [Pages 4–6](universal.pdf#page=4) derive the affine rule for seven integer recurrence systems. The ratio of two evaluations is common to all the settings of a clock. A false fixed equation has bounded timing error at only finitely many eligible primes. The proof leaves the supply of eligible primes separate.
* **An empirical test with hidden coordinates.** Every pair of systems using their first qualifying clocks recovered the same 1,518 equations among 64 points, then the same 1,476 after a move. This succeeded for all 21 pairs in each sample. The equations themselves recover point 3 and identify its displacement as the step from 50 to 32. [Page 9](universal.pdf#page=9) gives the construction. The nine-position theorem assumes we already have the coordinate system.
* **A change of scale.** For the tribonacci constant τ, set θ = τ² − τ. Then θ³ = 2τ. Changing the advancing base to θ triples the period. Its position minus one, reduced modulo the new period, contains both the old position and the old label. [Page 11](universal.pdf#page=11) proves this and explains the delayed first eligible prime.

The original BP11 exploration of greedy digit expansions suggested the golden and silver ratios, the plastic and tribonacci constants, 2 and 10. We constructed recurrences from these six and 3/2. We used fresh generators even for the golden calculation. The quadratic trace at √2 gives no unique hit. With the ordinary plastic trace a real square misses by six ticks at prime 223. These experiments separate the base from the choice of observation. They leave the digit-expansion question open.

## What was fixed in advance?

1. [Initial plan](plan.md). Sample A takes the first six qualifying primes per system above 60,000, with a period of at least 8,000. All three sequences are tested at 256 grid settings. Six of the seven systems returned only label zero in this sample.
2. [Second plan](repeat.md). Sample B takes the first six above 150,000 with the same period threshold and all three labels present on the grid. These primes are disjoint from A. The predicted moved position was exact 30 times, one tick low four times and one tick high eight times.
3. [Additional measurements](probes.md). After both samples we chose four settings outside the original box. The five anchors and four new readings recovered all 65 positions in each of 84 clocks and all 65 hidden labels in each of the 48 nonconstant cases. The 65 include the five anchors. Independent enumeration on the 64 old points gives the same ambiguity classes.

The plans have local checksums and no external timestamp. These are selected samples. A family and prime together define a clock. There are 70 distinct primes in the 84 records. The four new settings were measured at the same primes. The lower bound is for all affine clocks with measurement locations fixed before seeing the answers. Adaptive sampling, a restricted family of prime clocks, and recovery of an unknown grid are different questions.

## Reproduce the work

Run from this folder on Linux with Bash, GNU core utilities and Python 3.10 or newer. Python uses only the standard library. Full replay also uses g++ with C++20. Keep assertions enabled.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh
~~~

Quick mode rebuilds the position views, checks the saved graph outputs and all distances, reruns the point equations including every mixed pair, derives the frame and predictions, checks the controls and carries, and regenerates the demonstration. Full replay also rescans both prime ranges, runs the independent scalar recurrences, repeats both GS70 graph readers and measures the extra settings. A private temporary directory is removed on exit.

* [model.py](model.py) defines all seven systems, the √2 control, recurrence coefficients, permutations and point coordinates. [observe.cpp](observe.cpp) walks the integer rings forward and tests divisibility. [audit.py](audit.py) forms integer initial values independently and [audit.cpp](audit.cpp) runs scalar recurrences for two complete intervals at each recorded row. The finer tribonacci clock uses the polynomial with roots 64 times the squared conjugate ratios of τ.
* [views.py](views.py) withholds prime values, generator data and member names from [infer.py](infer.py). Grid IDs are permuted separately per system. The two 64-point lists share IDs. The GS70 readers [single.py](single.py), [recover.py](recover.py) and [four.cpp](four.cpp) are unchanged. [frame.py](frame.py) sees only equation sets. The cyclic tie order beginning at 63 was chosen during exploration after the numerical order left six anchors.
* [score.py](score.py) compares against the concealed grid and point coordinates. [counter.py](counter.py) contains the exploratory search for counterexamples. [probes.py](probes.py) measures the four settings, checks the carry rule and compares against the 243 possibilities on the original table.
* [build.py](build.py) bundles data into [explore.html](explore.html). Open the downloaded file in a browser. Optional [browser.cjs](browser.cjs) uses Playwright Core and Chrome to exercise all 84 examples at three screen widths. Pass the package path as its first argument and an optional existing screenshot folder as its second.

## Reading the evidence

The following files are in [data](data) for sample A and [data/repeat](data/repeat) for B. IDs and sequence indices start at zero.

| File | Fields or meaning |
|---|---|
| raw.txt | Family, prime, period, then 321 values of three times the index plus the member. These cover 256 mask rows, 64 point rows and the new point 3. One point coincides with a mask row. |
| selection.txt | Family and cumulative numbers remaining after primality, unit checks, group size, splitting type, period and final eligibility. The group-size filter is applied in B only. |
| audit.txt | Family, prime, period, row count, number of terms checked and counts of the three labels. Includes the finer clock θ. |
| reads.json | Single and joined graphs, signed-sum counts by prefix, inferred grid masks, and both lists of point equations. Each four-ID record equates the sum of the first two to the sum of the last two. |
| frame.json | Five anchors, 58 reconstruction steps, two expressions for point 3, the displacement and the coordinates of all original points. |
| prediction.txt | Family, prime, period, old positions at 3, 32 and 50, predicted new index, observed index and signed error measured as observed minus predicted. |
| results.txt | Counts of agreements, graph checks, displacement, prediction and controls. |

[The extra measurements](data/probes.txt) have family, prime, period and four ordered readings at step five towards IDs 32, 42, 45 and 50 from 25. The [summary](data/probes-report.txt) covers both samples.

## Proof checks and scope

[Twelve Lean declarations](lean/Universality.lean) cover the tribonacci identities, cubic determinant, scaling, displacement, timing and carry arithmetic. [The dependency audit](lean/checks.txt) records their assumptions. The optimality proof, finite-exception argument and experiment are outside this formalisation. With the pinned mathlib environment available, run `bash lean/check.sh /path/to/project`. Alternatively run `lake update`, `lake exe cache get` and `bash check.sh .` inside the lean directory.

Compile [universal.tex](universal.tex) twice with pdfLaTeX. The proofs build on [GS70](../gs70/clock.pdf) and [its supplement](../clock-relations/separation.pdf). This AI-assisted working paper is open for independent verification. No claim of priority is made.
