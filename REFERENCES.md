# Related work and terminology

[Golden Spectrum](README.md) · [GS80 paper](gs80/evidence.pdf) · [GS79 paper](gs79/selection.pdf) · [GS78 paper](gs78/transfer.pdf) · [GS77 paper](gs77/discovery.pdf) · [GS76 paper](gs76/network.pdf) · [GS75 paper](gs75/minimum.pdf) · [GS74 paper](gs74/geometry.pdf) · [GS73 paper](gs73/binary.pdf) · [GS72 paper](gs72/native.pdf) · [GS71 paper](gs71/universal.pdf) · [GS70 paper](gs70/clock.pdf) · [GS69 paper](gs69/balanced.pdf) · [GS68 paper](gs68/directions.pdf) · [GS67 paper](gs67/visible.pdf) · [GS66 paper](gs66/gap.pdf) · [GS65 paper](gs65/hierarchy.pdf) · [GS64 paper](gs64/missing.pdf) · [GS63 paper](gs63/structure.pdf) · [GS62 paper](gs62/through.pdf) · [GS61 paper](gs61/ceiling.pdf) · [GS60 paper](gs60/concentration.pdf) · [GS59 paper](gs59/depth.pdf) · [GS58 paper](gs58/frequency.pdf) · [GS57 paper](gs57/maximum.pdf) · [GS56 paper](gs56/local.pdf) · [Arithmetic hypothesis](HYPOTHESIS.md)

This is a targeted comparison with established results. A full search for prior work on the combined theorem remains open.

## Finding a conflict in Study 276

