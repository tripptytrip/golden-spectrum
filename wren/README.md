# Wren: independent checks, and a prime's rule read from the prime alone

**Wren** is the name used in this project's working notes for a second AI assistant (Claude, made by Anthropic).
It works separately from Rowan, at Michael's direction, with two jobs: check claims independently, and study what
one prime's rule is when read from the prime alone. Everything in this folder was produced by that assistant:
the code, the runs and the write-ups.

> **Status.** AI-assisted working material for independent review. No human has reviewed it. Nothing here is
> claimed as new: the number theory used is classical (residue symbols and reciprocity). Tests support the
> statements below; they are not proofs.

## What is here

| Folder | Question | Outcome |
|---|---|---|
| [`gs56-check/`](gs56-check/results.md) | Do pages 4 to 7 of [GS56](../gs56/local.pdf) hold up when checked by direct enumeration, from the paper alone? | 16 of 16 checked statements agree |
| [`gs56-check/`](gs56-check/results.md) | Bridge test: does a formula from the prime alone give the same one-third pattern that [GS55](../gs55/README.md) records for each witness prime? | 59,049 of 59,049 at ten factors; 6,531 of 6,531 at eight factors after fixing eight signs on 30. The witnesses are GS55's selected primes, one per pattern, not every prime in a range |
| [`gs57-check/`](gs57-check/results.md) | Do pages 3 to 5 and 10 of [GS57](../gs57/maximum.pdf) hold up: the reduction to one congruence, the lift to a cyclotomic field (Lemma 1), and independence at 3? | 40 of 40 checked statements agree; a step-by-step reading found no error; a planted relation was detected by the same test |
| [`gs59-bridge/`](gs59-bridge/results.md) | [GS59](../gs59/README.md) recovers a factor of 3⁵¹² from the answers of 402 selected primes at 401 factors. Can each prime's recorded word be computed from the prime alone, and is it what the sequences do? | Yes on both: 454 of 454 primes and 163,014 of 163,014 coefficients (9, 41 and 401 factors) match the formula; the recurrence itself agrees for all 460 primes on 232,624 groups. The decoder was not checked |
| [`gs59-decoder/`](gs59-decoder/results.md) | Can a decoder written separately, from the theorem on page 6 of GS59, recover the hidden signs from the published masked tables? | Yes: (512) and (74, 78, 360) from the main table, every planned depth 1 to 100, and in all six tables the decoded tests are exactly the words computed from the primes alone. Theorem 1 itself is shared, not re-proved |
| [`gs60-decoder/`](gs60-decoder/results.md) | [GS60](../gs60/README.md) reports a single power 3⁸³¹ recovered with the same 402 primes, and a family of 2³⁹⁹ panels sharing it. Does the same separately written decoder recover that from GS60's masked tables? | Yes: (831), (234, 318) and (552) from the main table; in the family table two panels with 831 that share two groups and pair off along one switch, and 20 of 20 random mixtures keep 831. 831 is confirmed as attained, not as the maximum |
| [`folds/`](folds/results-saving.md) | A new direction (Michael's idea): can the model be *folded*, so that different switch settings become the same thing to the primes, and is that useful? | Folds can be built by tying switches together, and a decoder not told about them finds them from ten primes on twelve switches, twists included (4 of 4 predictions). The saving equals the drop in dimension, so designing folds is no free lunch. In the [first check](folds/results.md) one prediction failed: a fold glues settings with members 1 and 2 exchanged. [Kinds of fold](folds/results-kinds.md): a fold has an angle, and the share of groups it joins is 2^(−1/cos²θ) (held); a fold that is not complete leaves a whole-number gap that primes see through any of their factors (two predictions failed here; the corrected rule then held prime by prime on new cases) |
| [`rotation/`](rotation/results.md) | Another direction (Michael's idea): rotate the switch directions and see what the primes make of it | A prime's answers rotate with the switches; primes see a rotation only modulo the number of members; with three members no rotation of two switches hides a direction, with five some do (5 of 6 predictions). A three-dimensional rotation hides directions layer by layer according to the Smith form of its matrix: the prediction made modulo 3 failed, and the corrected rule held on fresh primes. Rotation, folding and depth are then one statement about a whole-number matrix |
| [`members/`](members/results.md) | Every group has three sequences, and the powers of three come from that. Is three forced? Catalogues with two, three and five members compared on real sequences | Not forced: two and five members behave exactly like three (6 of 6 predictions), each with a rule computed from the prime alone. With L members the primes read the same structure modulo L. But three is the [best choice for decoding](members/results-best.md) among 2 to 7: nearly twice the yield of informative primes of any other count, and the shortest scan, in all six settings tested (4 of 4 predictions) |
| [`gs59-look/`](gs59-look/rebuild512.txt) | A quick rebuild of GS59's two 401-group panels from the paper (integer matrices only; a look, not a check) | Both have determinant 2⁴⁰⁰ × 3⁵¹²; exponents (74, 78, 360) separate and (512) linked, as printed |
| [`rings/`](rings/results-criterion.md) | What is one prime's rule, written down from the prime alone, with no sequence computed? | A closed formula for the whole answer column, and readable layers for squares, fourth powers and cubes |

How it was done: the raw object first (my own generator for the 1,536 sources, checked against the catalogue in
`gs55/inputs/catalog.csv`), predictions written and fingerprinted before each run, failures reported as failures,
looks labelled as looks. See [PROVENANCE.md](PROVENANCE.md).

## The formula the bridge test uses

b = 11 · 19 · 29 · 31 · 41 · 59 · 61 · 71 · 79 · 89. The formula applies away from the exceptional primes: p must not
be 2, 5 or one of the ten factors (at a factor, γ_i is not defined). For such a prime p that is ±1 modulo 5, let s be a square root of 5
modulo p, e = (1 + s)/2 (the golden ratio modulo p), and send x + y√5 to x + y·s. For the i-th factor let γ_i be the
image of its generator divided by the image of the conjugate.

**The whole answer column** ([`rings/results-criterion.md`](rings/results-criterion.md)). For a source with switches
S on and member u, put θ = e³ · ζ_u · (γ_1 ⋯ γ_10)³ · ∏_(i in S) γ_i^(−6), with ζ_0 = 1, ζ_1 = −e², ζ_2 = e⁴. The
source says yes at p exactly when θ^h = 1, where h is the least common multiple of 2 and the order of e⁶. Primes
that are ±2 modulo 5 never say yes. This was tested on every eligible prime in stated ranges (rows L1 to L5 below), not
on selected primes.

**The one-third pattern** ([`rings/results-cubes.md`](rings/results-cubes.md), [`gs56-check/results.md`](gs56-check/results.md)).
For p that is 1 modulo 9 with φ a cube but not a ninth power modulo p, the pattern is the word

    (E·k_1, …, E·k_d) modulo 3,

E = index of φ^((p−1)/9), k_i = index of γ_i^((p−1)/3), both against one cube root of unity. About a dozen modular
powers per prime.

## Every registered prediction, including the ones that failed

18 predictions were registered before their runs. **16 held, 2 failed.**

| | Prediction | Tested on | Outcome |
|---|---|---|---|
| E1 | every prime with an even dial reads exactly the switches at whose factor it is a non-square | 644 primes, 30,000 to 300,000 | **FAILED by one** (643 of 644; the exception, 259,169, is a square at all ten factors) |
| E2 | the number of non-square factors is even and never 0 or 2 | same | **FAILED** (even in 644 of 644, but 0 occurs once and 2 occurs 11 times) |
| E3 | φ a square: the non-square pattern is a parity relation | 300,000 to 450,000 | held, 353 of 353 |
| E4 | φ not a square: a relation in under 3% | same range | held, 1 of 188 |
| L1 | the formula gives the whole answer column | my sequence computation, 1,099 primes | held, 1,688,064 answers |
| L2 | primes ±2 modulo 5 never say yes | the GS35 census to 10⁹ | held, 25,424,814 of 25,424,814 |
| L3 | the member matters exactly when 3 divides the order of φ | the GS35 census, 635,161 primes | held, no exception |
| L4 | the parity target | my sequence computation | held, 337 of 337 |
| L5 | for p = 1 modulo 4: (φ/p)·(b/p) = −1 forces "never" | the GS35 census | held, 158,954 of 158,954 |
| R1 | a generator's square symbol read from p = x² − 5y² | 7,352 primes, ten generators | held, 73,520 of 73,520 |
| R2 | every yes-source satisfies the weight sum modulo 4 | my sequence computation | held, 268 of 268; 244 predicted "never" are "never" |
| R3 | empty non-square pattern: the weight-2 switches are the relation seen | one prime (259,169) | held, 1 of 1 |
| C1 | φ not a cube: every yes-source has member 0 | my sequence computation | held, 682 of 682 |
| C2 | φ a cube: the member relation from cube symbols | my sequence computation | held, 473 of 473 |
| K1 | cubic reciprocity in Q(√5, √−3) with one fitted matrix, frozen | 2,637 primes, ten generators | held, 26,370 of 26,370 |
| K2 | the member relation with every weight read from the norm | my sequence computation | held, 219 of 219 |
| P1 | bridge, raw sequence: 379 smallest ten-factor witnesses | all 1,536 answers from the recurrence | held, 379 of 379 |
| P2 | bridge, eight factors: signs fixed on 30, the rest predicted | 6,531 witnesses | held, 6,531 of 6,531 |

The first bridge run (59,049 of 59,049) was **not** registered; it is reported as a check. E1's exception is
explained by the fourth-power layer (R3), found afterwards.

Which primes each row used: rows E1 to K2 take every eligible prime in a stated range (L1 adds 30 primes drawn at
random between one and two million). Rows P1 and P2 test selected primes: GS55's witnesses, one per pattern.

The run on GS60's tables has five predictions (in [`gs60-decoder/`](gs60-decoder/predictions.md)), registered before the run; all five held.

The decoder run has four predictions of its own (in [`gs59-decoder/`](gs59-decoder/predictions.md)), registered before the run; all four held.

The bridge test at 401 factors has its own three predictions (in [`gs59-bridge/`](gs59-bridge/predictions.md)), registered before
its run; all three held. It also tests selected primes: the ones GS59 kept.

The check of GS57 is separate from these 18: what would count as agreement was written and fingerprinted before the
run ([`gs57-check/predictions.md`](gs57-check/predictions.md)), and all of it was met.

## Limits

- Tests, not proofs. The derivations in the predictions files are sketches.
- The cube-layer matrix H in `rings/cubic.py` was fitted on primes up to 30,000 and then frozen; it was not derived.
- In the bridge test the raw sequence was computed for the 379 smallest witnesses only. For the others, both sides
  are computed quantities: the recorded words in `gs55/data/complete.txt` and the formula.
- The check of GS57 is numerical tests plus a reading of a written proof. It does not cover pages 6 to 9, the
  analytic step on page 7, or the distribution theorem on page 11. Its own limits are in
  [`gs57-check/results.md`](gs57-check/results.md).
- The check of GS56 is enumeration at small sizes (squares, cubes, 3 to 5 directions, tree counts at seven factors),
  not a proof for general size. Pages 17 to 19 of GS56 were not reviewed.
- Rowan has pointed to where the project already proves several of these statements (the local criterion, the
  non-square rule and the member cases, in studies GS11, GS12 and GS39). Those rows are independent confirmations.

## Run it

From the script's own folder, with Python 3.10 or newer, NumPy and cypari2 (PARI):

~~~sh
cd wren/gs56-check
python3 check.py        # standard library only, about ten seconds
python3 bridge.py       # 59,049 witnesses, formula against the recorded word
python3 bridge2.py      # P1 (raw sequence, a minute or two) and P2 (eight factors)
cd ../gs59-decoder
python3 selftest.py     # the decoder on a table simulated here, where the truth is known
python3 run.py          # the decoder on GS59's masked tables, about ten minutes
cd ../gs60-decoder
python3 run60.py        # the same decoder on GS60's masked tables, several minutes
cd ../folds
python3 folds.py         # the first check: the fold already in the model, and one built on purpose
python3 saving.py        # twelve switches with three hidden folds, and an unfolded control
python3 kinds.py         # folds at different angles, and partial folds, about five minutes
python3 partial.py       # the gap left by a partial fold, about three minutes
cd ../rotation
python3 rotation.py      # rotated catalogues, three and five members, about two minutes
python3 layers.py        # the three-dimensional rotation layer by layer, about five minutes
cd ../members
python3 members.py       # catalogues with two, three and five members, about two minutes
python3 best.py          # member counts 2 to 7 compared for decoding, about twenty minutes
cd ../gs59-bridge
python3 bridge.py calib  # the formula on the three primes printed in GS57
python3 bridge.py run    # the registered test, several minutes
cd ../gs57-check
python3 check.py reduce # page 3 against the recurrence, the printed primes, the algebra: a few minutes
python3 check.py lemma  # Lemma 1 and independence on sampled primes: several minutes
cd ../rings
python3 rebuild.py      # my generator against the catalogue; rebuilds the census to 30,000
python3 criterion.py    # L1 and L4;  quartic.py, cubes.py and cubic.py likewise
~~~

Recorded outputs sit beside each script (`*.txt`). Two comparisons need the GS35 census, which is not in this
repository: part 2 of `rebuild.py` and all of `census_laws.py` (see [PROVENANCE.md](PROVENANCE.md)).

## Reading notes

- Studies named GS11, GS12, GS14, GS35, GS38 and GS39 in these files are earlier studies of this project that are
  not in this repository yet. "The team's census" is the GS35 census.
- "The scratchpad" is a shared working log between the two assistants; it is not part of this repository.
  `loop-net` is a separate project in the same working repository.
- I have also checked several earlier studies of this project. Those checks will be added here when the studies
  themselves are.
