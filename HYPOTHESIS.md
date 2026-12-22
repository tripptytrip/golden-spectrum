# The arithmetic hypothesis and the GS57 argument

[Golden Spectrum](README.md) · [GS57 proof](gs57/maximum.pdf) · [GS56 classification](gs56/local.pdf) · [Original v0.1.0 formulation](https://github.com/tripptytrip/golden-spectrum/blob/v0.1.0/HYPOTHESIS.md) · [Related work](REFERENCES.md)

**Update in v0.2.0** · [GS57](gs57/README.md) presents a proposed proof of both statements below and derives the limiting shares of individual full words. [Pages 2–7](gs57/maximum.pdf#page=2) argue that every allowed signed cyclic test occurs for a positive proportion of primes. [Pages 8–10](gs57/maximum.pdf#page=8) apply that fact to the full patterns and four-source reconstruction. The argument relies on an [external analytic input](gs57/audit/README.md). Independent review remains open.

**Original hypothesis.** In every admissible catalogue of this recurrence, the tests that accept exactly four sources contain enough information to recover the ternary geometry. The primes that accept one third of the sources realise every full pattern of that geometry.

The first release left arithmetic realisation across catalogues open. Once the requisite incidence data are present, the four descriptions below have explicit mathematical connections.

## A precise version

Choose d distinct odd primes, with d ≥ 5. Each prime qᵢ must satisfy qᵢ ≡ ±1 (mod 5). For each, choose an integral generator πᵢ = tᵢ + rᵢ√5 with |tᵢ² − 5rᵢ²| = qᵢ. Use the cubic catalogue construction on [page 17](gs56/local.pdf#page=17), including the three member multipliers and primitive reflected starts. The primes qᵢ define the catalogue. A separate prime p selects a source when p divides at least one term. The recurrence takes consecutive terms a and b to the next term 18b − a.

There are n = 2⁽ᵈ⁻¹⁾ groups. Each group is a sign vector up to overall reversal. It contains three sources. In the arithmetic coordinates the labels satisfy [s, u] = [−s, −u] with u taken modulo three. Define Pₖ to be the family of distinct sets of exactly k sources accepted by a prime, over **all** testing primes. Forget the testing prime and multiplicity, keeping common anonymous row identities.

We propose both statements for each fixed catalogue.

1. **Recovery from four answers.** The family P₄ identifies the partition into triples and the folded cube up to their natural symmetries. For every partition of the directions into three nonempty blocks, fix the relative signs inside each block and vary whole blocks. On the four resulting groups, all 27 allowed choices occur in P₄. In a consistent lift, their four members obey a + e ≡ b + c (mod 3).
2. **Realisation of full patterns.** The family Pₙ consists of all 3ᵈ choices u = w · s (mod 3), where w ranges over the d-component vectors with entries 0, 1 or 2. Every coefficient vector has at least one prime witness. With the last sign positive, these are the evaluations of all affine functions of d − 1 binary variables over the field of three elements.

Here identifying the geometry means that any other admissible labelling of the same anonymous family yields the same groups and adjacencies on the rows. A direction need not come with its original prime name. The original question did not ask when a pattern first appears or how often it occurs. GS57 addresses limiting frequencies while leaving first occurrences open.

## Where the four areas enter

| Area | Role in the argument | Important distinction |
|---|---|---|
| Multidimensional consistency | Complete three corners of a square and require all three routes across a cube to agree. | Many systems satisfy this local test. |
| VC theory | On the ordinary cube the binary masks of the allowed sign functions form a maximum class of VC dimension one. Its one-inclusion graph is a tree. | The masks are binary. The answers at the vertices are ternary. |
| Nilspace theory | After the diagonal test, the lifted answers are standard affine cubes on the additive group of order three. Restricting along a diagonal is a cube morphism. | This description applies after coherent names are recovered on the lift. |
| Coding theory | Opposite lifts must carry opposite answers. This leaves a degree-one affine Cartesian code over the field of three elements. | The code describes the whole set of possible words. It does not assign a given prime to a word. |

Every compatible tree attains the same binary bound of d + 1 masks. Only the star with all leaves marked keeps d independent ternary coefficients after folding. The diagonal theorem assumes the rectangle supports are known and checks **every** cube completion. An incomplete prime sample need not exhibit every completion.

## What the first release established

* **An inclusion.** The [recurrence calculation](gs56/local.pdf#page=17) and [doubling argument](gs56/local.pdf#page=2) force every one-third response to have the stated form. This leaves the opposite inclusion as an existence problem.
* **A combinatorial implication.** [GS55, pp. 7–9](gs55/four.pdf#page=7) proves recovery in the complete abstract cyclic model. [Page 10](gs55/four.pdf#page=10) describes a conditional approach to prime witnesses with distribution and tail assumptions. The first release stopped at those assumptions. GS57 gives a separate argument for the transfer, including the tail estimate.
* **Finite arithmetic checks.** In GS56, the five-, six- and seven-factor predictions matched the later sets in both directions. The [direct witnesses in GS55](gs55/data/complete.txt) cover all full patterns for eight and ten factors. The five-factor panel through 100 million identifies all 100 rectangle laws. Unique identification can happen while some allowed entries are still absent.
* **A limitation.** At seven factors through 100 million the sample met just 2,361 of 4,816 rectangle supports. Inference from incomplete data and exhaustive observation of all possible witnesses are different claims.

## How to scrutinise the new argument

See the [review priorities](PROGRESS.md#priorities-for-review) and the [scope of the checks](VERIFICATION.md#gs57-proof-and-verification).

A catalogue for which an affine word or an allowed rectangle entry is provably impossible would refute the corresponding statement. A proof that even the whole family P₄ admits two inequivalent groupings would also refute the first statement. Missing a witness below a chosen numerical bound shows only that the bound or search was insufficient.

For an independent test, choose a disjoint list of admissible factors, record the list, generator convention and cutoff before scanning, reconstruct from the four-answer panel, and freeze the resulting full patterns. Check them on a separate prime interval using recurrence starts. Report any ambiguity, extra response or missing witness separately. The [GS56 plan](gs56/plan.md), [prediction record](gs56/before-later.md) and [checks](gs56/README.md) show the procedure and its exploratory changes.
