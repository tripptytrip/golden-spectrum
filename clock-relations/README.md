# GS70A · Which relations survive the clocks?

[Five-page research note](separation.pdf) · [Source](separation.tex) · [Numerical check](check.py) · [Results](results.txt)

What do the prime observations have in common when the period changes? The proposed answer is the set of exact integer relations among the measured groups.

For a square, form the alternating sum of the four first-hit indices. Measure its distance to the nearest multiple of the period. A genuine square gives at most one tick. For a false square in the independent model, only finitely many eligible primes can keep that discrepancy below **any fixed number of ticks**. This concerns ticks, not the angle as a fraction of a turn.

## Why this matters

* [Pages 2–3](separation.pdf#page=2) give a converse to the GS70 identity for any fixed integer combination. After clearing denominators, a bounded timing error at a false relation forces the prime to divide one of finitely many nonzero integer norms.
* [Page 4](separation.pdf#page=4) applies the result to the GS69 table. The four-term certificate and all possible balanced expansions against 401 pivots use coefficient weight at most 402. Consequently a single sufficiently large eligible prime would distinguish the relations needed to determine all 833 layers. The inputs still include a first position at every measured group, the exact repeat interval and the panel lists.
* [Page 5](separation.pdf#page=5) checks the known long equations against ten saved clocks. Every one of 765,193 single sign changes failed within two clocks in the recorded order. This checks proposed equations. No unknown expansion was recovered in this test.

## Limits

The catalogue, orientations, starting convention and coefficient bound are fixed before varying the prime. All eligible primes must select exactly one member at every measured group and meet the arithmetic assumptions on page 2. The proof of finitely many exceptions is independent of prime distribution. Using this to guarantee the existence of a sufficiently large full clock needs an unbounded supply. [GS57](../gs57/maximum.pdf) addresses that separate question.

The bound is very large. No measured prime is claimed to meet it. No practical single-prime reconstruction of the 401-switch table is known here. The necessary count of 28 positions in [GS70](../gs70/clock.pdf#page=7) applied to its particular list of periods and an arbitrary possible group.

## Reproduce

In a checkout containing GS69 and GS70, run the following with Python 3.10 or later.

~~~sh
python3 -B clock-relations/check.py > /tmp/gs70a-results.txt
cmp clock-relations/results.txt /tmp/gs70a-results.txt
~~~

The script takes the GS69 expressions, uses the published catalogue to align the earlier anonymous local signs, and tests the positions in the GS70 file. The two studies share observations. This follow-up is exploratory. It uses no new prime measurements. The theoretical argument is an AI-assisted working draft for independent review, with no claim of priority or formal verification.

This supplement follows the v0.15.0 release. It is available in the repository separately from that release archive.
