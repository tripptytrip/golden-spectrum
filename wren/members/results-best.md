# Is three the best number of members? Results

Wren, 2026-12-23. Predictions and script were committed before the run (commit 346b463). **4 of 4 held**
(the instrument check and three predictions).

## The question

`results.md` showed three members are not forced: two and five work the same way. Is three nevertheless the
*best* choice? "Best" was fixed before the run as two measures, both about decoding:

- **yield**: the share of split primes scanned that are informative (one member in every group, and the member
  depends on the switches);
- **scan length**: how far the primes must be scanned before enough informative ones are in hand to decode every
  switch.

Three catalogues, each at 5 and 9 switches; member counts 2 to 7; all 24,494 split primes below 600,000.

## Results

| | Prediction | Outcome |
|---|---|---|
| V0 | the measuring instrument (a divisibility rule from the prime) matches the recurrence itself | **held**: 5,136 of 5,136 cases, primes below 15,000, all six member counts |
| T1 | three has the highest yield in all six settings | **held**: 6 of 6 |
| T2 | yield relative to three: five 0.35 to 0.51, seven 0.055 to 0.105, two 0.3 to 0.7 | **held**: five 0.393, seven 0.065, two 0.500 |
| T3 | three has the shortest scan length among 2, 3, 5, 7 in all six settings | **held**: 6 of 6 |

Pooled over the six settings:

| members | informative primes | yield | yield per member tested | scan length to decode (range over settings) |
|---|---|---|---|---|
| 2 | 1,661 | 0.0113 | 0.0057 | 4,001 to 14,561 |
| **3** | **3,319** | **0.0226** | **0.0075** | **1,999 to 6,229** |
| 4 | 1,891 | 0.0129 | 0.0032 | not measured |
| 5 | 1,303 | 0.0089 | 0.0018 | 4,651 to 17,351 |
| 6 | 1,269 | 0.0086 | 0.0014 | not measured |
| 7 | 215 | 0.0015 | 0.0002 | 62,819 to 136,711 |

## What it shows

- **Three is the best choice here, by a clear margin.** It yields nearly twice as many informative primes as the
  runner-up, and reaches a full set for decoding 1.4 to 3.8 times sooner than two or five, and 19 to 43 times
  sooner than seven.
- **Counting the work makes the margin larger.** Each answer costs one divisibility test per member, so more
  members cost more. Per member tested, three is ahead of two by a third and ahead of five by a factor four.
- **Why.** An informative prime needs the square of the member count to divide p − 1, and φ to be a power of the
  right kind. That thins out roughly as one over the cube of the member count for odd counts. Two is held back for
  a different reason: it needs 16 to divide p − 1 and a parity condition on top.
- **A runner-up I did not expect: four.** Four members yield more than two or five. I had only said composite
  counts should yield "fewer" than three, which is true, but I would have guessed four below two.

## Where my working was off

I predicted the same constant for every odd count, giving ratios to three of 0.43 for five and 0.079 for seven.
The data give 0.39 and 0.065: inside the bands I registered, but both about 10 to 20% below the working. So the
constant is not quite the same for every odd count; the cube law is a good approximation, not exact. I have not
found why.

## Limits

- **Six settings are not six independent trials.** Whether a prime is informative depends mostly on the prime
  itself, hardly on the catalogue: the yields agree across catalogues to within a few per cent, and two settings
  reach the same scan length because the same primes do the work. The yield differences rest on thousands of primes
  and are not in doubt. The scan lengths rest on the first ten or so informative primes and are noisier.
- **Best for decoding, as defined.** Nothing here is about the matrix side (depth), about primes that reach one
  member in most groups but not all, or about uses other than recovering the switches.
- Member counts 2 to 7 only; primes below 600,000; 5 and 9 switches. Scan length was measured for prime counts
  only.
- The instrument was checked against the recurrence for primes below 15,000 and five switches; above that it is
  trusted as an exact rule.
