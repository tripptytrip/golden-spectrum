# Golden Spectrum

## GS59 · How deep can finite observations see?

**402 selected primes revealed a factor of 3⁵¹² in the relationships between groups of sequences.** The largest testing prime was 449,299. The recovered power has 245 digits.

A prime gives one of three answers at each group in the experiment. We hide the primes, scramble the member names independently in each group and keep track of which answers came together. With 800 reference groups we can recover the sign coordinates of the other groups and calculate their integer invariants.

[**Read GS59**](gs59/depth.pdf) · [**Try the offline explorer**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.4.0/explore.html) · [Run the decoder](gs59/README.md#reproduce-from-this-folder) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

| Two panels sharing 399 of 401 groups | Exponents of three above zero | Largest power |
|---|---|---|
| Separate | 74, 78, 360 | 3³⁶⁰ |
| Linked by two sign changes | 512 | **3⁵¹²** |

Both panels have the same absolute determinant. The **depth** measures how many factors of three occur together in a single entry of the Smith normal form. These powers describe the panels. Each individual measurement still has only three possible answers.

The [planned tests](gs59/data/score.txt) recovered all 129 panels, including single depths from 1 to 100. The comparison above came later. At 401 switches we now have [lower and upper bounds](gs59/depth.pdf#page=13) of **512 and 841** for the maximum possible depth.

An isolated frequency table gives much weaker evidence in our nine-group example. The [scan through one billion](gs59/depth.pdf#page=5) picked up five exceptional answers at depth one and none at depth two. The statistical model and the finite reconstruction have [different assumptions](VERIFICATION.md#gs59-proof-and-verification).

> **Research status** · AI-assisted working paper for independent review. The reconstruction uses known group boundaries, a designated reference subset and exact joint observations. [Five Lean declarations](gs59/lean/Reference.lean) check one step. The existence proof on page 14 lets us choose the catalogue.

## GS58 · Why one pattern stands out

**Two primes agree on four choices. Their fifth choice tells us whether they reach the other eleven groups.** In a catalogue of 48 recurrence sequences arranged in 16 groups of three, consider the five neighbours of group 14. A prime reaches a sequence when it divides any term.

| Prime | Group 15 | Group 12 | Group 10 | Group 6 | Group 1 | Groups reached |
|---:|---:|---:|---:|---:|---:|---:|
| 919 | 2 | 2 | 1 | 0 | 0 | **5** |
| 13,339 | 2 | 2 | 1 | 0 | 2 | **16** |

The entries name the chosen members. Add the first four and subtract the last, which is written in the opposite orientation. The sums are 5 and 3. A multiple of three forces all sixteen groups to be reached. Otherwise the prime stops at the five neighbours. This rule applies whenever a prime chooses exactly one member in each of the five neighbours of a single centre, with signs set by the orientation.

[**Read GS58**](gs58/frequency.pdf) · [**Try the five answers offline**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.3.0/explore.html) · [Data and code](gs58/README.md) · [Proof in Lean of the finite rule](gs58/lean/Neighbours.lean) · [Progress](PROGRESS.md)

The scan through 250 million found **8,674 five-only cases among 94,996,258 eligible prime–centre pairs** across four catalogues. That is 91.31 per million, against a limiting prediction of 91.48. The frequency argument uses GS57's analytic input. The finite five-or-sixteen rule follows directly from the congruences.

There is another way to recognise the preferred word. Keep only the tests selecting four sources and count repeated observations. Even with the labels erased, the most frequently selected third of the rows recovered the preferred word at all 12 checkpoints. Counting each distinct set once failed in all four catalogues at the final cutoff. [Why repetitions matter](gs58/frequency.pdf#page=10)

## GS57 · Do primes attain the maximum?

**Every allowed pattern gets infinitely many prime witnesses.** That is the main claim of GS57. For every admissible catalogue with d ≥ 5 factors, GS57 argues that primes realise all **3ᵈ full patterns**. Each pattern occurs for a positive proportion of primes. Even the tests that select just four sources recover the entire family.

[**Read the 14-page paper**](gs57/maximum.pdf) · [**Download the interactive explorer**](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.2.0/explore.html) · [Evidence and code](gs57/README.md) · [Progress](PROGRESS.md) · [Latest release](https://github.com/tripptytrip/golden-spectrum/releases/latest)

> **Research status** · AI-assisted working paper for independent review. The argument uses a [Dedekind zeta result](https://math.mit.edu/~drew/erh/) in the estimate on page 7. Six Lean lemmas check the arithmetic reduction and the final sums. The proof as a whole awaits independent review. [Scope and dependencies](VERIFICATION.md#gs57-proof-and-verification)

### What does one prime tell us?

A **source** is a sequence of numbers. If two consecutive terms are *a* and *b*, the next is **18b − a**. A prime selects a source if it divides any term.

With five factors, the 48 sources form 16 groups of three. Each additional factor doubles the number of groups. A **full pattern** picks one member in every group.

Here are two actual primes in a five-factor catalogue. The first selects just four sources. The second makes exactly those choices and continues across the other twelve groups. A dash means the prime misses the whole group. Zero is a member name.

![Prime 101,346,499 selects members 2, 0, 0 and 1 only. Prime 514,711 repeats those four choices across all 16 groups.](witnesses.svg)

The first four groups form a square. Opposite corners have equal sums modulo three. The sums are 2 + 1 and 0 + 0, which both leave a remainder of zero when divided by three. On each such square any three choices determine the fourth. The complete collection of four-source tests lets us recover the groups, find the squares and reconstruct **all** full patterns, even after the original names have been erased. [Check the example](gs57/data/example.txt) · [See the reconstruction](gs57/maximum.pdf#page=9)

### One pattern gets an extra share

Let R = 3ᵈ be the number of full patterns. Among primes that give a full pattern, the limiting share is **9R / (10R − 1)** for the all-zero pattern and **1 / (10R − 1)** for each other pattern.

At eight factors, that makes the zero pattern **59,049 times as frequent** as any particular alternative in the limit. [Derivation on page 11](gs57/maximum.pdf#page=11)

We scanned through 150 million using four disjoint lists of factors. The table compares the observed fraction of full responses selecting member zero everywhere with the proposed limit.

| Factors | Full patterns seen / predicted | Observed zero share | Limiting zero share |
|---:|---:|---:|---:|
| 5 | 243 / 243 | 90.0414% | 90.0371% |
| 6 | 729 / 729 | 90.0062% | 90.0123% |
| 7 | 2,187 / 2,187 | 90.0016% | 90.0041% |
| 8 | 6,561 / 6,561 | 90.0049% | 90.0014% |

All **9,720** full patterns appeared across the four catalogues. The five-factor scan reached just 3,721 of the 12,420 possible four-source sets. The proof gives no deadline for the first occurrence. [Study plan](gs57/plan.md) · [All counts](gs57/data/summary.txt) · [First witnesses](gs57/data/words.csv)

### Why a tree appears

[GS56](gs56/local.pdf#page=4) classifies compatible square equations by trees with named edges and one colour marked. Each filled vertex contributes one independent choice among three answers.

![Three seven-edge trees. The centre of a star gives three patterns, a path gives 81, and all the leaves of a star give 2,187.](trees.svg)

All three trees pass the ordinary cube test. A stronger condition on diagonal rectangles forces the star with its leaves marked when the supports are known. GS57 addresses [the original arithmetic question](HYPOTHESIS.md) of why primes supply the required tests and attain that maximum. [Related work](REFERENCES.md) connects this to multidimensional consistency, VC theory, one-step nilspaces and affine Cartesian codes.

### Read the six studies

| Study | Question | Files |
|---|---|---|
| **GS59** | How far into the powers of three can finite observations reach? | [Paper](gs59/depth.pdf) · [Methods](gs59/README.md) · [Masked answers](gs59/data/extra401.json) |
| **GS58** | What frequencies distinguish the preferred pattern? What do five nearby choices determine? | [Paper](gs58/frequency.pdf) · [Methods](gs58/README.md) · [Counts](gs58/data/neighbours.csv) |
| **GS57** | Why should every admissible catalogue attain the maximum? How frequently does each pattern occur? | [Paper](gs57/maximum.pdf) · [Methods](gs57/README.md) · [Lean](gs57/lean/Realisation.lean) |
| **GS56** | Which local equations determine the global space? | [Paper](gs56/local.pdf) · [Methods](gs56/README.md) · [Validation](gs56/data/validation.json) |
| **GS55** | After removing every full observation, do four positive answers suffice? | [Paper](gs55/four.pdf) · [Methods](gs55/README.md) · [65,610 witnesses](gs55/data/complete.txt) |
| **GS54** | How much geometry can anonymous intersections recover? When can pairwise counts mislead us? | [Paper](gs54/relations.pdf) · [Data and methods](gs54/README.md) |

Download the [complete ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.4.0/golden-spectrum-v0.4.0.zip), extract it and open **gs59/explore.html** in a browser. Remove a test and watch the rank change. All six studies work offline. Each explorer links to the corresponding paper in its own folder.

### Separate checks by Wren

[Wren’s research](wren/README.md) studies how to read a pattern directly from a prime. A [separate calculation](wren/gs56-check/results.md) agreed with the 16 checked statements on GS56 pages 4–7 and all 59,049 ten-factor witnesses in GS55. It also matched the remaining 6,531 eight-factor witnesses after fixing sign conventions on 30. Wren also reports [40 checks of selected GS57 claims](wren/gs57-check/results.md), including the reduction and the independence argument. The analytic estimate on GS57 page 7 and the GS58 and GS59 proofs remain outside those checks.

### Reproduce the results

On Linux with Python 3.10 or newer, Bash and GNU core utilities, run the following from the repository root. Python uses only the standard library. Leave assertions enabled.

~~~sh
bash verify.sh --quick
~~~

This checks the study manifests, earlier reconstructions, the GS57 summaries and diagram, the GS58 panel counts and probability calculations, and the GS59 finite reconstructions. For the new study alone, install g++ with C++20 support and run `bash gs59/replay.sh`. For the full series allow about 1.5 GB of available memory for the largest search.

~~~sh
bash verify.sh --full
bash verify.sh --search
~~~

Full mode regenerates prime observations and checks witnesses against recurrence terms. Search mode repeats the two GS55 witness searches as well. The [GS59 Lean checks](gs59/README.md#formal-and-other-checks), [GS58 Lean checks](gs58/README.md#scope-and-formal-checks) and [GS57 Lean and external proof checks](VERIFICATION.md#gs57-proof-and-verification) run separately.

### Authorship and review

Michael ([tripptytrip](https://github.com/tripptytrip)) directed the research and its questions. **Rowan** is the name used in these notes for the OpenAI assistant that helped develop the arguments, write and run the software, analyse the results and draft the papers. A second AI assistant, **Wren** (Claude, Anthropic), produced the work under [wren/](wren/PROVENANCE.md). Independent human review and a comprehensive priority search remain open.

Please report counterexamples, relevant earlier work or replications in [Issues](https://github.com/tripptytrip/golden-spectrum/issues). Include a page or file reference and, for a numerical discrepancy, the command and observed output. [Citation metadata](CITATION.cff) · [Font licence notices for GS54–56](gs56/fonts/licenses.txt). This version does not assign a new project-wide licence.
