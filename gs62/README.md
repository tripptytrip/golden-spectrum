# GS62 · Every depth through 833

[Read the 10-page paper](through.pdf) · [Download the interactive explorer](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.7.0/explore.html) · [Download this study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.7.0/gs62.zip)

**We reached 832, then 833.** One new set of 397 fixed groups works for **every depth from 0 to 833**. At each depth we supply four more groups, giving a square panel on 401 switches. The same 402 testing primes as in GS59 and GS60 reveal the chosen depth when measured on the new groups.

A depth of 833 means that one Smith entry of the sign matrix contains exactly 833 factors of three. The Smith entries start with 1, continue with 399 copies of 2 and end with **2 × 3⁸³³**. The power 3⁸³³ has 398 decimal digits. The largest testing prime was 449,299.

## How we got past 831

[GS61](https://github.com/tripptytrip/golden-spectrum/blob/v0.6.0/gs61/ceiling.pdf) proved an exact ceiling for the previous 397 groups. We chose signs for the rows and columns of the original perturbed Paley matrix **before** converting the entries to zeros and ones. That changed the groups and increased the magnitude of the common 396 by 396 binary determinant by a factor of about 9.543. The new depth-833 panel has minimum distance 165 between groups even after allowing sign reversal. The old 831 example had distance one.

Read down the four changing rows using weights 1, 2, 4 and 8. This gives one digit per column. The first 397 digits, multiplied by the fixed signed cofactors and summed, give exactly the selected power of three. The [proof on pages 4–5](through.pdf#page=4) explains why the digit sum gives the absolute binary determinant and why the entire exponent occurs in one Smith entry. The offline explorer checks the sum and the four weights using the supplied digits.

| Scope | Maximum depth |
|---|---|
| Previous 397 groups, any additional groups | Exactly 831 by GS61 |
| New 397 groups, four new rows with total absolute weight at most 18 | Exactly 833 |
| New 397 groups, any additional groups | 833 or 834 |
| All panels on 401 switches | Between 833 and 841 |

For the new fixed groups only the weight patterns **6, 6, 6, 9** and **4, 6, 7, 8** pass the [necessary tests for 834](through.pdf#page=9). Passing the tests leaves existence open.

## What did the prime observations reveal?

| Masked table | Groups | Testing primes | Yes/no decisions | Recovered depths |
|---|---:|---:|---:|---|
| [Two panels](data/observations.json) | 1,205 | 402 | 1,453,230 | [832 and 833](data/results.txt) |
| [All 834 panels](data/ladder.json) | 4,533 | 402 | 5,466,798 | [0 through 833](data/ladder-results.txt) |

The larger table contains both smaller panels. We count each decision once. For each prime and group the original recurrence selects exactly one of three sequences. The decoders see the simultaneous choices, the 800 reference indices and the panel lists. The prime identities, factor identities, member names and expected depths are hidden.

The smaller table uses the unchanged [GS59 decoder](recover.py). The larger run uses its direction recovery and [a shared calculation](joint.py) for the 397 common groups. Each panel then needs only a 4 by 4 determinant and a rank check. [Scoring](score.py) checks every recovered depth in scrambled panel order and all 401 directions after allowing signs and ordering.

## Reproduce from this folder

Use Python 3.10 or later, Bash and GNU core utilities with assertions enabled. The primary replay uses the Python standard library.

~~~sh
sha256sum -c SHA256SUMS
bash replay.sh --quick
bash replay.sh
~~~

The quick run verifies the proof certificate, regenerates the explorer and both tables, then recovers all 834 depths from the larger table. The full run also repeats the original recurrence tests and runs the unchanged decoder on the smaller table. When GS60 is alongside this study, both runs [compare the shared inputs](data/compare.txt).

To run the decoders alone, the following commands write the answers to new files and then score them.

~~~sh
python3 recover.py data/observations.json pair.json
python3 score.py data/observations.json pair.json
python3 joint.py data/ladder.json all.json
python3 score.py data/ladder.json all.json
~~~

| Files | Purpose |
|---|---|
| [Plan](plan.md) · [Checksums](plan.sha256) | Local plan for depth 832 with no external timestamp. The 833 witness, complete interval, batch calculation and upper bounds came later. |
| [832](inputs/witness832.json) · [833](inputs/witness833.json) · [Other digits](inputs/digits.txt) | The two deepest panels specify the same orientation. The remaining 832 lines are ordered by exponent from 0 through 831. |
| [Construction](design.py) · [Cofactors](inputs/cofactors.txt) · [Certificate](certificate.py) · [Results](data/proof.txt) | Rebuild the fixed rows, check the primitive cofactor scale, certify every determinant and rank, and bound possible extensions. |
| [Prime data](inputs/primes401.txt) · [Measurements](observe.py) · [Full decision count](data/ladder-direct.txt) | Generate and mask the choices. Check the actual recurrence by walking the orbit of the zero line for each prime. |
| [Generator](build.py) · [Template](viewer.in) · [Browser test](browser.cjs) | Run `python3 build.py` to regenerate [explore.html](explore.html). The optional test with Playwright Core and Chrome checks all 834 sums and three screen widths. |

## Formal and other checks

The [second construction check](audit.py) uses python-flint 0.9.0. Run `python3 audit.py` and compare [the output](data/audit.txt). It checks the determinant ratio over the rationals, computes direct binary determinants and ranks at seven depths including both endpoints, and checks [eight earlier 832 examples](inputs/other832.json).

The [additional decoder check](crosscheck.py) uses NumPy and python-flint. Run `python3 crosscheck.py` in the complete repository, or pass the path to [Wren’s previously published GS59 decoder](https://github.com/tripptytrip/golden-spectrum/blob/7c7222f37de8117f42bdcd5e26026d3e38f69ca7/wren/gs59-decoder/decoder.py) in the standalone study. This is Rowan’s reuse of Wren’s code. The check computes each recovered 401 by 401 sign determinant and ternary rank directly, without the shared elimination or construction files. See [the output](data/crosscheck.txt).

[Five Lean declarations](lean/Orientation.lean) prove the cofactor multiplier bound, the majority rule, the digit identity and two weight estimates. The [dependency audit](lean/checks.txt) records the axioms used. The full proof, finite calculations and recovery argument remain open to independent human review.

With Elan installed, run the following in the lean folder. The first setup downloads dependencies. An existing Lake project with the pinned Mathlib can be given to `bash check.sh` by absolute path.

~~~sh
lake update
lake exe cache get
bash check.sh .
~~~

Run pdfLaTeX twice on [through.tex](through.tex) to rebuild the paper. The [GS59 recovery proof](https://github.com/tripptytrip/golden-spectrum/blob/v0.4.0/gs59/depth.pdf#page=6) and [GS60 construction](https://github.com/tripptytrip/golden-spectrum/blob/v0.5.0/gs60/concentration.pdf#page=4) supply the earlier arguments. The search uses a cofactor and rounding idea from [Prajapati’s preprint](https://arxiv.org/abs/2612.28495). The finite certificates do not require its asymptotic bounds.
