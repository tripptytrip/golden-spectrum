# Run a forecast and check the evidence

[Study](README.md) · [Derivations](mathematics.md) · [Study sequence](plan.md) · [Data](data/)

## Try a forecast without the stored measurements

Use Python with NumPy and g++ with OpenMP. Keep this folder next to [physics-of-order](../physics-of-order/README.md), [curvature-resolution](../curvature-resolution/README.md), [one-survivor](../one-survivor/README.md), [hidden-directions](../hidden-directions/README.md) and [three-body-directions](../three-body-directions/README.md). Run from this directory. The examples rebuild initial conditions from seeds. [forecast.py](forecast.py) does not read the data files.

~~~sh
python3 -B forecast.py --example stable --only-centre
python3 -B forecast.py --example stable --layers --audit --noise .001 --model-error .0001
python3 -B forecast.py --example miss --audit --noise .01 --model-error .0001
python3 -B forecast.py --centre .2 1.35 .08 1.23 --radius .02 --periods 4 --n 512 --offset .19 --audit --layers
~~~

Supply eccentricity, mean anomaly in radians, height and velocity in that order. Radius is the starting ring radius. Deadlines are 1, 2, 4 or 8 binary periods. N must be a power of two at least 32. Offset is in grid spacings. Very eccentric systems and long or close encounters require separate convergence tests. The CLI shares the fixed time step and Kepler solver of this benchmark. The numerical tests cover eccentricities only up to 0.55.

* **Centre only** gives a fifth-order forecast from derivatives on the nominal orbit, with an optional design suggestion printed in grid spacings.
* **Default** adds the ten-start estimate and the 16-direction screen. A tentative forecast can overestimate the margin.
* **Layers** gives conditional moves, combining the corresponding fixed line tests. A printed start is zero based. An original half contains m = N/2 consecutive labels starting there. A width h phase gives the first label of a run modulo h. Complementing a question leaves it unchanged.
* **Audit** simulates every heading, tests the proposed axis, calculates the full numerical margin of the specified half and names up to three states limiting any positive result. It does not run the measured-order reader. The optional decision requires both noise and model-error radii. The example bounds are hypothetical.

Check centre 0 at four periods gives a fifth-order estimate of 0.003357815 and an audited margin of 0.003353292 for labels 38 through 293. Its witness is 38 against 294. Challenge centre 75 gives a ten-point upper estimate of 0.023479342 and a full margin of 0.002713684 for labels 7 through 134. Its witness is 7 against the segment between 135 and 186. The latter reference order is incomplete.

## Reproduce all panels

The recorded environment used Linux, Python 3.12.3, NumPy 1.26.4, g++ 13.3 and SciPy 1.15.3 for the adaptive check. Temporary shared libraries are built from source. Use Python with assertions enabled. Decrease the job count on smaller computers.

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B report.py
python3 -B explorer.py
python3 -B proof_tests.py
python3 -B predict.py --jobs 14
python3 -B screen.py --jobs 14
python3 -B audit_axis.py --jobs 14
python3 -B score_rings.py --jobs 14
python3 -B witness.py --jobs 14
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B independent.py
~~~

If SciPy is already installed in the same environment, run the last script directly with Python. The first command after the export summarises saved results. The next checks the [offline viewer](explore.html) against the final panels. Regenerate it after rebuilding the data with `python3 -B explorer.py --write`. The generators compare with saved files by default. To rebuild the CSVs in a separate working copy, pass `--write` to predict, screen, audit_axis, score_rings and witness in that order. The development comparison reuses [earlier reference data](../curvature-resolution/data/sparse.csv). Floating comparisons in the replay allow 10⁻¹² absolute plus 10⁻⁷ relative error. Axis signs, ties and near-zero margins may vary across platforms.

### Sampling plan

Each centre contributes three radii and four deadlines. Draw independent uniform coordinates in the [existing generator](../physics-of-order/physics.py) with eccentricity from 0 to 0.35, phase from 0 to 2π, height from −0.25 to 0.25 and speed from 0.45 to 1.60. Standard radii are 0.00001, 0.002 and 0.02. Wide panels stretch eccentricity to 0.55 and use radii 0.02, 0.05 and 0.10.

| Panel | Seed | Centres | Labels | Offset | Original order | Incomplete | Wrong complete | Eligible |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Development | 26001228 and 26001231 | 128 + 80 | 512 | 0 | 752 | 1,337 | 407 | 406 |
| Fresh | 26001237 | 128 | 512 | 0 | 454 | 844 | 238 | 238 |
| Wide | 26001238 | 64 | 256 | 0.375 | 2 | 598 | 168 | 157 |
| Check | 26001239 | 128 | 512 | 0.19 | 472 | 813 | 251 | 251 |
| Challenge, wide | 26001240 | 128 | 256 | 0.19 | 8 | 1,197 | 331 | 320 |

