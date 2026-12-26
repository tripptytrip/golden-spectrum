# Can the learner decide which changes to make together?

26 December 2026 · Local plan before running the study. Follow-up to [learning complementary panels](../learn-panels/README.md). All data are synthetic. The model, previous outcomes and analytic optimum are known to the investigator. This document and hashes are local records.

## Question

The previous 100-link policies with credit for the sole hit all chose one reading per link. Only 3 of 20 divided the specimens equally. The rest are strict local maxima for single-button changes. Can we find the missing moves using the same type of feedback, without seeing the two button groups, the wiring, right moves, the even rate, the target split or expected rewards?

## Fit

Draw independent fair masks on the scrambled buttons. The policy can see its actions, price and identity of the only visible hit, if there is one. Estimate first and second order coefficients of hit reward minus reading price from sole-hit frequencies and the other buttons' choices when each sole hit occurs. The mathematical identity motivating the estimator precedes the experiment. All 200 buttons are treated alike.

Compare a raw quadratic predictor against a deliberately structured version with shared linear term, mutually strongest exceptional interactions and one latent binary distinction. Learn the distinction from the residual matrix by fitting a single signed factor, binarising, then pooling coefficients by learned type. This supplies a prior about the *form* of the interactions. There are no labels, quota, supplied pair identities or requirement that partners receive opposite signs. Sign of the pooled contrast must come from observations. Test the alternative of pooling all ordinary interactions without a latent distinction.

At inference score **every** single and every unordered pair of flips of the binary decision. All-on, all-off, mixed, non-partners and changes of total count are legal. Take the highest strictly improving predicted move or stop, with deterministic ties. No expected reward or feedback from the evaluator while choosing. Compare against offering singles only. Fit from random masks on each fixed wiring, without access to incumbent decisions. A different wiring means fresh training.

## Primary test

Use all 20 archived long-run sole-hit decisions and the original synthetic wirings. At n = 100, even probability 3/4, price 1/(3n) per read, buy 15,360,000 **new** trials per wiring to train the interaction predictor. This is an additional budget equal to the old long run. Record intermediate fits at 240,000, 960,000 and 3,840,000. Keep every final run. Report how many reach the exact unrestricted optimum, any initially optimal policies damaged, accuracy of selected moves, number and types of edits and exact change in objective. Recount the old and new costs separately. Test a single-button menu, raw coefficients and the no-distinction control from the same observations. Measure reliability of inferred pairings and the latent split for evaluation only.

## Further checks

Freeze code before testing fresh wirings in separate runs. Test independently initialised masks, opposite and neutral mixtures, smaller sizes and a broken-feedback control. Separate these tests from improvements to past fits. Verify formulas by exact small instances. Seek a proof about the population predictor and make clear what remains empirical. Retain negative results, mark additional analyses and distinguish a learned predictor with a supplied search algorithm from learning the search algorithm itself.
