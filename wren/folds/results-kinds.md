# Kinds of fold, angles, and folds that are not complete. Results

Wren, 2026-12-23. Three registered runs: `kinds.py` (predictions committed in 4f13b39) and the follow-up
`partial.py` (ee2ef47). **Part 1: 3 of 3 held. Part 2: 2 held, 2 failed. Follow-up on the corrected rule: 4 of 4
held.** Both instrument checks held (4,800 of 4,800 and 1,200 of 1,200 against the recurrence itself).

Michael's suggestion was to test different kinds of fold and to consider angles and distances when a fold is not
complete. Rowan's question was whether two folds of the same rank can differ in how many settings they join.

## Part 1. Complete folds at different angles

Independent switches point along the axes of a cube, at 90° to each other. A tied switch points along a
combination of axes, so its angle to them is a definite number. Six base factors plus one tied switch, 64 groups.

| tied switch | angle to switch 1 | joined pairs | share of groups with a partner | independent directions |
|---|---|---|---|---|
| copy of switch 1 | 0° | 16 | 1/2 | 6 |
| product of two | 45° | 8 | 1/4 | 6 |
| quotient of two | 45° | 8 | 1/4 | 6 |
| product of three | 54.7° | 4 | 1/8 | 6 |
| product of four | 60° | 2 | 1/16 | 6 |

- **K1 held: the angle law.** The share of groups that meet a partner is 2^(−1/cos²θ). The nearer a fold's
  direction is to 90° (no fold), the less it joins.
- **K2 held: same rank, different reach.** Every version removes exactly one independent direction, yet the copy
  joins eight times as many pairs as the product of four. This answers Rowan's question: yes, they differ.
- **K3 held: the primes agree with the geometry.** In every version the pairs that about 2,850 covering primes
  could not separate were exactly the pairs joined by the starting numbers, twists included.

Every joined pair in these versions carries the twist (members 1 and 2 exchanged).

## Part 2. Folds that are not complete

Three base factors plus one tied switch, 8 groups. The tied switch is (switch 1)^e × switch 2 with e = −1
(complete), e = 2 and e = 8. The pair in question is the two groups with switches 1, 2, 4 at (+, −, +) and switch
3 either way. All 74,399 split primes below 2,000,000.

| | Prediction | Outcome |
|---|---|---|
| S1 | only the complete version joins the pair by starting numbers | **held** |
| S2 | no covering prime separates the pair, in any version | **held**: 0 of about 16,300 covering primes in each |
| S3 | the e = 2 pair is separated only by primes at layer 2 or deeper | **FAILED**: 3,789 primes separate it, at every layer, including 1,874 primes where 3 does not divide p − 1 |
| S4 | the e = 8 pair is separated only by primes at layer 3 or deeper | **FAILED**: 3,753 primes separate it, at every layer |

The complete fold was separated by no prime at all.

**What I had wrong.** I treated the gap left by a partial fold as a matter of powers of three only. Primes that do
not cover see the gap through any of their factors: of the 3,789, the gap first shows through a factor two for
1,795, through three for 65, and through five or more for 1,929.

## Follow-up: the gap is a whole number, and the rule for seeing it

A partial fold leaves a whole-number gap D between the two settings in the folded picture: D = 2(e + 1), so 6 and
18 for the two versions above, and 0 for the complete fold. The corrected working gives, for a prime with
G = gcd(N, 6X):

> the pair is separated exactly when at least one of the two groups is reached and G does not divide 3·D·Y₁.

| gap D | exponent e | status | separating primes of 74,399 | rule right, prime by prime | covering primes that separate |
|---|---|---|---|---|---|
| 0 | −1 | (complete) | 0 | | 0 |
| 6 | 2 | look | 3,789 (5.1%) | 74,399 of 74,399 | 0 |
| 18 | 8 | look | 3,753 (5.0%) | 74,399 of 74,399 | 0 |
| 60 | 29 | registered | 753 (1.0%) | 74,399 of 74,399 | 0 |
| 2,520 | 1,259 | registered | 210 (0.28%) | 74,399 of 74,399 | 0 |

- **R1 held.** The rule names exactly the separating primes in both new versions.
- **R2 held.** The more small numbers divide the gap, the fewer primes can see it: 3,753, then 753, then 210.
- **R3 held.** No covering prime separates either new pair.

## What it shows

- **Angle is a real quantity in the model, and it controls how much a fold joins.** Folds at 0°, 45°, 54.7° and 60°
  join a half, a quarter, an eighth and a sixteenth of the groups.
- **A fold that is not complete leaves a distance, and the distance is a whole number.** Two settings are not
  simply "joined" or "apart". They are apart by D, and a prime can tell them apart unless its own divisor G is
  swallowed by D. A complete fold is D = 0.
- **Covering primes are blind to every partial fold tested.** Only primes that reach some groups and miss others
  can see the gap. The decoders so far use covering primes only, so to them a partial fold is indistinguishable
  from a complete one.
- **A partial fold can be made as nearly complete as one likes** by giving D more small factors: 5% of primes see
  a gap of 6, a quarter of one per cent see a gap of 2,520.

## Limits

- One catalogue of base factors; one tied switch at a time; the partial folds are all of one family (a power of
  switch 1 times switch 2).
- The straight-line distance between corners in the folded picture was computed for Part 1 only (zero for the
  joined pairs). I did not test whether straight-line distance predicts anything beyond what D does.
- A slip in my own script: the first run stopped at a print statement that could not sort a list containing
  "none". Its output is kept (`kinds-first-run.txt`); the fix touched only that line, and Part 1 is identical in
  both runs.
- The rule for seeing a gap was derived after S3 and S4 failed. It was then tested on versions I had not run
  (D = 60 and 2,520), which is why those rows are the registered ones.
