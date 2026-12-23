# GS64 · The missing corner

[Read the 13-page paper](missing.pdf) · [Download the interactive example](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.9.0/explore.html) · [Download this study](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.9.0/gs64.zip)

**Why do the same eight weights appear at different depths?** The seven special digits fit a cube with one corner missing. In the full-rank construction with binary place values 1, 2, 4 and 8, the value at that corner can only run from −3 to 18. We prove that **exactly the two endpoints give all eight weights from 1 through 8**.

## The four-number test

Place v at the origin and a, b and c at its neighbours. Along parallel edges add the same amount. The three other visible corners give a + b − v, a + c − v and b + c − v. Each visible digit is between 0 and 15. The missing value is

**h = a + b + c − 2v**.

| Earlier panel | a | b | c | v | h | Other four absolute weights |
|---|---:|---:|---:|---:|---:|---|
| GS62 at 545 | 9 | 7 | 5 | 12 | −3 | 3, 5, 6, 7 |
| GS60 at 831 | 9 | 10 | 7 | 4 | 18 | 3, 5, 6, 7 |
| GS62 at 832 | 4 | 8 | 10 | 5 | 12 | 1, 2, 3, 5 |
| GS62 at 833 | 6 | 7 | 5 | 0 | 18 | 3, 5, 6, 7 |

The [proof on pages 3–5](missing.pdf#page=3) uses independence of seven sign columns. It forces the four signed coefficients to be distinct and forbids multiples of four. At h = 18 they are at least three and add to 21. The smallest available values, 3, 5, 6 and 7, already add to 21. Reflection gives the other endpoint. The proof needs no census.

[Page 6](missing.pdf#page=6) explains a feature of the earlier records. For both fixed matrices, increasing h always increases the contribution of these four positions to the positive determinant sum. The top 24 settings among 912 all have h = 18. This ranks contributions. It gives no probability law for the search.

## Keep the depth or keep the weights

Using the **same 397 fixed groups as GS62**, we supply all nine possible absolute profiles at every depth from 0 through 833. Each of the nine series fixes the same seven columns across all its depths. The [exact checks](data/panels.txt) cover 7,506 panels and 30,024 different additions. We supply one setting per profile in this construction. Whether all 912 settings can occur at every one of these depths on this fixed set remains open.

With a **different set of fixed groups**, [pages 9–10](missing.pdf#page=9) give a construction for every integer E ≥ 0. On 11 + 3E switches each of the 912 legal settings supports depths from 0 through E in order. Each step flips one sign of a single row. At E = 130 this gives [119,472 distinct panels](data/paths.txt) on 401 switches.

Both 401-switch constructions were checked using the 402 testing primes and 800 reference groups from GS62. The decoder received the masked answers and the reference positions. It recovered all 401 columns up to signs and order in each experiment. The integer calculations give the depths. The two experiments reuse inputs.

| Construction | Observed groups including references | Recurrence decisions verified |
|---|---:|---:|
| [Nine series](data/observed.txt) | 31,221 | 37,652,526 |
| [Single sign changes](data/observed-paths.txt) | 13,925 | 16,793,550 |

## A second proof for the candidate at 834

**With place values 4, 6, 7, 8, every full-rank local setting has the eight weights.** The missing value must be 9 or 16. [Pages 11–12](missing.pdf#page=11) prove this using three independent differences of bit columns. It holds before specifying any fixed matrix or target. An [exhaustive check](alternate.py) finds [48 legal settings](data/alternate.txt), 24 in each orientation. Those at 16 correspond to the 24 unresolved targets of GS63. A local setting alone cannot settle whether depth 834 exists.

## Reproduce

From the study folder on Linux, use Python 3.10 or newer, Bash and GNU core utilities. Leave assertions enabled. All main checks use the Python standard library.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --decode
bash replay.sh
~~~

Quick mode replays the [local classification](corners64.py), [alternative weights](alternate.py), [all 7,506 certificates](panels64.py) and [single-sign paths](path.py). It also rebuilds the offline example. Decode mode adds both masked tables and their sign recovery. Full mode also checks all three member choices directly against the recurrence for every measured group and testing prime. Allow several minutes. The observed answer arrays are regenerated in memory. The recorded digests use concatenated answers in row order.

The nine files in [inputs](inputs) named panel0.txt through panel8.txt each give 834 strings of 397 hexadecimal digits. The first line gives depth zero. The order of profiles is on [page 8](missing.pdf#page=8). The GS60/61 witness and cofactors, GS62 inputs and scripts [design](design.py), [certificate](certificate.py), [observe](observe.py) and [recover](recover.py) are included for a self-contained check.

## Additional checks

* With python-flint 0.9.0, run `python3 audit.py` for [direct sign determinant and rank checks](data/audit.txt) at 71 examples. They cover all nine profiles at four depths, the eight preliminary examples from GS62 and 27 panels from the single-sign construction.
* [The optional search](search.py) starts with the old GS62 witnesses. It adjusts them by integer combinations of fixed rows using [a C++20 helper](improve.cpp). Set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` and run `python3 search.py` with NumPy 2.5.5, SciPy 1.18.1 and g++. It [recreated all nine files](data/search.txt) on the recorded machine. Numerical results may vary. No saved witness is overwritten.
* [Eleven Lean declarations](lean/Missing.lean) cover scalar steps, including the boundary calculation, path sum and final eight-triple test. The [dependency audit](lean/checks.txt) used Lean 4.35.0. With Elan installed, run `lake update`, `lake exe cache get` and `bash check.sh .` in the lean directory. An absolute path to a matching Lake environment can replace the dot.
* Run pdfLaTeX twice on [missing.tex](missing.tex) to rebuild the paper. Open [explore.html](explore.html) locally. The optional `node browser.cjs` uses Playwright Core and Chrome to check every embedded sum, four earlier examples, 48 alternative settings and three display widths.

## Scope

The [local plan](plan.md) targeted the repeated weights and control of the seven positions. The cofactor comparison and single-sign construction came later. The upper missing value and the half-total of the eight weights are both 18. No link to the recurrence multiplier is assumed or proved.

[GS63](https://github.com/tripptytrip/golden-spectrum/blob/v0.8.0/gs63/structure.pdf#page=10) leaves a different set of place values for depth 834 with the GS62 fixed groups. The nine series use binary place values. The second theorem concerns only the alternative local block. The achieved depth remains 833 and the global upper bound remains 841. The AI-assisted working paper and the computational proofs await independent review.