The first two development samples match the earlier code and all eligible half margins to absolute error below 10⁻¹¹. Development centres 128 through 207 correspond to earlier centres 0 through 79 in the second sample. The initial 210 irregular orders are the eligible first-sample orders for which the alternating question does not move to width 256.

The recording order is documented in [plan.md](plan.md). Fresh and wide were first tests for the half and layer proposals. The additional screen was developed after seeing these results. Check and challenge were held back for the frozen prediction and screening rules. The direct hull comparison on all computed points and the supporting-label study were follow-ups on those same cases. These are internal simulation tests. They are neither external validation nor a formal preregistration.

### What the files contain

The keys are centre, radius and periods within each panel. Rows are ordered by these keys. Each physical panel has its own file prefix.

| File suffix | Role |
|---|---|
| halves | Central estimates, candidate phases, numbers of positive patterns, best ten-start axis, final alternating proposal and suggested rotation. The angles count is the number of distinct starts for all layer candidates together. |
| layers | One row per candidate destination width h in every view. Phase −1 means no proposal. |
| guard | Extra fixed-direction screens except on development. The counts include the original ten, adjacent boundary points and the regular grid, with duplicates removed. |
| lower | Fixed-axis lower limit and direct convex hull radius on the virtual ring. |
| reference | Measured-order code 0 for original, 1 for incomplete and 2 for wrong complete. The margin column refers to the eligible survivor. The chosen column evaluates the proposed ten-start split regardless of eligibility. Tangent and rotated compare the grid design on fresh. A rotated value of −1 means untested. |
| parents | Direct matches on eligible orders. Each row records a destination h, its reference phase, weakest parent and smaller outer-parent radius. Missing moves use phase −1 and zero margin. |
| witness | Additional check and challenge labels from the full virtual ring. Point against opposite for a pair. Other gives the second end of the opposing segment for a triple. Missing labels are −1. |

The forecast step uses 2,048 sixth-order composition steps per period. The reference renders complete rings separately at 4,096 steps. The sparse calculation follows selected directions from [model.cpp](model.cpp) and uses a hull difference algorithm from [support.cpp](support.cpp). The reference uses the earlier independent [order reader](../physics-of-order/compare.py) and [arc conditions](../curvature-resolution/survival.py). A wrong complete ring must open with every proper prefix consecutive, and satisfy the earlier short-step and triple conditions. Layer matches are checked by direct binary comparison. Every measured parent margin has a supporting-axis check when positive.

## Scoring and checks

A 1% success needs the correct identity and absolute relative error at most 0.01. The nominated-half screens instead compare with the full reference for the **same proposal** on every view. Their retention rule is U > 0 and gap ≥ U/1.01. The two final panels used 22–28 distinct simulated starts for the smaller screen or 38–44 for the larger. The full-direction bracket uses all N.

| Panel | Fifth order | Two plus fifth | Six | Ten | Ordinary moves within 1% / actual | Extras | Alternating within 1% / actual | Extras |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Development, 406 eligible | 327 | 395 | 405 | 406 | 880 / 880 | 0 | 75 / 75 | 1 |
| Fresh, 238 | 188 | 231 | 237 | 237 | 561 / 562 | 3 | 48 / 48 | 0 |
| Wide, 157 | 88 | 123 | 149 | 149 | 109 / 109 | 4 | 6 / 6 | 0 |
| Check, 251 | 213 | 249 | 251 | 251 | 543 / 543 | 3 | 45 / 45 | 1 |
| Challenge, 320 | 184 | 260 | 309 | 312 | 201 / 201 | 7 | 6 / 6 | 0 |

The outer-parent comparison counts an interior loss when the weaker outer radius exceeds 1.000001 times the minimum over all parents. No such loss occurred. Median absolute relative errors of the pure parabolic radius on true ordinary moves were 83.27% on fresh and 218.52% on wide. Halving the destination from four to two could be compared in 67 final check views and 28 challenge views.

The full bracket is a numerical check on the same integration grid. A reference value at twice the resolution lay outside such an interval by up to 9.82 × 10⁻¹⁰ in absolute units across the two final panels. Direct positive margins changed by at most 0.00219% relatively. All nine misses retained by the smaller screen were confirmed with DOP853 in eccentric anomaly, along with 15 selected earlier exceptions. See [independent.py](independent.py) for the exact list and comparison criteria.

The geometric unit tests include 10,160 individual parabolic margins, 400 comparisons with an earlier independent convex hull routine, and degenerate segments. The largest relative discrepancy in the parabolic checks was below 1.3 × 10⁻¹⁰. These are tests of the calculation under a specified model. A failure to model a real force, a different coordinate metric or errors correlated across observations could change the physical decision.
