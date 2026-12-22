# GS54 · After we erase the names

[Golden Spectrum](../README.md) · AI-assisted working paper · 22 December 2026 · [Interactive experiment](explore.html) · [Eight-page proof](relations.pdf) · [Results](data/results.json) · [Local study plan](plan.md)

Can we reconstruct the geometry of our recurrence families from their relationships alone? Start with the 1,536 sources of [GS14](inputs/catalog.csv). A prime gives one yes per source if it ever divides a term of the recurrence. Keep tests giving exactly 512 yes answers. For reconstruction, hide the prime values, source names, starting terms and switch coordinates.

## What survives

**From complete anonymous answers.** The first 26 distinct tests through 12,421 allow 513 candidate triples of sources in which each test chooses one member. Only one partition covers every source. It consists of 512 triples.

Combine two tests within each triple. Keep their choice if they agree. Otherwise use the remaining member. The rule works before we name the members. Choosing a reference pattern lets us express addition modulo three with two uses of this rule. This arithmetic is available for any such triples. What singles out this table is that repeated combination generates just 3¹⁰ patterns among 3⁵¹² possible choices. Exactly 20 of the generated patterns disagree with the reference everywhere. They pair into ten directions and give back all 45 original partitions by relative signs.

For example, the choices made by 3,331 and 5,869 combine to give those of 20,235,421 in all 512 groups. We found two such examples after comparison. The operation combines responses and gives no formula for the numerical value of a third prime. Whether every generated pattern occurs for a prime is a separate question.

**From pair counts.** Under the [GS35 model](../gs56/local.pdf#page=17), the [210 pairwise overlaps](data/intersections.csv) of the first 21 tests uniquely recover their ten coordinates up to permutations of axes and symbol names. The proof examines every possible binary column using exact integer arithmetic. Five extra tests distinguish all 1,536 source profiles.

**A check on other primes.** The early panel sizes were chosen after exploration. The interval 20,000,000 < p ≤ 21,000,000 was recorded locally before opening it for this study. The census already existed. Of 6,444 qualifying primes there, 623 patterns were distinct and 622 were absent from the initial 26. For each new pattern [ten measured overlaps](data/queries.csv) sufficed to reconstruct its 1,536 answers. All 955,392 binary entries matched. No random control among 622 independent reassignments of the choices gave a valid signature. The procedure requires counts from the new pattern and uses the 26 known profiles for alignment.

**A counterexample.** Change the choice of a single test in six triples. All 210 pair counts stay fixed. Of 1,330 three-way counts, 69 change. The number of generated patterns grows from 59,049 to 177,147. This constructed table lies outside the model. It shows exactly where the pairwise reconstruction relies on the model.

## Reproduce the checks

Use Python 3.10 or later with assertions enabled. The arithmetic replay also uses Bash, GNU core utilities and a C++20 compiler. Everything needed for the computations is included.

```sh
sha256sum --check --quiet SHA256SUMS
python3 audit.py
bash replay.sh
```

- The small audit reconstructs the geometry from counts, scores the 622 queries against the answer file, checks the second reconstruction from [anonymous rows](data/anonymous.txt), and verifies the six edits.
- The full replay regenerates both prime intervals, compares every saved result, and independently checks all 648 distinct observed patterns against the reflected recurrence starts. The [direct check](data/direct.txt) covers 995,328 entries. The inputs are copies of the GS14 catalogue and GS35 generator.
- To rebuild the offline page use `python3 build.py`. Its optional checks run with `node browser.cjs` when Playwright Core and Chrome are available. Set `CHROME` for a different executable path. For the paper, run `pdflatex relations.tex` twice.

The calculations have been replayed locally. Independent replication is welcome.

## Next question

Withhold every test that chooses one member in each triple. How much of the partition and the ten directions can we still deduce from the remaining divisibility relationships? That would help distinguish structure shared by different observations from structure introduced by our choice of tests.
