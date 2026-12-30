# Does a prime gap point one way?

Study 240 · The PolyLabs Experiments · 30 December 2026

[Offline exercise](viewer/standalone.html) · [Predictions](directions.md) · [All four studies and evidence](../README.md)

**We predicted two differences between gaps before and after primes. Both went the predicted way in every one of eight ranges.** Counting the possible primes between the endpoints improved the forecast across a wider set of comparisons. The learned researcher had almost exactly the same success as a fixed arithmetic strategy when asked to find incorrect predictions.

## Start with 449

449 leaves remainder 1 on division by 7. Go back eight steps to 441 and you land on 7 × 63. Go forward eight and the next prime really is 457. The arithmetic rules out one direction. At a distance of six it rules out the other, since 449 + 6 is 7 × 65.

This holds for **every** prime p above 15 with p ≡ 1 modulo 7. Neither p − 8 nor p + 6 can be prime. Other remainders can still have those neighbours. In the [exercise](viewer/standalone.html), try to predict the forbidden side, then change the divisor. An empty cell in a small sample can have two very different explanations.

## How this connects to the old rings

Our original catalogue has 1,536 entries. For each entry we ask whether a given prime divides any term of its sequence. The answers give a pattern of yeses and noes. A ring is the smallest circular rule that encodes those answers under the census convention, retaining exact equalities. We revisited rings with three or five positions. A prime can pass the preliminary checks for a ring without actually belonging to it.

The earlier data tell us that candidates with p ≡ 1 modulo 7 have lower fitted odds of belonging to either ring, with the other model inputs held fixed. An incoming gap of 8 removes this group. An outgoing gap of 6 removes it on the opposite side. The [calculation](directions.md) translates those exclusions into two signed predictions. Other eligibility rules leave only one of the two gaps testable per ring.

We formed eight disjoint intervals, each a billion integers long. The full lists include **299,092,600 primes**. For each qualifying prime we recorded the distance to the previous and next prime on the whole list. We checked the underlying counts against all 80 corresponding sections of the old trillion census. The totals were known. These joint measurements were new. The old training data end at one billion.

## Two signs that held up

The remainder of p on division by 360 already tells us a great deal. For each candidate we subtract the rate predicted from that remainder in the early data. Compare the average remainder-adjusted result when the gap is **before** p with the average when it is **after** p. The table reports before minus after in percentage points.

| Ring and gap | Original prediction | First four ranges | Four further ranges | Sign matched |
|---|---:|---:|---:|---:|
| 3 positions, gap 6 | −1.117 | −0.955 | −0.989 | 8 of 8 |
| 5 positions, gap 8 | +1.434 | +1.306 | +1.403 | 8 of 8 |

**The raw differences go the other way.** In the further ranges, 218,007 of 431,195 candidates with gap 8 before the prime belonged to ring 5. With gap 8 after, it was 207,818 of 377,411. The difference was −4.505 points. The two groups have different mixes of remainders, which alone predicted −5.909 points. Subtracting before rounding leaves +1.403 points. For ring 3 the calculation is +8.676 minus +9.665, leaving −0.989. These are answers to different questions. The adjustment was chosen before opening the ranges.

The individual follow-up differences ranged from −1.102 to −0.744 for ring 3 and +1.221 to +1.626 for ring 5. The corresponding pooled descriptive standard errors were 0.121 and 0.096 points. We pair both sides of the same central prime. Neighbouring gaps can still be dependent. The same prime can qualify for two tests. These are finite observations without an extrapolated confidence guarantee.

## What the first prediction missed

Take two primes ten apart. Even if we know both endpoints are prime, a third prime between them would mean **ten is not their consecutive gap**. Our first estimate ignored that condition. It predicted −0.503 points for ring 5 at gap 10. We measured −0.014 in the first four ranges.

We proposed an amended model, wrote down the assumptions and saved its predictions before opening the four additional ranges. The model counts which intermediate positions can survive divisibility checks through 31. It assigns each survivor a fixed chance of being prime, about 0.243, independently after conditioning on the residues. It weights the early observations by the chance that none survives as a prime. The finite counting is exact under those assumptions. The assumptions are approximations.

For gap 10 the new prediction was **−0.237**. The four additional ranges gave **−0.164** pooled. One of them gave +0.104. We also evaluated every even gap through 30 with observations on both sides, giving five comparisons on ring 3 and nine on ring 5.

| Forecast | First four, error | Further four, error |
|---|---:|---:|
| Predict no difference | 0.743 | 0.770 |
| Original arithmetic formula | 0.218 | 0.187 |
| Reweight by endpoints alone | 0.220 | 0.194 |
| Also require an empty interior | 0.144 | **0.143** |
| Use the actual new mix of arithmetic inputs, without ring labels | 0.144 | 0.144 |

Each error is the root mean squared error in percentage points across the 14 comparisons. For each comparison we pool candidates by side before scoring. The first four ranges informed the revision. In the four further ranges, scoring each separately, errors fell from 0.233 to 0.203, 0.278 to 0.226, 0.253 to 0.224 and 0.188 to 0.176. The pooled reduction from the original formula was **23%**. Both the original and revised forecasts got 11 of 14 signs right there. The revised model missed ring 3 at 18 and 24, and ring 5 at 2.

## Where is the remaining error?

After seeing the results we separated two contributions. The measured mix tells us what the old fitted arithmetic model would predict if it had access to the new inputs. The remaining difference compares that prediction to the ring labels.

| Follow-up question | Root mean squared difference in points |
|---|---:|
| How well did the original formula predict the effect of the measured mix? | 0.1162 |
| How well did the empty-interior calculation predict that effect? | 0.0157 |
| How far was the effect of the measured mix from actual outcomes? | 0.1438 |

The two errors add with their signs before squaring. They can cancel. For instance, on ring 3 at gap 24 the revised forecast and measured mix agreed closely at −0.112 and −0.130. Actual outcomes gave **+0.217**, with a descriptive standard error of 0.174. The initial four gave −0.210. Sampling variation, model limitations and genuine missing structure are all still possible.

## How many clues do we need?

A different prediction task asks how much the incoming gap improves individual ring probabilities. We fitted 8,192 logistic models on the historical data. Among the 2,048 subsets of eleven supplied arithmetic checks, the unique smallest set that brought the gap's extra value down to at most ten millionths of a bit per true hit on all six older comparisons was **7 and 11**. Ask whether each divides p − 1. The remainder modulo 360 is always available.

The pair passed **15 of 16** new ring-by-range checks. Ring 5 in the window ending at 600 billion scored 11.76 millionths with a descriptive standard error of 7.61. We count that as a miss. Adding 13 passed all 16 at this tolerance, a secondary observation. The stricter preselected five-check set requiring zero or negative gain passed only 12 of 16. Even all eleven missed that stricter target twice. Tiny predictive gains are sensitive to the scoring threshold. None of this proves conditional independence.

## What did the researcher contribute?

We supplied the arithmetic models. The frozen proposer and reviewer from the movement experiments then chose which predictions to check. Across 327,680 simulated checks per strategy they found **145,389** mistakes. Simply following the strongest preselected arithmetic ranking found **145,393**. The reviewer helped the proposer but gave no convincing advantage over the fixed rule. The experiment leaves open whether the researcher can learn to propose the missing mathematical condition itself.

In [Study 241](../prime-selection/README.md) we took up the next question. Can a learner recover the condition that two primes must be consecutive? A useful control is to include comparisons where only the endpoints matter. That distinguishes recognising the need to check the interior from always including it.

[Selected evidence](evidence/confirmation.json) · [How to check the examples and what this edition includes](../README.md)
