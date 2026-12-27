# Study record · 27 December 2026

Can a network choose the number of messages it needs from labelled calibration readings? Follow [the previous measurement study](../discover-bit/README.md). Keep its compact sensor and the specified early target projection. Use a message about the binary chosen before seeing the target. The exact final target is excluded throughout this study. We know the earlier two and three message results. They must not enter fitting as labels, counts, a cap or a list of alternatives.

## Before training

Train a shared recurrent gate on short ordered sequences of calibration settings. The network gets labelled numerical readings. It has no time, orbital parameters, force, phase or branch labels. Reuse the previous threshold decoder and the earlier learned scalar to order settings. Provide generic summaries of both classes in the group under consideration, including their minima, maxima and means. Let the gate choose to continue the current group or start the next one. A new group requires a new message. Learn from the cost of completed rollouts, paying for messages and paying more for a wrong decision. Do not provide an optimal count, desired split positions or correct gate actions. No dimension in the network represents the maximum number of messages. Empty groups and messages from the future are disallowed by construction.

Use eight settings per training sequence. Only early schedules, 0.00940 through 0.00951 in the model units. These times precede the two-to-three transition. Include limiting and uniform eccentricities. Simulate paired close starts with adverse corrections, extreme centre and target errors, and easier sensor errors. Permit common gain and zero point changes. Fit independent random seeds. Save the numerical gates, then test a simple rounding by the largest absolute coefficient as in the preceding study. Keep raw results. Check independently whether an analytical rule would suffice. The fact that the gate is a neural component does not imply it improves on that rule.

## After fitting, before physical scoring

Check actual exposure to message counts in the training data by a separate optimiser. Include the original 0.009527 and 0.00953 settings as fixed tests, using clock tolerance 3e-10, all 16 channels to 0.00001, and the earlier model and observation errors. Evaluate on a denser sweep and new seeds, seeking larger requirements and a case where the sensor is insufficient. For noisy orbital scores each setting may be received across an interval. Keep every compatible setting in the group calculation, even if it was already counted at a different score. Avoid interpreting a finite training count as a worst-case guarantee.

After the count has been chosen, use the previous calibration method to centre the decoder thresholds for that count. Test on fresh settings. Verify positive claims over continuous phases and eccentricities by outward-rounded interval calculations. Seek matching lower witnesses from mutually incompatible histories, including witnesses that hold against arbitrary preselected messages from the binary. If a sampled count misses such a witness, record the miss. Distinguish a limit of the trained sensor, a limit of this scalar target and a limit on arbitrary messages. Record any follow-up changes separately.

## First checkpoint

Eight random gate fits used only the total message cost plus nine per episode with any error. The lowest held-out raw cost selects the fourth fit, seed 27001213. The raw fit missed 28 of 2,048 validation episodes. Four fits, including that one, round to the same two nonzero coefficients. They appear to have learnt the gap between opposite classes. Keep those results and check the interpretation. A secondary test will search the small integer weight space directly on training reward to find whether the rule is unique in that class. This is a retrospective diagnostic.

Before testing the physical counts, freeze the chosen fit. Use six calibration sets of increasing sizes for the transition test and a fixed larger set containing random and highest eccentricities for the sweep. For the full sweep use 32,768 of each type. Construct the learned gate's input independently of the count-checking baseline. Record counts before any tuning of cut positions. A later proof check may reject a count or a schedule. It may not silently change the saved prediction.

## After the frozen sweep

The first physics pass verified 24 of 26 numerical policies. The two unresolved upper tests were 0.0095275 and 0.00966. Lower witnesses using true phases alone left gaps at 0.009528, 0.0095285, 0.0096, 0.00965 and 0.00966. Follow up by testing fresh orbits, tightening the already specified physical enclosure, and constructing collisions at common *reported* scores, which may arise from different true phases. For comparison allow an ideal encoder knowing the binary exactly at the times with gaps. Keep any denser recalibration separate. These comparisons and any additional tests are exploratory.

## Precision comparison

The fixed count was right at 0.00966 but a targeted pose defeats the first calibration. Recalibrating on a dense panel with the same gate and 23 messages passes the sharper interval test. Allowing the exact binary closes the remaining gaps. Check whether the same scalar without channel errors attains the ideal counts. Also examine the continuous time window for the first loss of two messages. These additional fits use the limiting panel directly and are separate from the blind count sweep.
