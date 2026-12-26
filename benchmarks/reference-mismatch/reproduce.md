# Run the predictions and replay the evidence

[Study](README.md) · [Circular proof](theorem.md) · [Moving-centre proof](moving-centre.md) · [Numerical methods](experiment.md)

The [interactive example](explore.html) is a standalone HTML file. Download it and open it locally. It needs no server or network connection. The sliders illustrate the proved circular bounds. The second panel uses recorded nonlinear solutions.

Run the commands below from this directory in the repository. The circular examples are self-contained. Other scripts reuse [uncertain gravity](../uncertain-gravity/README.md) and its sibling physics studies. The recorded platform was Linux, Python 3.12.3, NumPy 1.26.4, SciPy 1.15.3, python-flint 0.9.0, g++ with OpenMP and assertions enabled. Compilation uses temporary directories. There is no network training.

## Circular instrument

~~~sh
python3 -B circular.py --difference 160
python3 -B circular.py --difference 162
python3 -B circular.py --difference 165
python3 -B circular.py --n 512 --difference 80
python3 -B circular.py --difference 160 --target -0.00004697461975104307 0.0000725103280577613 --reference 0.00005963052703330511
~~~

The difference is a cap in ppm on the absolute difference of the two fractional corrections. Defaults for N = 256 are 1,000 ppm per law and r = 0.00001. Otherwise δ defaults to sin(π/N)/12.5 and r to δ/100. Override them with `--ppm` and `--radius` within the [proof conditions](theorem.md).

The first three cases give a guarantee, an open case and an impossibility. Outside the proved region the tool withholds a decision. Inside it the tool prints the reference start, the unit direction to measure and a conservative sufficient error allowance in physical coordinates. Supply the target state and the reference projection in those same units. The last case returns **below**, using the target at +1,000 ppm and the reference at +840 ppm. The code assumes the readings and supplied bounds obey the model. It cannot infer those assumptions from the readings. Floating-point output rounds the thresholds.

## Moving centre

~~~sh
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B scaling.py --centre 0.2 0.13 1.05
~~~

The arguments are eccentricity, central height and velocity. Start at pericentre and observe one period later. This example gives a leading coefficient 0.502855… multiplying r sin(π/N) and a reference direction near (−0.987672, 0.156535). The estimate uses the [moving-centre assumptions](moving-centre.md). It has no finite certification. The calculation searches a time grid for sign changes and refines them. Check numerical conditioning and convergence before extrapolating to other trajectories.

## Full replay

~~~sh
export OPENBLAS_NUM_THREADS=1
python3 -B report.py
uv run --no-project --python /usr/bin/python3 --with python-flint==0.9.0 python -B check_bounds.py
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B circular.py --test
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B scaling.py
python3 -B wider.py plans --jobs 14
python3 -B wider.py scores --jobs 14
python3 -B pooled.py --jobs 14
uv run --no-project --python /usr/bin/python3 --with numpy==1.26.4 --with scipy==1.15.3 python -B checks.py
~~~

The plain Python commands use NumPy. If all dependencies are installed, use plain Python throughout. Use fewer jobs on smaller machines. By default the scripts compare regenerated results with the recorded tables. To rebuild the evidence, add `--write` to scaling, both wider commands and pooled, then run `python3 -B report.py --write` to regenerate the HTML from [its template](view.html.in). Keep the original files for comparison. Floating-point comparisons use the earlier study's tolerance of 2 × 10⁻¹¹ absolute plus 2 × 10⁻⁷ relative. Discrete choices and HTML must agree exactly. Ties can depend on the CPU and libraries.

[check_bounds.py](check_bounds.py) uses 160-bit Arb ball arithmetic on elementary functions, piecewise trigonometric integrals and the limiting root bracket. This checks numerical inequalities in the argument. It does not formalise the proofs. [circular.py](circular.py) runs nonlinear paired examples at six resolutions plus branch and noise checks on oscillator states. [checks.py](checks.py) enumerates the quarterly constraint vertices for up to four quarters. It also recomputes selected challenges using DOP853 in eccentric anomaly, restarting at every quarter. It includes exceptions and the two closest results to the decision threshold per panel, method and test collection, deduplicating identical comparisons.

## Reading the data

[Study record](plan.md) · [All seven tables](data/)

The three moving centres use 256, 512, 1,024 and 2,048 labels. In [scaling.csv](data/scaling.csv) modes 0, 1 and 2 are the boundary, the amplitude increase and the redirected difference respectively. The columns ratio_T and ratio_R are physical half distances divided by the actual nominal noise allowance computed numerically. Expected is the predicted limiting ratio for that construction.

For the wider panels, sample 64 centres per panel with the [previous generator](../physics-of-order/physics.py). The ranges are initial mean anomaly 0 to 2π, height −0.25 to 0.25 and velocity 0.45 to 1.60. Use grid offset 0.23 and deadlines 1, 2, 4 and 8 binary periods. Panels are indexed separately from zero in order of centre, radius and deadline.

| Panel | Seed | Eccentricity range | Labels | Radii |
|---|---:|---|---:|---|
| Standard | 26001247 | 0 to 0.35 | 512 | 0.00001, 0.002, 0.02 |
| Wide | 26001248 | 0 to 0.55 | 256 | 0.02, 0.05, 0.1 |

* **Plans** use 1,024 integration steps per period. Policy −2 means no nominal separation, −1 means withhold, 0 selects a line alone and 1 selects a reference. The last group has detailed forecasts. Start is the first of N/2 consecutive positive labels. Nominal is R₀. The projected target minus reference is compared with the stored cut. Limit is in ppm. Initial and slope give the limiting label's clearance at zero and its loss per unit fractional difference.
* **History codes** use one bit per quarter, earliest in the low bit, set for positive. Combine common signs times δ−D/2 with separate target and reference signs times D/2. The four relative caps are shared, half, edge and beyond. Fixed, shift and choose denote the three 160 ppm policies. Suffix i identifies the challenged label.
* **Scores** use 2,048 steps per period. Margin is the least signed clearance over all labels after subtracting the noise cost, divided by 2ε. Worst identifies a minimiser. Selected gives the clearance on the nominated label. A positive margin passes.
* **Pooled** records the minimum over the expanded eligible set for each cap. Code 0 is nominal. Codes 1 to 14 give each of shared, half, edge, beyond, fixed, shift, choose in order, with odd codes direct and even codes reversing both signs. The seven tests can reuse identical histories. The two independent forces in each pair always meet the specified cap.

For example, inspect row 216 of the wide tables (data index starting at zero). The first-order cap of 160.453 ppm suggested the original rule would survive 160 ppm. Its actual margin was −0.00854 in noise units. A threshold change sufficed in the expanded tests.
