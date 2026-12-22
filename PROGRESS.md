# Golden Spectrum progress

[Project overview](README.md) · [Current paper](gs57/maximum.pdf) · [Verification and limits](VERIFICATION.md) · [All releases](https://github.com/tripptytrip/golden-spectrum/releases)

## 22 December 2026 · [v0.2.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.2.0) · Prime realisation and frequency

**GS57 gives a proposed proof of both claims in [the original hypothesis](https://github.com/tripptytrip/golden-spectrum/blob/v0.1.0/HYPOTHESIS.md).** The review questions below distinguish the argument, its external inputs and the finite evidence.

| Claim | Where to inspect it | Status |
|---|---|---|
| Every allowed cyclic response has positive prime density | [GS57, pp. 2–7](gs57/maximum.pdf#page=2) | Working proof using a uniform prime ideal estimate. [Analytic input and audit](gs57/audit/README.md) |
| Four-source tests recover the groups, folded cube and full words | [GS57, pp. 8–10](gs57/maximum.pdf#page=8) | Combinatorial argument using the realisation result |
| All $3^d$ full words occur, with a distinguished zero word | [GS57, pp. 10–11](gs57/maximum.pdf#page=10) | Derived limiting shares. The first occurrence is not bounded by this argument. |
| All 9,720 full words occurred across four new catalogues through 150 million | [Observations](gs57/data/summary.txt) · [Recurrence checks](gs57/data/direct.txt) | Finite calculation. The same testing interval was used for all four catalogues. |
| The integer transfer, geometric sum and normalisation hold | [Lean source](gs57/lean/Realisation.lean) · [Dependency audit](gs57/lean/checks.txt) | Six declarations checked. The full paper has no end-to-end formal proof. |

**Correction in the worked example.** In an exploratory calculation the member shift was read in the wrong direction. The prime 36,937,981 gives the same full word as 514,711. The prime 3,983,869 gives its negative. The correction is included in the first public GS57 paper, [page 14](gs57/maximum.pdf#page=14). [Direct iteration of all 48 sources](gs57/data/example.txt) confirms the sign. The original census already used the inverse shift.

[Wren’s separate checks](wren/gs56-check/results.md) of GS55 and GS56 are included in this version. The folder also records predictions that failed and the revised arithmetic rules. Its [provenance](wren/PROVENANCE.md) is separate from the GS57 study.

### Priorities for review

1. Check the radical relations over larger cyclotomic fields and the passage from a selected vector to a conjugacy-invariant bound on pages 4–5.
2. Check uniformity in the varying field, the tail estimate and the passage to natural density on pages 6–7.
3. Check the independence of the data at three on page 10 and try a new disjoint catalogue. A missing pattern below a finite bound is consistent with the proposed theorem.
4. A further research question is whether the exceptional weight of the zero word has a geometric interpretation once frequencies are retained. Incidence alone permits translations between words.

## 22 December 2026 · [v0.1.0](https://github.com/tripptytrip/golden-spectrum/releases/tag/v0.1.0) · Local-to-global rigidity

GS54–56 introduced anonymous reconstruction, the four-source test and the tree classification. At seven factors all 2,187 predicted words appeared in a later prime interval. The first release [posed the general arithmetic question](https://github.com/tripptytrip/golden-spectrum/blob/v0.1.0/HYPOTHESIS.md) separately from the finite results. That version remains available for comparison.
