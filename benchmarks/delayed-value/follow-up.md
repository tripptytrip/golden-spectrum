# Follow-up test after the frozen comparison

The five population cutoffs differ. On the six-button equal-pair test the untuned policies reached only 22.5% first-choice accuracy even at 2,048 examples per cell on average, while direct empirical planning reached 100% on the same 128 layouts. Zeroing the eight hidden offsets helped a little. This adjustment was exploratory and included in the first scoring run after inspecting the frozen weights.

For the next test keep the five fits frozen. Compare original and zero-offset variants, and replace the weighted average over candidate follow-ups by the value of the most strongly attended one. Also test sign symmetrisation with zero offsets, which should reduce to the direct rule in the hard choice limit. No new training.

Generate 256 fresh six-button equal-pair layouts per depth at 8, 128 and 2,048, with seeds 970000 + depth. Average across the five fits within layout. Give the direct calculation the same calibration data. Include a second fresh test on a perturbed layout with the same count of active opportunities per pair and varied overlaps. In this second test every non-routing button assigns four of its five neighbours to a common gate and the other to the next gate. Use seeds 980000 + depth. Report the result even if the changes make it worse. This is an internal follow-up, with no independent validation.
