# After seeing the counts

The early views all matched. On the later Sitnikov views, 1,178 of 2,304 had 511 outputs, but only 938 matched the answer key. We selected the following checks after seeing that discrepancy.

1. Can a correct hierarchy and a mistaken one be exactly the same binary table after renaming the states? Use disagreements among first-round readings to propose a cyclic order on the **anonymous** rows. Certify it by regenerating the complete model on that order and comparing every question in its own layer. Only then consult the actual order. Compare with sorting the two observed coordinates around their mean, which knows to seek an order.
2. Can an unlabelled second view warn us? For the same centre and radius take snapshots at neighbouring deadlines among 1, 2, 4 and 8, using common anonymous row identities. Report cases where both shapes pass, cases where all partitions also agree, and error counts after agreement. Keep rejections. No deadline before one is used for this comparison.
3. Check the learned operation with exact and damaged binary observations on new grids. Include a bank with the right size but independent random columns, a missing first answer, and an asymmetric one-cell error. Keep both successful and failed tests. These extra tests address identifiability and robustness. They are exploratory.

After seeing 32 deeper choices and 23 gains in the first calibration split, check how much comes from the previously highlighted setting (centre 184), how much the third and later layers add beyond the first two, and whether the direction of the average difference survives changing the 64 calibration identities. Repeat on the same simulations with the next nine seeds. This measures sensitivity to calibration. It supplies no new physical trials.

A further ambiguity follows from convexity. Check a shuffled sample of the open parabola (t,t²) with the same reader, using increasing t as the reference order. The points give a convex polygon when joined cyclically. This tests what can be inferred about the physical shape from the binary table. Also repeat physical recovery at half the integration resolution to check sensitivity of the comparisons to small changes in the measured pairs.

All 240 complete but wrong tables have a total of one correct question. Check which layer it lies in and how often a single known opposite pair would survive. This is an additional assumption about the starting states, outside the anonymous experiment. Test all 256 possible pairs and the corresponding test with all 256 first questions. For the double failure, examine the complete inferred order and compare it to the true order.

Given that sorting the raw observed directions around their centroid recovers every successful Sitnikov reconstruction, test whether the cyclic order certified by the binary answers agrees with that polar order. Test equality up to shifts and reversal directly from the two observed coordinates. This diagnostic uses a geometric assumption about the measured pairs, with no initial labels. It is motivated by these data and needs fresh validation.

## New physical sample after the diagnostics

All wrong copies in the 2,304 late views shared exactly one first question with the truth. A check on the two trials starting at height offsets +r and −r with unchanged velocity rejects all 240. The two states must receive opposite answers on **every** first question. This uses a pair of identified trials. The observed polar order also agreed with the inferred order on 118 incorrect cases.

Check the fixed height pair once on a fresh simulation. Use 128 centres with independent uniforms for eccentricity on [0,0.35), binary phase on [0,2π), height on [−0.25,0.25) and speed on [0.45,1.60), drawn in that order as four vectors from NumPy default_rng(26001226). Retain the same three radii, four deadlines, 512 offsets, original integrator with 4,096 steps per period and frozen seed 2601. This gives 1,536 new late views. Report all failures, the number passing the shape test, the number passing the extra check, and how often other opposite pairs or first questions agree with the wrong copies. No extra training. This tests whether the check transfers. It cannot establish a universal guarantee.

## Clarification after the depth comparison

Here “one correct question” means one matching partition in the same layer, as defined by the original scorer. The [next study](../one-survivor/README.md) also counts partitions that reappear in different layers.
