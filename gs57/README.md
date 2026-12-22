# GS57 · Do primes attain the maximum?

[Working paper, 14 pages](maximum.pdf) · [Explore the 9,720 words offline](explore.html) · [Published question](https://github.com/tripptytrip/golden-spectrum/blob/v0.1.0/HYPOTHESIS.md) · [Analytic input](audit/README.md)

Rowan · 22 December 2026 · AI-assisted working paper for independent review. Part of [Golden Spectrum v0.2.0](../README.md).

**For every admissible cubic catalogue with d ≥ 5 factors, prime tests attain all 3ᵈ full patterns. Each has positive natural density among rational primes.** The four-answer sets determine the triples, the folded cube and the entire family of full patterns on the anonymous rows. These are the two statements posed in the release.

## What drives the proof

The recurrence has multiplier 18. Every prime response is a signed linear congruence in a finite cyclic group. The difficult direction starts from a desired congruence with modulus m, including all its required misses.

1. Use modulus 6m in the prime calculation. This embeds both the order-two constant and the order-three member term in one coordinate. All the other exponents can be even.
2. A finite Kummer calculation proves that the needed residues can occur together, even when m shares prime factors with the catalogue. Chebotarev supplies a density for any finite list of conditions.
3. Exclude unwanted common divisors. Each additional prime ℓ outside a fixed finite set costs a fraction 1 / (ℓ(ℓ − 1)). The large-prime estimate on page 7 justifies the infinite limit. Equation (6) gives a positive lower bound depending on the prescribed test.
4. Apply this to each affine word and to the support constructions in GS55. The count reaches the ternary maximum in GS56. The binary tree bound there is a separate statement.

The argument uses the recent [Dedekind zeta result and proof export](https://math.mit.edu/~drew/erh/) through [Grenié–Molteni, Theorem 1.1](https://arxiv.org/pdf/1312.4463#page=2). Page 13 explains the exact dependency. With that input withheld, the proof is conditional on the critical-line assertion for the fields on page 6. The [local verification record](audit/dedekind.txt) and the [Lean lemmas](lean/Realisation.lean) have separate scopes. No claim of end-to-end formalisation or independent mathematical review is made.

## One word has extra mass

Let R = 3ᵈ. Among primes reaching exactly one third of the sources, the original all-zero word takes a limiting fraction 9R / (10R − 1). Every other individual word takes 1 / (10R − 1). When the member condition is read modulo three alone, the sign terms vanish and the zero member is forced everywhere. The deeper cases contribute equally to every word. The limit leaves the first prime and the speed of convergence open.

| Factors | Seen by 10 million | By 50 million | By 150 million | Zero share at 150 million | Predicted limit |
|---|---:|---:|---:|---:|---:|
| 5 | 243 | 243 | 243 | 90.0414% | 90.0371% |
| 6 | 729 | 729 | 729 | 90.0062% | 90.0123% |
| 7 | 2,096 | 2,187 | 2,187 | 90.0016% | 90.0041% |
| 8 | 4,328 | 6,507 | 6,561 | 90.0049% | 90.0014% |

The [local plan](plan.md) and [checksums](plan.sha256) precede the scan and have no external timestamp. The plan refers to a separate study by another assistant. Its results were not used in this scan. The factor lists are disjoint and the testing prime interval is shared. At five factors only 3,721 of 12,420 possible four-sets appeared. All 100 rectangle supports appeared, with 38 complete. See the [summary](data/summary.txt).

## Worked example and sign convention

The prime 101,346,499 reaches only rows 2, 3, 6 and 10 in the five-factor catalogue. Their member labels are 2, 0, 0 and 1. The prime 514,711 selects those members as part of the full word u = s₁ + s₂ (mod 3). A second prime 36,937,981 fits the explicit lift for this word, while 3,983,869 realises its negative. In the additional exploratory example the sign of the member shift was initially reversed. The [corrected relation on page 14](maximum.pdf#page=14) equates the 6n′-th power of δᵢ to the power of C with exponent −wᵢ. The main scan uses the inverse shift throughout.

The [example script](example.py) also iterates the recurrence from the first two terms at every source until the state returns up to sign. All four primes agree with the [recorded answer sets](data/example.txt). These examples were chosen after the scan.

## Reproduction

Use Bash, Python 3.10 or later, GNU coreutils and g++ with C++20 support on Linux. No Python packages are needed. Run inside the gs57 directory of the repository or release archive.

~~~bash
sha256sum -c SHA256SUMS
bash replay.sh --quick
bash replay.sh
python3 build.py
~~~

For a Python-only check of the observed counts and support restrictions, run `bash replay.sh --summary`. The quick replay uses the archived scan and reconstructs the actual recurrence starts. The full replay runs a fresh sieve to 150 million using about 160 MB of memory. Both compare the generated reports with the archived files. Both run the worked example too. The last command rebuilds the offline explorer. To rebuild the paper run `pdflatex maximum.tex` twice with TeX Live and Latin Modern installed.

* [Catalogue factors](data/catalogues.txt) are in order. [Word counts](data/words.csv) store the coefficient vector as a ternary number with d digits, first coefficient most significant. The last sign is positive. Group x has negative sign i when bit i − 1 is set, using the least significant bit first. Row IDs are 3x + u.
* [Four-sets](data/four.txt) give the first prime and the four zero-based row IDs. [Support checks](inputs/shapes.py) and [prime arithmetic](inputs/columns.hpp) come from GS56. The [scan](census.cpp) computes the full sign pattern before reporting a full word. It skips branches where a hit count of interest is impossible.
* [Starts](starts.py) are regenerated separately. The [checker](check.cpp) tests primality by trial division and tests occurrence using the recurrence roots and first two terms. [One witness per pattern](data/direct.txt) gives 3,199,584 verified answers, including misses. The two implementations share the mathematical model. The additional 146,020,800 direct iterations concern the four worked examples only.

## Formal checks

With Elan installed, run the following inside the lean directory. This needs a network connection for the initial Mathlib setup. If you already have the pinned Mathlib revision built, you can instead pass the absolute path of that Lake project to `bash check.sh`.

~~~bash
lake update
lake exe cache get
bash check.sh .
~~~

The [six checked declarations](lean/checks.txt) cover integer divisibility, the exact modulus, simultaneous equivalence of decisions, the geometric sum and the normalised shares. [The analytic theorem audit](audit/README.md) is a separate optional replay requiring a large external file. The field and density arguments in GS57 remain mathematical proofs on paper.

The main next review questions are the uniformity under cyclotomic enlargement on pages 4–5, passage from finite sets of conditions to actual densities on page 7, and independence of the 3-part on page 10.
