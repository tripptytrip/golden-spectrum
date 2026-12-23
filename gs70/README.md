# GS70 · First hits and the bent grid

[11-page paper](clock.pdf) · [Try the two dials](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.15.0/explore.html) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.15.0/gs70.zip)

**Prime 4,951 picks member zero at all four corners. The first-hit positions show that one grid is bent.** Set the third sign equal to the product of the first two signs and keep a spectator sign fixed. The other five background signs can vary.

| First hit on a clock of 825 ticks | ++ | −+ | +− | Predicted −− | Observed −− |
|---|---:|---:|---:|---:|---:|
| Third sign stays positive | 252 | 622 | 261 | 631 | 631 |
| Third sign is the product | 252 | 81 | 545 | 374 | 631 |

A prime selects a sequence by dividing a term. The clock records the first such index starting at zero and the interval until hits repeat. A clock without member names includes one position per group and the common period. An ordered clock includes the original member index as well. [The clock identity](clock.pdf#page=3) explains the one-tick tolerance needed for predicting a fourth position without the names.

## When one prime is enough

The [one-clock rule](single.py) takes 256 anonymous first positions and a period. It assumes a complete nine-switch cube with opposite corners identified. It uses repeated offsets of pairs, then checks for squares. The [certificate](clock.pdf#page=4) proves every genuine edge survives. When exactly 1,152 edges remain, the graph is determined.

| Sample from the list of 401-switch tests | Tried | Eligible on nine switches | Exact graph | Inconclusive |
|---|---:|---:|---:|---:|
| Development | 41 | 38 | 11 | 27 |
| Held back | 41 | 33 | 15 | 18 |

All 32,640 distances agree for each successful prime. Prime 394,039 gave 1,204 → 1,158 → 1,152 candidate edges. It had a period of 21,891. The [follow-up plan](holdout.md) fixed the rule and next 41 tests after the development results. The public list was originally selected on a different catalogue. These rates describe these two batches only.

## Comparing prime counts

[The four-group test](four.cpp) compares three views of the same tests, in descending order of prime within each published list. Marks mean equality classes with independent names per group. The nine-switch example uses the ten GS59 tests. See the [prefix results](data/results.txt) for the opposite order and larger clocks.

| First successful prefix for this rule | Marks | Positions | Ordered clocks |
|---|---:|---:|---:|
| Nine switches, recover all graph edges | 10 | 3 | 2 |
| Nine switches, isolate all 193,600 relations | 10 | 4 | 3 |
| 401 switches, isolate the 399 GS69 relations | 31 | 4 | 4 |

**The 401-switch case is a sparse table.** Four clocks do not supply the 3,733 remaining coefficient lists or show that four primes recover 833 layers. For identifying an arbitrary one of the 2⁴⁰⁰ groups, [a counting argument](clock.pdf#page=7) requires at least 28 position-only readings or 26 ordered readings in this order. Sufficiency is open. Longer clocks and more observations per prime carry a cost.

## Fold and bend controls

* For [Wren’s five known gaps](https://github.com/tripptytrip/golden-spectrum/blob/8045852/wren/folds/results-kinds.md), 200 primes covered the base and all variants. Every pair had matching marks after reversal. [188 of the 200](data/controls.txt) gave five distinct offsets. With gap D divisible by six, the [corrected displacement](clock.pdf#page=8) equals D/6 times the displacement at gap six, modulo the period. [Raw pairs](data/folds.csv) include both chosen members and positions. One clock can wrap different gaps onto the same angle.
* On [30 further full primes](data/bend.csv) the positions detected the product interaction on all 960 oriented squares. Ordered marks detected it on 96. The 32 backgrounds within a prime are linked. This is 30 primes versus three. Even allowing arbitrary relative orientations, 942 of the 960 position readings exclude every signed flat relation.
* The unchanged [GS69 reader](reader69.py) accepted fourteen straight reference groups and rejected the bent version on the original ten tests. The fresh mark sample alone had relative rank four on both grids. Without a spectator, the tetrahedron and the straight section give precisely the same folded groups after reorientation. See [page 10](clock.pdf#page=10).

## Reproduce

Use Python 3.10 or later with assertions enabled. The full run also uses g++ with C++20. No network, package installation or data outside the study is needed. Run from this directory.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --single
bash replay.sh
~~~

* Quick regenerates the fold, bend and GS69 checks, verifies the saved graphs, scores the small and large results and rebuilds the interactive page. It uses saved candidate counts.
* Single additionally remeasures both batches and repeats the one-clock analysis. Forward checks cover all 1,536 sequence starts for the first wins in the two batches.
* Default also remeasures the two original catalogues, regenerates the three views, repeats the signed pair searches, and compares every saved count, certificate and score. It uses about 300 MB for the largest pair search. Temporary files are removed on exit.

[collect.py](collect.py) writes one row per test. Each positions row starts with the period followed by first indices. Ordered rows use three times the index plus the original member number. Marks rows start with the alphabet size three. [batch.py](batch.py) keeps prime identities separate from the one-clock input. [recover.py](recover.py) takes the graph through to sign subsets. Only [score.py](score.py) uses [the earlier 399 supports](inputs/short69.txt) for comparison. The support file is the sorted list of four indices in each triple identity in GS69 with indices written in descending order. [Full scores](data/scores.txt) include trial outcomes and the counting bounds.

## Proof checks and limitations

[Ten Lean results](lean/Clock.lean) cover the tolerance bounds, reversal arithmetic, scaling a congruence, mixed differences and equality by counting. See [the audit](lean/checks.txt). With Elan installed, enter `lean/`, run `lake update`, `lake exe cache get` and `bash check.sh .`. An absolute path to a project with the pinned Mathlib can replace the dot.

Compile [clock.tex](clock.tex) twice with pdfLaTeX. Open [explore.html](explore.html) in a modern browser. The optional `node browser.cjs` uses Playwright Core and Chrome, with CHROME for an alternative executable.

The [local plan](plan.md) and [follow-up](holdout.md) have no external timestamp. The one-clock rule and several controls were developed during the study. Inputs reuse GS59’s saved prime lists, GS62’s panel generator, GS69’s ordering, recurrence arithmetic and reader, and Wren’s published fold designs. Observations assume aligned starting indices. Performance with noise, unmeasured groups or different catalogue sizes is open. AI-assisted working paper for independent review. The full structural proofs and experiment remain outside Lean.
