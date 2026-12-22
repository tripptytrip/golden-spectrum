# Verification and limits

[Golden Spectrum](README.md) · [Hypothesis](HYPOTHESIS.md) · [Study plans for GS54](gs54/plan.md), [GS55](gs55/plan.md) and [GS56](gs56/plan.md)

The three folders are self-contained computational studies. The release includes source, saved observations, checksums, working papers and offline demonstrations. The older study numbers refer to the same research programme. The computational inputs used here are included. The local arithmetic reduction is given on [page 17 of GS56](gs56/local.pdf#page=17). The additional distribution and tail assumptions cited on [page 10 of GS55](gs55/four.pdf#page=10) are outside this release and are unnecessary for the finite checks.

## Which results are being compared?

| Study | What the program checks | What still depends on assumptions |
|---|---|---|
| GS54 | Reconstruction on anonymous rows and from 210 pair counts, 622 further cases and a six-change control | The pair-count result uses the specified model. In the control all pair counts survive while the dimension changes. |
| GS55 | Two catalogues, two reconstruction procedures, two cutoffs, smaller four-source panels and witnesses for 65,610 words | Completeness at eight and ten factors is a finite result for those catalogues. The proof for arbitrary factors uses an abstract model. |
| GS56 | Reconstruction at two cutoffs, a later interval, all 27 witnesses on one rectangle, and exhaustive small examples for the mathematical claims | The two cutoffs are nested, the factor lists overlap, and the forward calculation is shared. The inferred geometry uses assumptions explained in the paper. |

The GS56 fit uses the distinct four-positive sets once each. The later interval contains primes strictly above 300,000,000 through 350,000,000. Summing the pattern counts is a count across three different catalogues. A prime can contribute to more than one catalogue.

| Factors | Groups | Later prime occurrences | Distinct later patterns | Minimum differing groups |
|---|---:|---:|---:|---:|
| 5 | 16 | 277,111 | 243 | 8 |
| 6 | 32 | 276,408 | 729 | 16 |
| 7 | 64 | 276,155 | 2,187 | 32 |

The [saved predictions](gs56/fitted/) precede the later sample in the local work record. [The fallback for grouping rows](gs56/before-later.md) was exploratory. The all-cube reanalysis and the [single-rectangle follow-up](gs56/rectangle.md) came later. There is no independent preregistration. The timestamps in the notes are local records.

## How to inspect the checks

1. Run `python3 check_bridge.py` to use each fitted group map to enumerate the affine code. It compares the resulting anonymous sets in both directions with the later sets and checks the minimum distances. It uses existing maps, so this tests their interpretation.
2. Run `bash verify.sh --quick` for reconstruction from saved panels, the general and stricter cube counts, the small tree census, the diagonal obstruction and the synthetic controls. The general cube enumeration permits 41,472 systems. Requiring matching signs at each edge permits 10,368. Both reach the same final system in GS56. The intermediate products count independent list choices and only upper-bound joint solutions.
3. Run `bash verify.sh --full` to regenerate the prime observations and verify the supplied witnesses. Tests based on the actual recurrence provide a second computational route. For example, [GS56 direct checks](gs56/data/direct.txt) cover 4,373,808 source answers for one representative per distinct early or later pattern. They do not independently certify that the forward scan missed no primes.
4. Run `bash verify.sh --search` for the most extensive replay. It also repeats the GS55 searches through 275,000,000 and 1,150,596,991. The individual study scripts use temporary directories. A failed comparison stops the run with a nonzero status.

The release manifests cover the files in each study. They were refreshed for the public documentation and GS56 paper. The original plan, input and prediction checksums remain unchanged. File hashes detect changes relative to a copy of the manifest. They do not establish when a prediction was made.

## Priorities for independent review

* Reconstruct the 24 ternary laws and all compatible six-face systems directly from the definitions on page 4. Check the cases where adjacent faces disagree about an edge sign.
* Check the quotient by local renaming on pages 5–7, particularly the dependence of the return sign on the mask convention.
* Check that the diagonal proof on pages 9–10 uses all completions, all four-block partitions and one table per physical quartet.
* Choose fresh, disjoint admissible base factors and generate the observations independently from the starting pairs. Include any failures of identifiability and all patterns absent at the chosen bound.
* Identify earlier results on ternary equations on antipodal quotients. The known tree characterisation and Cartesian code have been [credited separately](REFERENCES.md).

## Rebuilding the reading material

Run `python3 build.py` in the desired study folder for its standalone HTML. The optional `node browser.cjs` checks require Playwright Core and Chrome. The PDFs are built with two passes of pdfLaTeX on [relations.tex](gs54/relations.tex), [four.tex](gs55/four.tex) and [local.tex](gs56/local.tex), respectively. Build in a separate copy when comparing the published hashes, since toolchain differences can change PDF bytes.
