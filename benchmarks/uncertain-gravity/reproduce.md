# Using the forecast and replaying the study

[Study](README.md) · [Interactive example](explore.html) · [Proof](theorem.md) · [Forecast method](experiment.md)

Use the repository layout. This directory imports [predicting-robustness](../predicting-robustness/README.md), which in turn uses the previous physics and order studies in neighbouring directories. The recorded environment was Linux with Python 3.12.3, NumPy 1.26.4, g++ 13.3 and OpenMP. The independent integrator, numerical collision example and illustration additionally use SciPy 1.15.3. Native libraries are built in temporary directories. Run from this directory with Python assertions enabled.

## The continuous example

~~~sh
python3 -B forecast.py --ring 256 --radius .00001 --ppm 1000
python3 -B forecast.py --ring 256 --radius .00001 --target -0.000047166031453642935 .00007163269558962759 --reference=-3.07325e-11
python3 -B forecast.py --ring 256 --radius .00001 --target -0.000047166031453642935 .00007163269558962759 --reference 4.33278e-7
~~~

These use the specified [circular ring and force bounds](theorem.md). The command calculates the required unit projection and a conservative sufficient precision from equation (3). The last two invocations give opposite decisions on the very same target state. Here the reference is a **unit** projection. The separate collision script prints the unnormalised projection used in equation (1). Divide that output by the printed vector norm to use it in the CLI.

## Forecast a general ring

~~~sh
python3 -B forecast.py --panel new --index 0 --radius .02 --periods 4
python3 -B forecast.py --panel new --index 0 --radius .02 --periods 8
python3 -B forecast.py --panel wide --index 17 --radius .1 --periods 1
python3 -B forecast.py --centre .2 1.35 .08 1.23 --radius .02 --n 512 --offset .19 --periods 4
~~~

The first three examples respectively use a separate projection from label 152, withhold a forecast and select a fixed line. The last one supplies a custom eccentricity, initial mean anomaly in radians, height and velocity. Use a power of two N ≥ 32 and a grid offset in label spacings. The computed panels use N = 256 or 512. A named panel supplies the size and offset itself. Set the force envelope in parts per million with `--ppm` (default 1000). The general mode requires a nonnegative eccentricity for the smallest tested orbit variant.

The command computes the time-aware forecast from the equations. It does not read any score tables. The default error allowance is R₀/4. Supply a different absolute allowance with `--noise`. To use a forecast, add `--target Z V` and, when needed, `--reference VALUE` with the specified scalar measured at the same deadline under the same law. The general mode is a numerical estimate. A new law can defeat its decision.

## Full replay

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B report.py
python3 -B bounds.py
python3 -B proof_tests.py
python3 -B design.py --jobs 14
python3 -B score.py --jobs 14
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B independent.py
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B collision.py --all
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B illustrate.py
~~~

If SciPy is available directly, use Python for the final three commands. To rebuild the tables in a working copy add `--write` to design and then score. Rebuild the self-contained HTML with `illustrate.py --write`. The default behaviour compares with the recorded data. Use fewer jobs on smaller computers. The computation involves no training. The prior learned order reader is used only to mark the nominal subset during scoring.

## Inputs and recording order

All centres are independent draws from the earlier [generator](../physics-of-order/physics.py). The standard range is eccentricity from 0 to 0.35, initial anomaly from 0 to 2π, height from −0.25 to 0.25 and speed from 0.45 to 1.60. Wide panels rescale eccentricities to 0 through 0.55. Standard radii are 0.00001, 0.002 and 0.02. Wide radii are 0.02, 0.05 and 0.10. Deadlines are 1, 2, 4 and 8 binary periods. Variants at 100 and 1000 parts per million reuse each ring.

| Panel | Seed | Centres | N | Offset | Purpose |
|---|---:|---:|---:|---:|---|
| pilot | 26001242 | 16 | 512 | 0.19 | Development |
| stress | 26001243 | 16 | 256 | 0.19 | Development, wide |
| new | 26001244 | 64 | 512 | 0.31 | Final |
| wide | 26001245 | 64 | 256 | 0.31 | Final, wide |

