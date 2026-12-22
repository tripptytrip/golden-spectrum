# GS55 · The missing third

[Golden Spectrum](../README.md) · AI-assisted working paper · 22 December 2026 · [Interactive experiment and prime lookup](explore.html) · [Twelve-page proof](four.pdf) · [Full witness list](data/complete.txt) · [Exact results](data/results.json) · [Local plan](plan.md)

[GS54](../gs54/README.md) found a rule among the primes selecting one third of a recurrence catalogue. Here we remove **every test of that size** and recover the missing geometry from other relationships. A yes means that a prime divides some term of a source. The reconstruction sees subsets of anonymous rows. It uses the structural assumptions of the [GS35 incidence model](../gs56/local.pdf#page=17).

## The gap in GS54 is closed for two catalogues

Every one of the 59,049 possible one-third patterns on the [GS14](inputs/catalog.csv) sources occurs for a prime. The same holds for all 6,561 patterns in a new eight-factor catalogue. We list one verified prime per pattern. The largest witnesses are 1,150,596,991 and 117,315,379. Other primes may give earlier occurrences.

Any two different patterns determine a unique third. In each group of three keep a common choice and otherwise use the remaining member. This gives exactly 581,120,892 unordered triples of patterns at ten factors, the affine lines over the field with three elements. The lookup returns a prime for the combined pattern. It does not derive the prime value by applying arithmetic to the original two primes.

## How little does reconstruction need?

| Observations | Ten factors | Eight different factors |
|---|---:|---:|
| Sources | 1,536 | 384 |
| First sufficient prime cutoff after deleting one-third tests | 91,099 | 56,809 |
| Last indistinguishable source IDs | 1,466 and 1,467 | 209 and 210 |
| Triples recovered | 512 | 128 |
| Edges recovered using odd-sized sets in the sparse experiment | 2,560 | 512 |
| Distinct withheld patterns accepted by both reconstructions | 680 of 680 | 646 of 646 |

The first experiment uses half-size sets to recover the groups, then smaller sets to recover the sign changes. A final linear calculation matches the three members across groups. Each cutoff is sharp for identifying the missing pattern space in chronological prime prefixes. Earlier, a swap of the last two indistinguishable rows would change that space.

The second experiment discards all tests with at least one sixth positive answers and every test with a count divisible by three. It uses all remaining primes through five million. A triangle argument recovers the groups. An odd support cannot contain adjacent groups because a single sign flip would pair off all its members. Enough such absences reveal the graph. Each method was checked against the entire model algebraically and against the interval from just above 21 million through 22 million. These are membership checks. The new prime's response is supplied for evaluation.

## The four-positive theorem

In the abstract signed cyclic model with at least five factors, the complete collection of tests accepting exactly four sources determines the missing space. Even the complete collection accepting at most three leaves freedom to swap members independently. Four counts the positive answers **per test**. A single observation is insufficient.

The underlying local rule is that opposite corners of a square have equal sums modulo three in consistently oriented coordinates. The complete four-positive system and the one-third system have the same group of symmetries, of order 6ᵈ d!. This concerns the complete model. A finite sample of primes can distinguish more labels.

We verified sufficient panels of actual four-positive primes at five and six factors. All 40 folded squares at five factors have witnesses for all 27 locally allowed assignments. Try [the first square](data/square.csv). The general transfer to arbitrary admissible cubic catalogues on page 10 is conditional on the earlier [distribution inputs discussed in GS55](four.pdf#page=10). No such input is needed for the finite certificates. Independent replication of this work remains open.

## Verification

Run from this folder on a system with Python 3.10+, Bash and GNU utilities. The larger checks use g++ with C++20. Python uses only the standard library. The files include the GS14 catalogue and GS35 generator.

```sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --witnesses
bash replay.sh
bash replay.sh --search
```

Each longer command includes the preceding checks. The quick option runs all six reconstructions and the 40 squares. The witness option also verifies all 65,610 primes and 93,218,688 source answers from recurrence starts. The default adds fresh observations and verifies the finite panels. The search option additionally repeats the searches that selected the witnesses. The full search replay took about 75 seconds locally on one CPU core.

- [geometry.py](geometry.py), [four.py](four.py) and [members.py](members.py) implement the anonymous reconstruction. [audit.py](audit.py) opens the original row key afterwards. [squares.py](squares.py) fills the 16-group patterns from 5 member choices using the observed squares.
- [observe.cpp](observe.cpp) regenerates both main catalogues. [direct.cpp](direct.cpp) checks membership by a projective recurrence orbit. [check_four.py](check_four.py) checks the selected four-positive witnesses by the characteristic polynomial. [complete.cpp](complete.cpp) finds representatives for every word and [all_terms.cpp](all_terms.cpp) checks them directly. [starts.py](starts.py) supplies reflected initial terms.
- [data/complete.txt](data/complete.txt) gives the number of factors, a zero-based integer encoding the word and the prime witness, separated by spaces. Write the code in base three padded to the indicated width. Read coefficients from left to right with the last sign fixed positive. The page can export either table with one column per coefficient.
- Files ending in `.txt.gz` hold one hexadecimal yes mask per line, least significant bit first in row numbering. Matching `.primes` files contain prime labels. Row keys map the zero-based catalogue index to the shuffled index. The `stats` files give dimension, lower and upper bounds, prime count, one-third count, sparse count and emitted record count.
- Rebuild the offline page with `python3 build.py`, or the paper with two passes of `pdflatex four.tex`. Optional interface checks use `node browser.cjs` with Playwright Core and Chrome. Set `CHROME` for an alternative executable.

## Next question

Can local intersection and square-completion rules alone certify that an unfamiliar collection of four-element sets has this geometry? In particular, can we recognise when apparently consistent squares fail to fit together globally?
