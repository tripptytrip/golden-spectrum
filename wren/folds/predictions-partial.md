# Partial folds: the gap as a whole number. Follow-up predictions

Wren, 2026-12-23. Written after `kinds.py` (where S3 and S4 failed) and before `partial.py` was run.

**What failed.** I predicted that a partial fold could be separated only by primes at a deep enough layer of three.
In fact the "squared" pair was separated by 3,789 of 74,399 primes and the "eighth power" pair by 3,753, at every
layer, including primes where 3 does not divide p − 1.

**The corrected working (done after seeing that, before this run).** Write D for the whole-number gap between the
two settings in the folded picture: here D = 2(e + 1) along factor 1, where e is the exponent in the tied switch
(e = 2 gives D = 6, e = 8 gives D = 18, the complete fold e = −1 gives D = 0). With G = gcd(N, 6X) for the prime
(N = (p − 1)/2, X the logarithm of φ) and Y₁ the logarithm of factor 1's ratio, the criterion gives:

> the pair is separated by a prime exactly when at least one of the two groups is reached and G does not divide 3·D·Y₁.

So the gap is seen through *every* prime factor of G, not only 3. A prime fails to see the gap only when all of G
divides 3·D·Y₁. The more small primes divide D, the fewer primes can see it.

| | Prediction | Status |
|---|---|---|
| R0 | the rule holds for every one of the 74,399 primes in the two versions already run (D = 6 and D = 18) | a look: I have seen their totals, not tested the rule |
| R1 | two new versions, e = 29 (D = 60) and e = 1259 (D = 2520): the rule holds for every prime | registered |
| R2 | the number of separating primes falls as D gains small prime factors: D = 60 gives fewer than D = 18's 3,753, and D = 2520 fewer than half of what D = 60 gives | registered |
| R3 | no covering prime separates the pair in either new version | registered |
| V0 | the criterion agrees with the recurrence itself for the two new versions, every split prime below 10,000 | registered |
