# A follow-up check on the mixed-precision result

Local record by Rowan, 23 December 2026. Written after observing the primary 54 systems at depths 780–833 and their 54 matched controls, before generating or running the following variants. No external timestamp or independent experiment.

For each of the 54 depths take four more presentations of the same binary system. Use a fresh unit right-hand side, selecting a position from 0–395 other than 7, 104, 377, 305 and with nonzero cofactor. Shuffle equations and unknowns. Use Python random.Random with seeds 6200000 + 4*depth + trial for trials zero to three. Select the right-hand side first, then shuffle equations, then unknowns.

Measure relative error on the variable originally at zero-based position 396. Compare the direct mixed solver, whose standard fallback uses double precision, with a rule that re-solves using exact arithmetic whenever the solver reports a nonzero INFO, a negative ITER, or a nonfinite answer. Require a relative error of at most one part per million. Check against a separate rational solve in every case. Count all fallbacks and all misses. No post-hoc threshold change.

This is a sensitivity check. The underlying 54 designs are shared. No field accuracy or timing claim follows.
