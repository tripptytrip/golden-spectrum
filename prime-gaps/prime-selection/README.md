# Can the researcher discover what is missing from a prime gap?

Study 241 · The PolyLabs Experiments · 30 December 2026

[Offline exercise](viewer/standalone.html) · [Methods](method.md) · [Which clues are sufficient?](limits.md) · [All four studies and evidence](../README.md)

**Yes, under controlled conditions.** The first learner found the region strictly between two primes using aggregate clues that never revealed which intermediate numbers were prime. When we later offered exact counts among 16 possible measurements, a second learner chose a count of zero in that region. On 196,608 fresh directed pairs at longer distances, it identified all 15,539 consecutive pairs and included no others.

We designed the neighbourhood, the measurements and the forms of rule the system could express. We withheld the relevant region, the threshold and the direction of the decision. This is a controlled recovery of a known mathematical definition. It demonstrates a research capability within this setup. It gives no new theorem about the distribution of primes.

## Where to look, and what to ask

In [Study 240](../prime-return/README.md) we improved a forecast by requiring the space between two primes to be empty of other primes. We supplied that condition ourselves. Here we trained a new module for the researcher to look for the condition in the data.

Imagine two primes 42 apart. We can cheaply check which nearby numbers pass all divisibility tests through 31. A failed test rules out a prime in these ranges. Passing every test still leaves room for a composite. Here are two examples from the transfer data.

| First prime | Second prime | Actual primes inside, measured from the first |
|---:|---:|---|
| 349,518,276,529 | 349,518,276,571 | None |
| 349,095,574,249 | 349,095,574,291 | +4, +10, +30 |

**All 48 divisibility readings are identical.** The examples even belong to the same group of nine matching records from the same range. Two of the nine pairs are consecutive. The learner can infer which locations deserve a closer look, yet those readings alone cannot decide which pair to keep.

At +42, 29,736 groups contained both answers. Assigning one answer to each complete set of readings within each range would force at least 30,019 wrong decisions among 1,478,893 pairs. The [counterexample](limits.md) explains why even an arbitrarily large sample of these summaries can leave competing explanations.

## First test · Learn the relevant positions

We took 18,001,476 directed prime pairs from an interval containing 11,136,574 primes near 500 billion. For each separation we compared all endpoint pairs with three samples. The learner saw the changes in average readings and how the readings varied together in the reference population. It saw the signed location of each probe and of the second prime relative to the first. It had no individual pair records, prime identities, ring labels, count of intervening primes or label saying which locations were important.

We fitted the same architecture separately to each sample, averaged five fits per sample and derived a common threshold from the training weights. For testing we kept back both directions of 13 separations including every even distance from 36 through 48. The largest training distance was 34. Each sample had 934 test positions with readings that could actually vary.

| Hidden sampling rule | Relevant positions found | Other positions flagged |
|---|---:|---:|
| A · No prime in the corresponding stretch on the opposite side | 308 / 308 | 0 / 626 |
| B · The primes are consecutive | 300 / 300 | 0 / 634 |
| C · Random selection | No relevant positions | 0 / 934 |

The average network produced this result directly, before fitting a formula. Individual fits missed or added up to four positions across the three tasks. Copying weights from the nearest trained separation found only 171 of 300 relevant positions for B. Always looking between the primes would succeed on B but flag 300 irrelevant positions on each other sample.

### The equation it recovered

Let the first prime be at 0, the second at d and the probe at j. We searched for two straight lines that could describe the learned map on the training examples. The directions of the lines, their offsets and which regions mattered were free to vary within a small library.

For B the learner selected the two boundaries **j = 0** and **j = d**. The locations it picked satisfy

    j × (d − j) > 0

That is exactly the open interval between 0 and d, whichever way we travel. It picked the reflected region for A and no region for C. The product is a short way of writing the learned sign table.

Two controls qualify this result. A separate regression at each training distance followed by the same geometric search also recovered the right boundaries. The network was useful for extending the map directly, but we have no evidence that a neural network is essential here. Also, forcing a two-group split on the random sample **alone** flagged 554 of 934 test positions. Sharing a scale across the three samples mattered for recognising noise.

## Second test · Transfer to our two-position ring

