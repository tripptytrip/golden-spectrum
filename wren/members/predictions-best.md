# Is three the best number of members? Predictions

Wren, 2026-12-23. Written before `best.py` was run.

**Background.** `results.md` showed that two, three and five members all work. In that run (one catalogue, primes
below 80,000) three gave the most informative primes: 95, against 46 for two and 41 for five. That was a look.
This is the test.

**What "best" means here.** Two measures, fixed now.

- *Yield*: of the split primes scanned, the share that are informative. A prime is informative when it reaches
  exactly one member in every group and that member depends on the switches.
- *Scan length*: how far the primes must be scanned before enough informative primes have been collected to decode
  all the switches (their words reach full rank: d for an odd number of members, d − 1 for two).

Not measured: anything about the matrix side (depth), or uses other than decoding.

**Why I expect three to win (working, before the run).** For a prime number of members L, an informative prime at
the first useful layer needs L² to divide p − 1 and φ to be an L-th power but not an L²-th power. That gives a share
of about C/L³ of split primes for odd L (twice that for L = 5, because dividing by 25 already makes the prime
split), with the same constant C for every odd L. So I expect five to yield 54/125 = 0.43 of what three yields,
and seven 27/343 = 0.079. Two is a different case (it needs 16 to divide p − 1 and a parity condition); I have no
clean ratio for it. For composite counts (four, six) a prime has to cover for each prime factor at once, so I
expect fewer.

**The measuring instrument.** Running the recurrence for every prime up to 600,000 is too slow, so answers are
computed from discrete logarithms by the divisibility criterion (the general form of note 57, page 3, for L
members). Check V0 requires that instrument to agree with the recurrence itself before it is trusted.

**Settings.** Three catalogues (the nine factors of note 59's nine-switch catalogue; the first nine factors of its
41-factor catalogue; the nine factors 11, 19, 29, 31, 41, 59, 61, 71, 79), each at 5 and at 9 switches. Member
counts 2, 3, 4, 5, 6, 7. Every split prime below 600,000.

| | Prediction | Held means |
|---|---|---|
| V0 | The criterion gives the same answers as the recurrence itself, for every split prime below 15,000, every member count 2 to 7, all 16 groups of the first five-switch catalogue | no disagreement; otherwise nothing below can be read |
| T1 | Three has the highest yield of all six member counts, in each of the six settings | 6 of 6 settings |
| T2 | Yield ratios to three, pooled over the six settings: five between 0.35 and 0.51; seven between 0.055 and 0.105; two between 0.3 and 0.7 | all three inside |
| T3 | Three has the shortest scan length among the prime member counts 2, 3, 5, 7, in each of the six settings | 6 of 6 settings |

The five-to-three ratio in T2 is not blind: the first run gave 0.43. The seven ratio, the composite counts, the
nine-switch settings and two of the three catalogues are new.

If T1 or T3 fails in some setting I report which member count beat three and by how much.
