# Reproduce the timing calculations

[Overview](README.md) · [Instrument](instrument.py) · [Interactive version](explore.html) · [Study record](plan.md)

Download [explore.html](explore.html) to open the illustration offline. It embeds the numerical results and 71 checked pairs of outward-rounded time bounds. The displayed directions are rounded for illustration. Use the calculator to obtain a matching sensor coefficient and threshold.

## Environment

The scripts are self-contained within this directory. Run from here, with assertions enabled. The recorded environment used Linux, Python 3.12.3, NumPy 1.26.4, SciPy 1.15.3 and python-flint 0.9.0. The following creates a temporary environment with uv. Alternatively install the three packages in a suitable existing environment.

~~~sh
uv venv --python 3.12 --seed /tmp/gs-reading-env
uv pip install --python /tmp/gs-reading-env/bin/python numpy==1.26.4 scipy==1.15.3 python-flint==0.9.0
source /tmp/gs-reading-env/bin/activate
export OPENBLAS_NUM_THREADS=1
~~~

## Instrument for the finite example

~~~sh
python -B instrument.py --time 0.011 --clock 0.0000001
python -B instrument.py --time 0.011 --clock 0.0000001 --reading 0.353595
python -B instrument.py --time 0.01149076
python -B instrument.py --time 0.011490765
python -B instrument.py --time 0.01149077
python -B instrument.py --height-only
python -B instrument.py --fraction 0
python -B contact.py --fraction 0.25
~~~

Use the [finite experiment](finite.md), with an exact central start (1/√8,0), ring radius 0.00001, 256 labels and a time-dependent force allowance of 0.1%. The decision is relative to the central starting height. The force uncertainty and the relevant half-gap h are fixed. The fraction argument specifies an absolute sensor error bound as a multiple of h. Its range is 0 through 0.70. The default is 0.25. The height-only comparison uses 0.25.

If the requested time is omitted, the program proposes an earlier schedule and checks it against the allotted clock uncertainty. Any supplied clock uncertainty is a bound in the same time units as the measurement. Keep the direction and threshold fixed at their printed scheduled values. Include rounding and sensor calibration errors in the error budget. The direction is defined by the printed ℓ and normalisation formula. The separate decimal coefficients are rounded.

The first example prints the recommended schedule with timing slack. The second supplies an illustrative reading and returns above. The next three give a certified schedule, withhold inside the narrow enclosure, and show impossibility. The calculator uses [verified sufficient bounds](bounds.py) and can withhold when its own estimates have insufficient slack. Its bracket is for an exact clock.

[contact.py](contact.py) solves the [exact characterisation](contact.md) using DOP853 and a nonlinear root finder. It prints the time of contact, the tilt, the two switching times, the two measurement weights and the midpoint of the two extremal readings. At contact those readings permit opposite answers. Use the independent instrument for a time strictly before contact. The numerical solver alone does not certify a decimal threshold.

## Wider prediction

~~~sh
python -B predict.py --centre 0.2 0.13 1.05 --n 1024
python -B predict.py --pilot
~~~

The centre arguments are eccentricity, height and velocity at pericentre. N must be a multiple of four. The example gives a leading estimate near 0.30839 and a corrected local contact near 0.26395, with unit projection roughly (0.99133,−0.13136). The central calculation uses the [wider experiment](experiment.md) with r = sin(π/N)², δ = sin(π/N)^(5/2), and error h/4. It assumes a single change of sign in the projected response. It may withhold a prediction. Numerical predictions do not certify other orbits or untested histories.

## Replay

~~~sh
python -B bounds.py
python -B contact.py --test
python -B test_instrument.py
python -B predict.py --jobs 8
python -B score.py --jobs 8
python -B check_flights.py --jobs 8
python -B report.py --jobs 8
~~~

The first three commands check the numerical inequalities, recompute contact with two step limits and exercise the decisions and clock estimates. The remaining commands compare the variational predictions, nonlinear scores, independent solver checks and reported results with the recorded evidence. Use fewer workers on smaller systems.

To regenerate tables in a separate copy, run predict, score and report with `--write` in that order. The default behaviour compares against the tables with tolerance 10⁻⁹ absolute plus 10⁻⁷ relative. The HTML is compared exactly. The [template](view.html.in) uses the plans, scores and finite bound calculations. The proof itself is a mathematical argument in prose. The checks do not constitute formal verification.

## Tables

Indices 0–3 are pilot flights. Indices 4–19 are fresh flights. Each has four correlated choices of N and three candidate times. The [plan](plan.md) gives the seed and recording order.

* [plans.csv](data/plans.csv) stores the central inputs, leading short-time estimate, candidate factor, physical time, eccentric anomaly E, physical and anomaly switch times, unit direction, predicted half distance in units of h and the sixteen continuation coefficients. The last coefficients use fractions of δ with the nominal force sign factored out. The measured target is never an input to planning.
* [scores.csv](data/scores.csv) joins on index, N and factor. Upper and lower are the paired half distances divided by the allowed error on the two arcs. Worst is the smallest signed projection distance from its nominal arc threshold divided by that error. Terminal is the larger final half distance in error units. Arc slack is the least signed recovered arc coordinate after allowing for final error. A positive value permits the arc choice on those histories.
* [limits.csv](data/limits.csv) contains a separate variational calculation for exponents 8, 14, 24, 32, 40 and 48 in N = 2 to that power. Only a centre and its sensitivity are integrated. The ratio compares the simple leading time with the corrected contact. Switch is the switch time as a fraction of the measurement time. Tilt is the magnitude of the velocity coefficient relative to the height coefficient, divided by the measurement time.
