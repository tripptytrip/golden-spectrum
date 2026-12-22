# How prime arithmetic could link the four structures

[Golden Spectrum](README.md) · [Main paper, especially pp. 2, 6–10 and 17–19](gs56/local.pdf) · [Related work](REFERENCES.md)

**Working hypothesis.** In every admissible catalogue of this recurrence, the tests that accept exactly four sources contain enough information to recover the ternary geometry. The primes that accept one third of the sources realise every full pattern of that geometry.

The conjectural step is arithmetic realisation across catalogues. Once the requisite incidence data are present, the four descriptions below have explicit mathematical connections.

## A precise version

Fix $d\geq 5$ distinct odd primes $q_i\equiv\pm1\pmod5$. For each choose an integral generator $\pi_i=t_i+r_i\sqrt5$ with $|t_i^2-5r_i^2|=q_i$. Use the cubic catalogue construction on [page 17](gs56/local.pdf#page=17), including the three member multipliers and primitive reflected starts. The $q_i$ define the catalogue. A separate prime $p$ tests every source for divisibility of some term of its recurrence $v_{j+2}=18v_{j+1}-v_j$.

Each of the $n=2^{d-1}$ groups is a sign vector up to overall reversal. It contains three sources. In the arithmetic coordinates the labels satisfy $[s,u]=[-s,-u]$ with $u$ taken modulo three. Define $P_k$ to be the family of distinct sets of exactly $k$ sources accepted by a prime, over **all** testing primes. Forget the testing prime and multiplicity, keeping common anonymous row identities.

We propose both statements for each fixed catalogue.

1. **Recovery from four answers.** The family $P_4$ identifies the partition into triples and the folded cube up to their natural symmetries. For every partition of the directions into three nonempty blocks, fix the relative signs inside each block and vary whole blocks. On the four resulting groups, all 27 allowed choices occur in $P_4$. In a consistent lift, their four members obey $a+e=b+c\pmod3$.
2. **Realisation of full patterns.** The family $P_n$ consists of all $3^d$ choices $u=w\cdot s$ for $w\in\mathbb F_3^d$. Every coefficient vector has at least one prime witness. In the chart with the last sign positive these are the evaluations of all affine functions on $\{0,1\}^{d-1}$.

Here identifying the geometry means that any other admissible labelling of the same anonymous family yields the same groups and adjacencies on the rows. A direction need not come with its original prime name. This formulation also leaves the first occurrence and frequency of a pattern open.

## Where the four areas enter

| Area | Role in the argument | Important distinction |
|---|---|---|
| Multidimensional consistency | Complete three corners of a square and require all three routes across a cube to agree. | Many systems satisfy this local test. |
| VC theory | On the ordinary cube the binary masks of the allowed sign functions form a maximum class of VC dimension one. Its one-inclusion graph is a tree. | The masks are binary. The answers at the vertices are ternary. |
| Nilspace theory | After the diagonal test, the lifted answers are standard affine cubes on the additive group of order three. Restricting along a diagonal is a cube morphism. | This description applies after coherent names are recovered on the lift. |
| Coding theory | Opposite lifts must carry opposite answers. This leaves a degree-one affine Cartesian code over the field of three elements. | The code describes the whole set of possible words. It does not assign a given prime to a word. |

Every compatible tree attains the same binary bound of $d+1$ masks. Only the star with all leaves marked keeps $d$ independent ternary coefficients after folding. The diagonal theorem assumes the rectangle supports are known and checks **every** cube completion. An incomplete prime sample need not exhibit every completion.

## What the evidence establishes

* **An inclusion.** The [recurrence calculation](gs56/local.pdf#page=17) and [doubling argument](gs56/local.pdf#page=2) force every one-third response to have the stated form. This leaves the opposite inclusion as an existence problem.
* **A combinatorial implication.** [GS55, pp. 7–9](gs55/four.pdf#page=7) proves recovery in the complete abstract cyclic model. [Page 10](gs55/four.pdf#page=10) describes a conditional approach to prime witnesses with distribution and tail assumptions. Those assumptions are outside this release. No unconditional transfer to all factor lists is claimed.
* **Finite arithmetic checks.** In GS56, the five-, six- and seven-factor predictions matched the later sets in both directions. The [direct witnesses in GS55](gs55/data/complete.txt) cover all full patterns for eight and ten factors. The five-factor panel through 100 million identifies all 100 rectangle laws. Unique identification can happen while some allowed entries are still absent.
* **A limitation.** At seven factors through 100 million the sample met just 2,361 of 4,816 rectangle supports. Inference from incomplete data and exhaustive observation of all possible witnesses are different claims.

## What would change our view?

A catalogue for which an affine word or an allowed rectangle entry is provably impossible would refute the corresponding statement. A proof that even the whole family $P_4$ admits two inequivalent groupings would also refute the first statement. Missing a witness below a chosen numerical bound shows only that the bound or search was insufficient.

For an independent test, choose a disjoint list of admissible factors, record the list, generator convention and cutoff before scanning, reconstruct from the four-answer panel, and freeze the resulting full patterns. Check them on a separate prime interval using recurrence starts. Report any ambiguity, extra response or missing witness separately. The [GS56 plan](gs56/plan.md), [prediction record](gs56/before-later.md) and [checks](gs56/README.md) show the procedure and its exploratory changes.
