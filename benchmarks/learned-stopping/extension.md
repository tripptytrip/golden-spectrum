# Follow-up after the main test

All 745 departures from the shortest route by the five-fit policy first occurred at the fourth decision. The network preferred a distracting button to one that would settle the target. These departures involved four of the twelve new layouts. The empirical planner did better. The following is exploratory, with the comparison fixed locally before running these changes.

## A check at deployment

Use the existing networks to imagine all four possible replies to a candidate question. With an independent uniform response law, the mean of the best predicted subsequent score, minus reading cost, is another estimate of that question's value. Compare two alternatives to the original policy.

1. Replace its reading scores with this one-step calculation. Use the original stopping scores.
2. For each reading take the larger of the original estimate and the estimated value of stopping immediately after that reading. This narrower check omits further continuation.

Average the five output vectors before either check. Report both single fit and ensemble. No true answers are accessed in the lookahead. Include the main layouts and a new partial-record experiment.

## Removing full records

Use eight fresh layouts of the same variable-depth family, seeds 2100 through 2107. Fit a single network per layout with the original protocol. Compare paired logs on the same half sample using all readings, a random proper subset, and exactly three readings per object. For the proper subsets independently include buttons with probability 0.8 and redraw empty or full masks. Keep terminal correctness for each practice object. The mask is independent of answers, target and route. No partial run sees any fully observed training object. Use the same test half for the three runs on a given layout.

In training only legal extensions observed in logs contribute to continuation targets. Terminal guess scores are always trained. At deployment allow all seven readings even for the three-reading control. Compare accuracy, route match and reading cost. Distinguish coverage in practice from the number needed for a single test. Separately prove what cannot be recovered from three readings in this family.