The original rings describe a prime’s answers to 1,536 sequence tests. We now used candidates for the two-position ring, a new population for this selection learner. Four disjoint ranges contained 149,658,542 primes. From 9,350,189 qualifying centres we obtained 19,037,925 directed pairs at the 13 withheld separations. A prime may contribute more than once.

For this test we supplied the instruction to reject a pair if any marked place actually contained a prime. The short formula agreed with every archived decision for B, including all 7,133,516 consecutive pairs. For A it agreed on all 6,645,179 inclusions and every exclusion.

**The raw network made a serious mistake.** The endpoint always contains a prime, so its indicator never varies. The training loss cannot determine the weight there. At −28, −22, −18, +18 and +22 the raw network marked the endpoint itself. Applying the veto there wrongly rejected 2,539,131 consecutive pairs. That literal application is different from scoring the 934 informative locations. Removing constant inputs afterwards restored exact performance on these data. The two-line formula had already avoided the error.

### Did better selection improve the original forecasts?

We tested the difference between incoming and outgoing gaps after subtracting the rate predicted from each central prime’s remainder modulo 360. We used exponentiated scores to reweight known pairs without giving the selection model true intermediate primality. The separate arithmetic model was calibrated in the range ending at 450 billion. All errors are pooled root mean squared differences in percentage points.

| Method on B | Local divisibility readings | Predicted ring-rate mix | Actual adjusted ring rate |
|---|---:|---:|---:|
| Endpoints alone | 2.038 | 0.0621 | 0.3732 |
| Nearest trained separation | 4.226 | 0.0537 | 0.3731 |
| Average network | 0.286 | 0.0203 | 0.3647 |
| Extracted geometry | 0.094 | 0.0192 | 0.3671 |
| Supplied interior model | 0.080 | 0.0191 | 0.3670 |

The network cut the error in the predicted ring-rate mix by about two thirds. The change against actual ring outcomes was small. Its error fell in three windows and rose from 0.323 to 0.325 points in the fourth. At separation 38 the network predicted −0.162 points for a measured input mix of −0.166, yet actual membership gave +0.560. Accurate selection leaves a separate problem in forecasting outcomes. We would keep the existing ring model pending further evidence.

## Third test · Let the researcher decide what a check means

The preceding veto was our assumption. We made a separate plan to see if a second learner could recover that decision. We offered 16 shuffled measurements, including counts of actual primes and counts of possible prime positions in both learned regions and their complements. A simple search chose one measurement, a threshold and which side to accept. It could decline to endorse any rule.

We used 64 verified examples per task for fitting and 64 more to check the choice near 550 billion. The rule had to make no mistakes and encounter both outcomes in each split. The exact measurements were supplied. The 128 examples are a chosen budget per task with no minimality claim. The same pairs were used across tasks.

We froze the decisions, then took 4,096 new directed pairs at each of 48 signed separations in the range ending at 900 billion. All distances were between 50 and 96, beyond the entire first test. These were arbitrary prime endpoints without the ring filter.

| Sample | Comparison learned | Selected / 196,608 | Wrong |
|---|---|---:|---:|
| A | Zero actual primes in the reflected region | 13,877 | 0 |
| B | Zero actual primes in the interior | 15,539 | 0 |
| C | Decline to certify a rule | — | — |
| D · Reverse the answer to B | At least one actual prime in the interior | 181,069 | 0 |

Without actual observations the best single comparison for B failed 25 of 64 validation checks. For random C the best unrestricted comparison failed 34 of 64. The resulting abstention is important. It is possible to draw a plausible pattern through noise.

The final exact result comes from applying the recovered rule with true local counts. Once that rule has been identified, its agreement with the definition of consecutive primes is mathematical. The 196,608 pairs check the implementation and extension to new distances. They should not be treated as independent discoveries, or as evidence that the network can predict primality from partial readings.

## From counting primes to choosing one observation

Our first model learned where to look. The next one learned what answer to accept once we supplied precise counts. [Study 242](../prime-question/README.md) takes up the next question. **Which single place should we check first when exact counts have a cost?** The two matching pairs above give us a way to test that choice.

[Selected evidence](evidence/challenge.json) · [How to check the examples and what this edition includes](../README.md)
