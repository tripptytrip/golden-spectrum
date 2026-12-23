# GS68 · Successive directions from prime agreements

[14-page paper](directions.pdf) · [Interactive comparison](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.13.0/explore.html) · [Study ZIP](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.13.0/gs68.zip)

**Seven primes show six successive layers.** A different set of sixteen complete primes recovers all six directions from equality alone, given the positions of a panel. The decoder receives no prime numbers, member names or sign coordinates.

| Prime | Groups reached | Agrees with 19 | Differs from 19 |
|---:|---:|---:|---:|
| 19 | 16,384 | 16,384 | 0 |
| 811 | 16,384 | 5,464 | 10,920 |
| 919 | 5,464 | 1,822 | 3,642 |
| 21,871 | 1,822 | 608 | 1,214 |
| 2,659,879 | 608 | 205 | 403 |
| 18,445,159 | 205 | 60 | 145 |
| 101,419,939 | 60 | 25 | 35 |

A prime chooses a member of a group when it divides a term of that sequence. A miss means it divides no term of any member. Each next prime in the table reaches exactly the groups where its predecessor agrees with 19. We **deliberately chose the catalogue** to produce a chain. This establishes existence. It gives no estimate of how common such chains are.

## What survives erasure

* [Pair totals](directions.pdf#page=4) recover the order up to the first pair and give every layer size, assuming a complete chain with every layer represented. Joint misses never count. Two tables in the paper show why counts cannot certify this condition on their own.
* Keeping each group's equality classes and misses locates the layers. Using only [spanning full responses](directions.pdf#page=5) and panel positions can recover the quotient coordinate itself. Each four-term equation detected modulo three holds over the integers. If enough independent equations are found, the [lifting argument](directions.pdf#page=6) works to arbitrary depth. A common unit is unidentifiable. Its effect on the successive directions is one shared sign in fixed local orientations.
* [Six actual layers](data/six.txt) were reconstructed after withholding all seven rows above. We compared the six predicted directions with the recorded changes from prime 19. All 98,304 corrections and misses match with one shared sign. A new prime can choose either sign at its level.
* [At 401 switches](data/large.txt), the first 552 measured groups supplied one equation too few. With 699 groups the certificate passed. The eleven GS66 panels from depth one through eleven were decoded without reconstructing the switches.
* [The GS62 experiment](data/long.txt) uses a separate method. It finds all 800 unmarked reference groups among 4,533 by their relationships, reconstructs the signs internally and recovers the deepest coordinate modulo 3 to the power 833. Only the first seven layers are visible on individual measured groups. [Signed combinations of four groups](directions.pdf#page=13) reveal all 833. The weights 1, 2, 4, 8 reappear as the unique minimum for the first two quartets up to overall sign. The search bound was motivated by the earlier design.

## Reproduce

On Linux with Bash, GNU core utilities, Python 3.10 or newer and assertions enabled, run the following in this folder. All modes except quick also require g++ with C++20 support.

~~~sh
sha256sum --check --quiet SHA256SUMS
bash replay.sh --quick
bash replay.sh --decode
bash replay.sh
bash replay.sh --search
~~~

* Quick checks the six layers, two counterexamples, both earlier GS67 panels, the 699-group construction and all 833 saved arithmetic identities. It rebuilds the offline demonstration.
* Decode also runs the unmarked path discovery and long reconstruction, including the minimum weight check. [prefix.cpp](prefix.cpp) screens pairs on the first 24 differences. All candidate relations are rechecked on the full tests in [long.py](long.py).
* Default mode also regenerates the [23 new records](data/answers.txt) and checks 842,994 and 5,466,798 recurrence decisions in the two larger experiments. The large tables have overlapping inputs. The counts describe each run separately.
* Search additionally repeats [the catalogue search](find.cpp). This is optional. It took about 90 seconds on the study machine. [collect.py](collect.py) uses the first fifteen norms and the recurrence orbit, independently of the phase conditions used for selection.
* The [signed sums](data/quartets.json) are listed by layer from 0 through 832. Each entry contains the four anonymous group positions, signed weights and decimal strings for the four recovered coordinates. Their weighted sum modulo 3 to the power 833 is exactly the requested power after normalisation. The terminal quartet consists of four zeros and has no identifiable order.

## Further checks and scope

[Ten Lean declarations](lean/Agreement.lean) cover the chain agreement count, row maximum, four signs and local arithmetic. See the [dependency audit](lean/checks.txt). With Elan installed, enter the lean folder and run `lake update`, `lake exe cache get` and `bash check.sh .`. The dot can be replaced by an absolute path to another Lake project with the pinned Mathlib.

Run pdfLaTeX twice on [directions.tex](directions.tex). Open [explore.html](explore.html) in a modern browser with BigInt support. The optional `node browser.cjs` uses Playwright Core and Chrome. Set CHROME to override the browser executable.

The [local plan](plan.md) preceded the experiments. The catalogue, exact pair theorem and deeper tests were exploratory. The code reuses GS67's eight-switch records, GS65–67's panels and ternary operations, GS59's reference decoder and GS62's prime table, design, joint reduction and input certificates. The large comparisons share the 402 testing primes. The full sign table, the unmarked reference set and the deeper arithmetic are reconstructed from comparisons and group lists at the indicated stages. These are structural tests on selected measurements.

AI-assisted working paper for independent review. The full identifiability proofs, designs and computations remain outside Lean. No priority claim.