The [study record](plan.md) gives the sequence of decisions. All new and wide plans were stored before scoring. The reference step doubled integration resolution from 1,024 to 2,048 steps per binary period. The 25 tests per positive setting comprise 11 repeated planning scenarios, 12 withheld smooth forms and two nonlinear histories chosen from the nominal response. No actual instrument readings were used. We simulate the entire set of target/reference combinations implied by the chosen rule.

## Reading the tables

[Data files](data/) contain one plan and score table per panel and force allowance. Join by centre, radius, periods and ppm. There are twelve correlated views per centre at each allowance. Each table retains the nominal failures. Blank columns mean that the method stopped before computing those quantities.

* **Plans.** Start names the first positive label, with the next N/2−1 labels also positive. Nominal is R₀. Columns nz, nv give the nominal normal and pz, pv give the pooled normal. Common is the best pooled radius. Best_per_model allows a fresh orientation and threshold per scenario. Same_axis allows a fresh threshold only.
* **Rules.** The five and one prefixes denote unit subtraction for the first five and all eleven models. Raw uses a fitted coefficient and either height or velocity. Its reference code is twice the label plus 0 for height or 1 for velocity. Free uses the fitted coefficient on a projection, control uses a nominal positive support, and timed incorporates sensitivity. Unit subtraction has gain 0.5 in the normalised score. The physical threshold on the target minus the reference is twice the stored cut.
* **Policies.** Plain uses the eleven models and guard adds the first-order response to quarterly variations. A policy code of 0 means a line alone, 1 requests a projected reading and −1 withholds. Withheld proposals on positive rings still supply diagnostic stress histories. Bit b in a history means +δ for quarter b, starting at bit zero. A clear bit means −δ. Use only the first four times the period count.
* **Scores.** Code 0 denotes the original order, 1 an incomplete order and 2 a complete wrong order. Survivor is the opening half from the previous arc test, or −1 if ineligible. Intrinsic allows the best line separately per law. Intrinsic_full pools all 25 trials. Parallel permits a new threshold along the nominal normal. Suffixes known, interior, extra, time, smooth and all give the least clearance on the corresponding trials. Worst is a zero-based index in [score.py](score.py). Negative signed clearance means the proposed rule already fails before adding noise.

## Checks and limits

[Bounds](bounds.py) checks numerical inequalities from the proof with rational arithmetic. A full formal verification of the proof remains open. [Geometric tests](proof_tests.py) include 480 comparisons with all affine breakpoints and 1,680 reference checks against explicit sign enumeration.

A real centred difference at displacement 10⁻⁷ gave a worst scaled derivative discrepancy of 0.743 in the wider development sample. One projected derivative exceeded 56 million. The probe was too large to approximate that local slope. The [complex-step calculation](check.cpp) perturbs the force directly in a separate forward integration. It avoids subtracting near-equal states. Across the same 96 rings and directions the largest discrepancy was below 2 × 10⁻¹², scaled by one plus the largest absolute calculated derivative in each ring. The comparison concerns the derivative of the integrator. A reliable derivative need not approximate a finite change reliably.

[Independent integration](independent.py) uses DOP853 with eccentric anomaly as the independent variable. It restarts at quarter boundaries for discontinuous histories. It checked the limiting trial for all 19 false assurances of the time-aware rule, 12 close successes, seven losses of intrinsic tolerance and the one incorrectly nominated nominal half. All 39 checks passed. The largest tested clearance change in units of the allowed error was below 1.14 × 10⁻⁶. This is selective numerical validation.

The data comparison allows 2 × 10⁻¹¹ absolute plus 2 × 10⁻⁷ relative error on floats. Discrete choices and the generated HTML are compared exactly and may depend on hardware or library versions. In particular a tie between reference labels can alter which history is selected. Publication of the evidence is for review.
