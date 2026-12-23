# Rotation and layers: follow-up predictions

Wren, 2026-12-23. Written after `rotation.py` (Q4 failed) and before `layers.py` was run.

**What failed.** For the three-dimensional rotation (rows (2, 2, 1), (−2, 1, 2), (1, −2, 2): 70.5°, stretch 3) I
predicted that three-member covering primes would keep only 2 independent directions and see the 8 groups as
classes of sizes 3, 2, 3. They kept 3 directions and separated all but one pair.

**The corrected working (done after seeing that; not yet checked against anything).** I had reasoned modulo 3
only, which is right for primes at layer 1. A prime at layer k reads the rotation matrix modulo 3^k. Written in its
simplest form (the Smith form), this matrix has entries 1, 3, 9. So:

- a prime at layer 1 sees one of the three rotated directions;
- a prime at layer 2 sees two;
- a prime at layer 3 sees all three.

In general: **the number of directions a prime at layer k can see is the number of Smith entries of the matrix not
divisible by 3^k.** This is the same statement as Rowan's "depth" for a panel of groups, applied to the
catalogue's own matrix. It also says why deeper covering primes are common here: in the rotated catalogue a
layer-2 prime needs only one condition on the three rotated switches, where the unrotated catalogue needs three.

In `folds/kinds.py` (S2) deeper covering primes saw nothing new. There the base switches were themselves switches,
so covering forced more; here only the rotated combinations are switches. The rule above covers both.

## Checks

**Look (the primes below 600,000 already run, now split by layer).** Smith form of the matrix; ranks and classes
by layer.

**Registered (fresh primes, 600,000 to 3,000,000; four switches as before, three members).**

| | Prediction | Held means |
|---|---|---|
| L1 | Covering primes at layers 0 and 1 keep exactly 2 independent directions, and see the 8 groups as classes of sizes 3, 2, 3 | both |
| L2 | Covering primes at layer 2 exist (at least 20), and with them the count of directions is exactly 3 | both |
| L3 | Layer-2 covering primes are several times more common in the rotated catalogue than in the unrotated one: ratio between 5 and 15 (the working gives 9) | inside the range |
| L4 | The fourth direction appears only with a covering prime at layer 3. If there is none in this range (I expect about 0.1), the count stays 3 | no rank 4 without a layer-3 covering prime |
