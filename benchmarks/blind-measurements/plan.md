# Can the learner choose a pair without the reversal probabilities?

26 December 2026 · Local design before training, following [joint measurements](../joint-measurements/README.md).

## Problem

There are 100 links. We can read the reversal indicators of 51 distinct links on each fresh independent specimen. The number of reversals has fixed parity across specimens and mean one. The links may be dependent and have different, unknown probabilities. No endpoint comparisons, labels, hidden probabilities or free calibration specimens are available to the deployed chooser.

The previous uniform 29-specimen rule actually needs only the aggregate mean. Its proof counts reversals on uniform panels conditional on how many reversals there were. It never uses individual probabilities. Its lower bound still applies because uniform marginals are allowed. We will try to reduce the time to decisive evidence within the same maximum budget. A double hit is a conclusive even witness. Absent a double, the final rule requires nine single hits to declare odd. Fewer means even. We stop also when the remaining specimens could no longer bring the total to nine. Report final errors separately for each parity.

## Freedom for learning

Before fitting, preliminary arithmetic suggested that nine panels may each contain a completely arbitrary pair if the other 49 slots are uniformly random from the remaining 98 links. Keep the other 20 panels uniform. We will use specimen 1 for the first observation and allow the network to pick a pair on specimens 2 through 10. All 29 specimens and every observed link count towards cost. Prove the two 1% error guarantees under this schedule for **any** history-based choice, or disclose any failure. Investigate whether a tenth such choice breaks the supplied threshold. This schedule, the stopping rule and the endpoint decision are supplied.

## Learning from masked observations

Train only on synthetic 16-link systems, with panels of nine. Give every candidate pair a histogram of its past masked observations. On a blank specimen record how many of the pair were inspected. On a single-hit specimen also record whether that hit was in the pair. No raw link numbers, underlying reversal rates, true supports or preferred actions are features. There are eight bins in total. For comparison train a second scorer on individual counts of inspections and hits plus the history length and total singles, without the coincidence data.

One training record consists of one to nine earlier panels plus one new random panel from a single system. Keep cases without a previous double. Use all 36 pairs inside the new uniformly selected panel. Train one output to predict whether both links were seen to reverse, and one to predict whether the whole new panel gave any double. Each pair was chosen independently of the current reversals. No examples are labelled from outside a measured panel. Shared hidden layer of 24 ReLU units, logistic outputs and cross-entropy. Three initialisations for each representation. Select weights by mean validation loss across the two outputs on new 16-link systems. Keep the heads separate. The primary policy maximises the predicted whole-panel reward. The pair head is a secondary policy. Random ties, including where all we have is symmetry.

Use 160,000 proposed training histories and 24,000 validation histories. Within each history draw the parity and one of four mechanisms with equal chances. Even specimens are blank half the time and otherwise reverse a pair. The pair comes from a single hidden edge, three disjoint edges, a cluster of five edges or a broader graph with twenty edges. For odd specimens, draw from the same pair law and reverse one of its endpoints uniformly. Both parities have identical per-link rates for each mechanism. Shuffle the locations for every history. No complete observations in training.

## Evaluation commitments

Freeze both models before evaluating the 100-link systems. Use equal-cost common specimen histories to evaluate selected pairs as well as closed-loop trials on independently generated test systems. Compare with blind uniform panels, empirical counts and an explicit relation-based heuristic. Include tests with the alignment removed, tests with diffuse probabilities and unseen mechanisms, and a check on what equal marginal histories can conceal. Report losses as well as wins. No advantage over simple methods is presumed.

Check a further question. Could a useful network guarantee the identity of the best pair from a finite history, even in the one-hidden-pair case? Distinguish locating a pair, finding a witness and predicting parity. These are three different goals. The test design and numerical calculations will be recorded separately.
