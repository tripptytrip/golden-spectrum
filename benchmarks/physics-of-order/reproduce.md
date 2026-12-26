# Reproducing the physics and the decision tests

[Main results](README.md) · [Derivations](mathematics.md) · [Study sequence](plan.md)

Keep this directory beside [one-survivor](../one-survivor/README.md), [hidden-directions](../hidden-directions/README.md) and [three-body-directions](../three-body-directions/README.md). Run here with Python assertions enabled. The replay used little-endian Linux, Python 3.12.3, NumPy 1.26.4 and g++ 13.3 with C++17 and OpenMP. Native code builds in temporary directories. The independent solver additionally used SciPy 1.15.3.

## Ask about one starting state

```sh
python3 -B probe.py --centre 0.35 3.141592653589793 0 1.2 --radius 0.00001 --periods 4 --n 512 --query
```

The centre gives eccentricity, initial mean anomaly in radians, height and velocity. State j starts at angle 2π(j + offset)/N. Use a power of two N ≥ 8, up to the resolution where the projections remain numerically distinct. The supported times are 1, 2, 4 and 8 binary periods.

For this example, earlier centre 183, the stretch is about 1,152 and the quadratic score is 466.04. The reduced bend of 932.10 exceeds both thresholds, 2.00004 and 740.26. The proposal is the 256 consecutive starts beginning at index 2, or their complement. Look up trials 1 and 257 to check a proposed half of anonymous records. Both landing on the same side rules it out.

Without `--query`, [probe.py](probe.py) uses only the centre and its variations. With that option it also integrates the two trials to refine the boundary prediction. In this case the prediction remains 2, in agreement with [the earlier evaluation](../one-survivor/data/certificates.csv). The script has no access to an anonymous grouping or its true identities. A real identity check would require a known correspondence for those two trials.

## Full replay

```sh
python3 -B check_model.py
python3 -B study.py --jobs 12
python3 -B crosscheck.py
python3 -B figure.py
```

* [check_model.py](check_model.py) compares both thresholds against the median chord extrema at 112 grid orientations, reads both sides of both thresholds and checks an intermediate complete order.
* [study.py](study.py) regenerates the four samples, checks the earlier records and all 473 surviving phases, and compares the CSV and JSON files. Use fewer jobs on smaller machines. The original replay took a little over a minute with 12 jobs. Only `--write` replaces those data. The score test checks equivalence with the direct quadratic reader on every prediction row. Numerical results, especially for close projection angles, can depend on the build.
* [crosscheck.py](crosscheck.py) integrates in eccentric anomaly using adaptive DOP853 and direct second variations instead of the [kick accumulation](variation.cpp). It checks the new miss at centre 95, radius 0.02, eight periods, and the four stress failures at centres 5, 34, 45 and 62. It checks median chords, compares recovered cycles, searches all question matches and varies the sampling resolution on the four failures and centre 183.
* [figure.py](figure.py) renders [sampling.svg](sampling.svg) from centre 183 and the stored counts. Each image removes its own tangent map. Independent axis scaling makes the two branches nearly coincide at four periods.

## Inputs

Each centre has three radii and four deadlines. The reference solver uses 4,096 steps per binary period. Each new draw uses NumPy default_rng and four successive vectors uniform in eccentricity from 0 to 0.35, phase from 0 to 2π, height from −0.25 to 0.25 and speed from 0.45 to 1.60. Upper endpoints are excluded. The harder panels rescale eccentricity by 0.55/0.35. [physics.py](physics.py) and [veto.py](veto.py) specify the generators at full precision.

| Panel | Centres | Seed | Radii | Starts |
|---|---:|---:|---|---:|
| Earlier (old) | 192 on the [grid](../three-body-directions/simulate.py) plus 128 drawn | 26001226 | 0.00001, 0.002, 0.02 | 512 |
| New | 128 | 26001228 | 0.00001, 0.002, 0.02 | 512 |
| Stress | 64 | 26001229 | 0.02, 0.05, 0.10 | 256 |
| Separate identity check (guard) | 128 | 26001230 | 0.02, 0.05, 0.10 | 256 |

The new panel also uses every fourth, even and odd row of the same 512 trajectories. These are paired comparisons. Views from one centre share physical parameters. [centres.csv](data/centres.csv) lists the first three panels rounded for display. The guard panel is generated separately for identity checks and forecasting.

## Reading the files

* [predictions.csv](data/predictions.csv) uses 0 for original, 1 for incomplete, 2 for wrong complete. The three predictors are the two thresholds with the middle called incomplete, the one-direction map read directly and the full quadratic map read directly. The relative residual measures the omitted fraction in tensor norm. The trace, linear, single and pair phases predict the first index of a half, modulo N/2. A survivor of −1 indicates no unique half scored. The arc, perfect and exact-order flags are evaluated only for wrong complete views. See [compare.py](compare.py).
* [anchors.csv](data/anchors.csv) uses row shuffling with seed 112802. The selector starts its half at the largest step divided by the sum of the two neighbouring steps. The identity checks compare this proposal with the fixed height diameter and the sampled diameter closest to the least stretched input direction. The evaluator uses every identity to score correctness. A −1 marks an unavailable result.
* [value.csv](data/value.csv) reports the fraction of squared error removed, averaged with equal weight per view in [summary.json](data/summary.json). For each observation time of 1, 2 or 4 periods, [value.py](value.py) uses 64 randomly chosen outcomes at twice that time to estimate mean height and velocity for each side. It scores on the remaining 448 or 192 states. All splits use the same calibration cases per view. The random generator uses seed 620311 over new, stress and guard, then centre, radius and time. Declining earns zero improvement. The calibrated choice uses lower training loss between the local split and the principal axis, favouring the latter on ties.
* In the summary, model matrices have prediction rows and actual columns. Transition matrices use the smaller sample on rows and 512 on columns. The forecasts use only the main resolution of each panel. All physical scores concern deterministic simulations with finite sampling and no added sensor noise.
