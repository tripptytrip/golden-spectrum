# Reproduce the unknown-model study

[Overview](README.md) · [Physical proof](binary.md) · [Endpoint proof](endpoint.md) · [Unknown functions](theorem.md) · [Numerical tests](experiment.md)

Open [explore.html](explore.html) in a local browser for the interactive example. It works offline. Use this directory as the working directory for the commands below. The main proof checks require Python and python-flint only. The commands use uv with CPython 3.12. Leave assertions enabled.

## Try the orbital instrument

The centre error must be at most h/20 and the early target error at most h/4. If the centre report is omitted, it is taken to be exactly 1/√8. Use the printed velocity weight and comparator together. Supply the normalised reading in the model units. The clock allowance and any required precision on the estimated initial half-separation rate are printed for that schedule.

```sh
uv run --no-project --python 3.12 --with python-flint==0.9.0 python -B observer.py --time .0093996
uv run --no-project --python 3.12 --with python-flint==0.9.0 python -B observer.py --time .0094
uv run --no-project --python 3.12 --with python-flint==0.9.0 python -B observer.py --time .0094 --direction apart --reading .3535494856836552
uv run --no-project --python 3.12 --with python-flint==0.9.0 python -B observer.py --time .0094 --direction together --reading .3535494856836552
```

The first time works without the binary sensor. The second needs a bit. The last two calls use the same target reading and return opposite answers. Specify an actual centre report with --centre. A reading inside a proved exclusion interval is flagged as inconsistent. There is no general test that detects every invalid input model.

## Check the proofs

```sh
run_proof() {
    uv run --no-project --python 3.12 --with python-flint==0.9.0 python -B "$@"
}
run_proof eccentric.py
run_proof landing.py
run_proof -c 'import landing as study; study.STEPS = 48; study.ORDER = 16; study.check()'
run_proof ../latest-reading/bounds.py
run_proof bounds.py
```

* [eccentric.py](eccentric.py) checks phase coverage, the three schedules with and without the bit and the opposite early states. The five rectangles cover the whole time interval from 0.0094 to 0.011491.
* [landing.py](landing.py) verifies the continuation for an exact endpoint using [the two entry states](data/start.csv) and [24 control rows](data/fit.csv). It checks the validity of the controls and encloses the nonlinear residual over the full parameter rectangle. The first twelve rows are for the above start. Each row contains the four coefficients in [the endpoint proof](endpoint.md) multiplied by 1,000.
* [The earlier circular check](../latest-reading/bounds.py) supports the [circular proof](../latest-reading/finite.md) used from time 0.011491 onward.
* [bounds.py](bounds.py) checks the inequalities and contacts in the separate additive experiment, including the refusal thresholds. A displayed ball encloses a real number. For planning, allow for its radius and keep strict inequalities. The error bounds on a sensor must be rounded down if fewer digits are used.

## Try the broader model

```sh
run_proof planner.py --centre-error .25
run_proof planner.py --centre-error .05 --clock 1e-8
run_proof planner.py --centre-error .05 --clock 4e-9 --guard --reading .353549486
```

The default reading time is 0.0094. These examples withhold the schedule, approve it, and decline a borderline reading, respectively. The arguments --centre-error and --error are fractions of h between 0 and 0.25. The initial prior radius is h/4. A tighter bound presumes independent calibration. The deadline printed by the tool is for worst-case centre reports and exact timing. The approval of a particular reading includes the clock tolerance, the specified centre and comparator rounding. With --guard the instrument also protects against the wider rate 0.09 by declining within 0.012 h. The ordinary options for --family are either, rate, position and flat. The last means an unknown constant in the rate class.

## Replay the simulations and tests

The following regenerates the numerical tables in data/ while keeping the proof coefficients fixed. In the recorded environment the inputs for the first experiment had the checksums in [the study record](plan.md). Numerical solver output can vary slightly across systems.

```sh
export OPENBLAS_NUM_THREADS=1
run_experiment() {
    uv run --no-project --python 3.12 --with numpy==1.26.4 --with scipy==1.15.3 --with python-flint==0.9.0 python -B "$@"
}
run_experiment prepare.py
run_experiment score.py
run_experiment guard.py
run_experiment witness.py
run_experiment sample.py
run_experiment binary_check.py
run_experiment test_study.py
```

[fit.py](fit.py) is the optional numerical search that generated the two coefficient files. Running it replaces them. Use a separate copy to explore a refit and run the interval verification on the new coefficients before relying on them. Floating-point fitting is unnecessary for the proof replay. The calculators and simulation programs use the equations and settings here. They do not infer the assumed error bounds from data.