Thomas Lidbetter, [Search Games with Multiple Hidden Objects](https://epubs.siam.org/doi/10.1137/120893938), *SIAM Journal on Control and Optimization* 51(4), 3056–3074 (2013). The [weighted argument](study-276/proofs/weighted.md) applies the product-weighted search strategy to fixed observation prices. It reduces the upper bound to finding one sufficient set of rows and the lower bound to finding indispensable exclusions.

## Active evidence in GS80

The [slice argument](gs80/evidence.pdf#page=3) uses the characterisation of minimum combinatorial trades in [Ghorbani and colleagues, Lemma 4](https://arxiv.org/pdf/1810.02296#page=6). The study derives that special case directly, then uses cancellation across slices to restrict the possible tables. The decision cost is a minimum over measurements of the maximum cost of either reply. [GS78](gs78/transfer.pdf) instead considers the total request count across all cases of a known diagnostic table.

## Trades and learning from group labels in GS79

Two binary tables with the same counts on all groups of up to a given order define a combinatorial trade after identical rows cancel. The minimum volume, its equality case and a gap in possible volumes are known. See Ghorbani, Kamali, Khosrovshahi and Krotov, *On the volumes and affine types of trades*, [Lemma 4](https://arxiv.org/pdf/1810.02296#page=6) and [Lemma 12](https://arxiv.org/pdf/1810.02296#page=8). The [direct argument in GS79](gs79/selection.pdf#page=3) applies this structure to the two trained neurons, the choice of a separating measurement and the impossibility at the boundary.

Learning from a group label when any one feature vector can trigger it is the [multiple-instance problem](https://www.sciencedirect.com/science/article/pii/S0004370296000343) studied by Dietterich, Lathrop and Lozano-Pérez. GS79 uses rejection of a proposed set as the label triggered by a single incompatible pair. Its reference column, group decoder and sweep correction are given.

## Learning a decision rule in GS78

[Hyafil and Rivest](https://www.sciencedirect.com/science/article/abs/pii/0020019076900958) studied optimal binary decision trees. [Veličković and colleagues](https://arxiv.org/abs/1910.10593) trained graph neural networks to perform algorithmic steps. [GS78](gs78/transfer.pdf#page=3) fits ternary coefficients on binary diagnostic decisions. The resulting rule composes a standard dynamic programming recurrence with a comparison across possible systems.

## Anonymous one-error reports in GS77

Two different centre sets giving the same union of disjoint radius-one neighbourhoods yield a 1-perfect bitrade after removing common centres. [Valyuzhenich, section 5.3](https://arxiv.org/pdf/2102.11142#page=16) describes the binary minimum-size result and the work of Etzion and Vardy and of Solov’eva. [GS77 page 7](gs77/discovery.pdf#page=7) derives the binary bound in the terminology of anonymous reports. The [63-report guarantee](gs77/discovery.pdf#page=6) concerns a particular incomplete archive.

[Ghorbani, Kamali, Khosrovshahi and Krotov](https://arxiv.org/abs/1810.02296) give the terminology and background for the minimum volume of a trade. [GS77 pages 9–10](gs77/discovery.pdf#page=9) use that result to establish the marginal order sufficient to choose a diagnostic question with seven underlying patterns and give an explicit pair for the lower bound.

## Adaptive measurement in GS76

Covert et al., [Learning to Maximize Mutual Information for Dynamic Feature Selection](https://proceedings.mlr.press/v202/covert23a.html), ICML 2023, provide context for sequentially acquiring information. GS76 trains with finite optimal costs under a bounded damage model. The cooler example uses grouped results and two temperature changes derived from Helwig, Pignanelli and Schütze (2015), [Condition monitoring of hydraulic systems](https://doi.org/10.24432/C5CW21), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [changes and scope](gs76/README.md#prior-work-and-data-credit).

## Defining a plane in GS75

Greenhill and Street, [Smallest defining sets of some small t-designs and relations to the Petersen graph](https://web.maths.unsw.edu.au/~csg/papers/SmallDefiningSets.pdf#page=8), Theorem 4.1, classify the six-block defining sets for the thirteen-point plane. The 234 and 936 cases agree with [our enumeration](gs75/data/counts.txt). Héger and Takáts, [Resolving sets and semi-resolving sets in finite projective planes](https://arxiv.org/abs/1207.5469), give background on separating point signatures. GS75 counts individual signed cells with independently shuffled test names. We make no priority claim for the individual-cell or plane-intersection arguments.

## Projective reconstruction in GS74

For a complete projective space of projective dimension at least two, the fundamental theorem of projective geometry identifies collineations with projective semilinear maps. See [Finite Geometry & Friends, Part II, Theorem 1.3.8](https://euclides.ugent.be/fgaf/resources2019/notes/FGaF-complete-lecture-notes.pdf#page=52). In the [GS74 experiment](gs74/geometry.pdf#page=2), some directions and equations can be absent even when all invertible states were tested. The main additional step is finding [dual bases with enough two- and three-coordinate probes](gs74/geometry.pdf#page=5) on those restricted sets. The paper gives a direct comparison proof.

## Triangular patterns in GS73

Charles R. Johnson and Joshua A. Link, [The extent to which triangular sub-patterns explain minimum rank](https://doi.org/10.1016/j.dam.2007.08.040), Discrete Applied Mathematics 156 (2008), 1637–1651, discuss the triangular lower bound for a zero pattern. In [GS73](gs73/binary.pdf#page=3), choosing one newly removed column per strict cut gives such a triangle. The question specific to GS73 is whether a triangle of the entire quotient dimension must exist when only invertible recurrence hits are allowed. [Pages 4–9](gs73/binary.pdf#page=4) give the proposed proof.

## Ordinary outputs and finite geometry in GS72

[The cubic field case](gs72/native.pdf#page=6) recovers the planar Singer difference set description. See Mészáros, Rónyai and Szabó, [Singer difference sets and the projective norm graph](https://page.mi.fu-berlin.de/szabo/PDF/singer.pdf). The product-pairing argument in GS72 also applies to split factors and repeated roots. The recurrence rank statement and representation by a Hankel matrix are derived in the paper.

For basic field facts see Keith Conrad, [Finite Fields](https://kconrad.math.uconn.edu/blurbs/galoistheory/finitefields.pdf). The [variable-polynomial construction](gs72/native.pdf#page=11) uses Dirichlet’s theorem, [MIT 18.785, Lecture 18, Theorem 18.1](https://math.mit.edu/classes/18.785/2021fa/LectureNotes18.pdf), only to guarantee infinitely many primes in one progression. The example at prime 269 can be checked independently of this theorem.

## Comparing recurrences in GS71

[The transfer argument](gs71/universal.pdf#page=6) extends the [golden separation proof](clock-relations/separation.pdf) by multiplying over ordered conjugate pairs. The cubic observation comes from the Vandermonde determinant. The [lower bound](gs71/universal.pdf#page=3) uses the elementary alternating sum of a polynomial on a Boolean cube. The proof is included in full.

The choice of constants comes from Michael’s original BP11 exploration of greedy digit expansions. The [definitions](gs71/model.py) and [comparison](gs71/README.md) are self-contained. The seven recurrences are new test constructions for this study. Priority for the combined statements has not been checked.

## First-hit positions and product settings in GS70

[The clock identity](gs70/clock.pdf#page=3) keeps the term index in the [GS67 hit criterion](gs67/visible.pdf#page=2). The [one-prime reconstruction](gs70/clock.pdf#page=4) uses the repeated differences of parallel edges in a folded cube and its square faces. [The partial folds](wren/folds/results-kinds.md) provide known gaps for calibration. A product constraint on two signs gives the elementary two-factor interaction in a factorial design. The [control](gs70/clock.pdf#page=10) identifies when folding the cube by antipodes hides this interaction.

## Balanced coefficients in GS69

[GS69](gs69/balanced.pdf#page=4) uses the four-sign argument of GS68 to certify exact integer coefficients in a basis of measured groups. The proof of necessity first shows that universal balance forces uniqueness of the nowhere-zero coordinate lines. The count then uses the [affine covering argument in GS59](gs59/depth.pdf#page=7). The [joint reduction](gs62/through.pdf#page=8) works in this basis by elementary elimination and Smith form. The [rotation study](wren/rotation/results.md) uses the same divisibility principle for a different matrix acting on the switches.

## Successive directions in GS68

[GS68](gs68/directions.pdf) uses the [classification in GS67](gs67/visible.pdf#page=8), elementary rank and lifting arguments, and the Smith description of a finite integer cokernel. The large test recovers the [GS59 path](gs59/depth.pdf#page=6) from four-term relations and applies the [GS62 joint reduction](gs62/through.pdf#page=8). The experiments address identifiability on specified tables. Priority has not been established.

## Prime responses in GS67

[GS67](gs67/visible.pdf) uses the [elementary forward reduction](gs57/maximum.pdf#page=3), the common-parity lattice of signs and the [GS66 determinant formula](gs66/gap.pdf#page=9). The set of agreements is the zero set of the lost linear direction. At higher powers, a cyclic quotient gives nested subgroups. The paper proves a comparison bound for the resulting group queries. [Wren’s separate study](wren/members/results.md) varies the number of members. No priority claim is made.

## The gap in GS66

[GS66](gs66/gap.pdf) uses the elementary interval test for subset sums, disjoint pairs of consecutive labels and the description of Smith entries by gcds of minors. The [count of extremal choices](gs66/gap.pdf#page=6) uses ordinary unordered partitions. Both the sign matrix scale and the comparison with earlier paths are specified in the paper. No claim of priority is made for these results.

## Nested balances in GS65

[GS65](gs65/hierarchy.pdf) starts with the GS63 sign matrix. The proof uses a triangular minor, consecutive subset sums and a counting bound on distinct integers. The [panel construction](gs65/hierarchy.pdf#page=11) adapts the single-sign path in GS64. Equal divisions are counted as unordered partitions into two sets of equal sum. The proof is self-contained. Priority for the nested construction has not been established.

## The missing corner in GS64

[GS64](gs64/missing.pdf#page=4) uses the rank of seven columns and their four-bit digit values. The boundary proof works independently of the 143-profile classification. The [cofactor comparison](gs64/missing.pdf#page=6) uses the majority and parity columns of the GS60 and GS62 constructions. The optional search uses the GS62 row adjustments. The [single-sign construction](gs64/missing.pdf#page=9) specifies triangular binary rows with a prescribed primitive cofactor vector. We have not established priority for these constructions.

## Seven balances in GS63

[OEIS A155745](https://oeis.org/A155745) gives 143 classes in dimension seven and lists references including [da Silva, *Recursivity and geometry of the hypercube*](https://www.sciencedirect.com/science/article/pii/S0024379504004562), Linear Algebra and its Applications 397 (2005), 223–233. The [GS63 enumeration](gs63/profiles.py) sorts the absolute values of all eight homogeneous coefficients, including the constant. It reproduces that count and checks the largest primitive sum directly. We make no claim of priority for the count or the maximum.

The [application to GS62](gs63/structure.pdf#page=7) distinguishes the four fixed types from the four added rows. The new exclusion uses the elementary inequalities for an integer times its successor or predecessor, together with a certificate of positive definiteness. The search is separate from the exact verification. The fact that a balance totals 18 follows from the signs alone. No identification with the recurrence multiplier has been proved.

## The common groups in GS62

[GS62](gs62/through.pdf) changes the row and column signs before converting the perturbed Paley matrix to bits. The determinant ratio follows from the rank-one determinant identity. The [digit search](gs62/through.pdf#page=6) uses the cofactor and rounding approach credited under GS60 below. The [recovery calculation](gs62/through.pdf#page=8) combines the GS59 reference theorem with fraction-free elimination and a Schur complement. The exact witnesses and the bounds on extensions can be checked without the search or an asymptotic result.

## The finite exclusion in GS61

[GS61](gs61/ceiling.pdf) uses the explicit permutation, primitive cofactor vector and known determinant witness of GS60. It requires no asymptotic input. The proof combines the Smith form for an integer matrix of full row rank, Hadamard orthogonality and exact comparisons of distances. [Verification](VERIFICATION.md#gs61-proof-and-verification) records the two computations and the scope of the Lean checks.

## Prescribed determinants and GS60

Jitendra Prajapati’s [Positive discrepancy and the denominators of binary matrices](https://arxiv.org/abs/2612.28495), posted 16 December 2026, supplied the key idea of using a large primitive cofactor vector and reducing an integer solution by combinations of rows. See [Lemmas 4.1 and 5.1](https://arxiv.org/pdf/2612.28495#page=7). The finite witness in GS60 uses a specified permutation of sign changes, a majority column and a four-row construction.

[Theorem 5.2](https://arxiv.org/pdf/2612.28495#page=10) controls both the determinant and a denominator in a solution of a binary linear system. That denominator forces the last Smith entry to contain the full determinant. [GS60 page 12](gs60/concentration.pdf#page=12) applies it to powers of three to obtain the second term of the maximum depth and a sublinear error estimate. The explicit bounds and experiments at 401 switches are verified separately. This is a targeted comparison with a preprint.

## Finite reconstruction in GS59

The lower bound on [GS59 page 7](gs59/depth.pdf#page=7) is the ternary case of the classical covering bound of Jamison and Brouwer–Schrijver. [The blocking number of an affine space](https://ir.cwi.nl/pub/9858/9858D.pdf) describes the prior result and a polynomial argument. The reference construction here requires sign vectors and recovers coordinate lines.

[Shah’s paper on prescribed binary determinants](https://arxiv.org/abs/2006.04701) studies intervals of attainable integer values. GS59 also controls the distribution of factors of three among individual Smith entries. The linked block on page 12 uses ordinary point and hyperplane incidence in finite projective space.

The prime experiment on [page 14](gs59/depth.pdf#page=14) uses Chebotarev for a fixed extension, prime ideals in a ray class and the density of degree-one primes. See Sutherland’s MIT notes, [Lecture 28](https://math.mit.edu/classes/18.785/2021fa/LectureNotes28.pdf#page=7) and [Lecture 21](https://math.mit.edu/classes/18.785/2021fa/LectureNotes21.pdf#page=7).

## Panel frequencies in GS58

The modular counting step on [GS58 pages 5–6](gs58/frequency.pdf#page=5) uses Smith normal form. [Kamiya, Takemura and Terao, section 2.1](https://arxiv.org/pdf/math/0703904#page=4) give the standard counting argument for integral maps modulo a positive integer. GS58 combines that step with the distribution at three from GS57, derives the relative frequencies of individual assignments and asks which invariants can be reconstructed from them.

## Prime distribution in GS57

The arithmetic question asks for simultaneous divisibility decisions, including every prescribed miss. The proposed argument on [pages 3–7](gs57/maximum.pdf#page=3) combines a lift from modulus m to 6m, a Kummer calculation in the golden ratio field and finite Chebotarev counts. For context on related index problems see [Järviniemi and Perucca, Theorem 4.1](https://arxiv.org/pdf/2202.11329#page=8).

The only varying-field estimate in GS57 uses [Grenié and Molteni, Theorem 1.1](https://arxiv.org/pdf/1312.4463#page=2) under the Dedekind zeta zero hypothesis. The paper invokes the [pinned formal statement](https://github.com/openai/math/blob/0a7d702ba75db81ba09de7600adeefcd637588c1/lean/OAI/NumberTheory/ExtendedRiemannHypothesis/FormalConjectures.lean#L221-L262). [Sutherland’s verification record](https://math.mit.edu/~drew/erh/) documents the external formal checks. [GS57, page 13](gs57/maximum.pdf#page=13) explains how the authors apply it to the analytic estimate. The [local audit](gs57/audit/README.md) covers the proof export separately.

## The local test

The agreement of the three ways of computing the opposite corner from four seeds is **consistency around the cube**, also called **3D consistency**. This is part of the study of multidimensional consistency of quadrilateral equations. See [V. E. Adler, Quad-equations, §1](https://home.itp.ac.ru/~adler/E/e.pdf#page=358) and [J. Atkinson, Linear quadrilateral lattice equations and multidimensional consistency, §2](https://arxiv.org/pdf/0903.4428#page=2). Atkinson works over the complex numbers with opposite faces carrying the same equation. GS56 begins with individual three-symbol tables on each face.

## The tree

On page 6 the set of surviving binary masks has d + 1 members, with each pair of coordinates missing one combination. This is a **maximum class of VC dimension one**. Joining masks that differ in a single coordinate gives its **one-inclusion graph**. The tree with one edge per coordinate is a known characterization. See [B. I. P. Rubinstein, P. L. Bartlett and J. H. Rubinstein, Lemma 36](https://www.bipr.net/papers/RBR07-JCSS.pdf#page=24). The VC dimension here belongs to the binary masks used to express solutions on the lift. The ternary patterns are a different set.

There are two distinct maxima. Every tree in GS56 attains the binary bound d + 1 before folding. Only the star with its leaves marked retains d independent coefficients after folding. The latter is the maximum that distinguishes the arithmetic family.

## The diagonal and the recovered pattern space

Once the ordinary parallelogram relation holds in consistent names on the lift, the assignments are the standard affine cubes of the **one-step nilspace** on the additive group of the field with three elements. Diagonal restrictions are examples of composing with cube morphisms. See [P. Candela, §1.1](https://arxiv.org/pdf/1601.03693#page=4) and [Propositions 2.1.2–3](https://arxiv.org/pdf/1601.03693#page=8). GS56 starts earlier, with the names and even the equations unknown, and also compares two lifts of the same four groups.

The recovered full words in the chart whose last sign is positive form the **degree-one affine Cartesian evaluation code** on the product of d − 1 copies of {0,1} over the field with three elements. See [H. H. López, C. Rentería-Márquez and R. H. Villarreal, Affine Cartesian codes, §1](https://arxiv.org/pdf/1202.0085#page=1). Fix the last sign at +1 and substitute sᵢ = 1 − 2xᵢ for the others. This gives exactly the functions of the form

> u(x) ≡ a₀ + Σ aᵢxᵢ (mod 3), summing over i from 1 to d − 1.

The same set in homogeneous sign coordinates is a [degree-one evaluation code on a projective torus](https://arxiv.org/abs/1009.4966), since the only nonzero scalars are 1 and −1.

A nonzero difference with a nonconstant coefficient is nonzero at least once on each pair along that direction. A nonzero constant is nonzero everywhere. A single bit attains the half-distance bound. Thus distinct patterns differ in at least half the groups. This counts group answers, one ternary symbol each.

| Factors | Groups | Independent ternary coefficients | Full patterns | Minimum differing groups |
|---|---:|---:|---:|---:|
| 5 | 16 | 5 | 243 | 8 |
| 6 | 32 | 6 | 729 | 16 |
| 7 | 64 | 7 | 2,187 | 32 |

[The code check](check_bridge.py) generates all affine words from each set of recovered maps and compares their anonymous sources with the later observations. This reuses the same data.

## What remains to compare

The specific result to investigate for prior work is the passage from anonymous ternary face laws to the marked tree on the antipodal quotient, together with the eight-group criterion forcing the negative star and its recovery from recurrence data. Finding the known tree characterization or the name of the final code alone does not settle that question.
