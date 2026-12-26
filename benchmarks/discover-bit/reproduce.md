# Run the discovery study

[Overview](README.md) · [Physical model](mathematics.md) · [Experiments](experiment.md) · [Message bound](messages.md)

Open [explore.html](explore.html) locally to run the demonstration without dependencies. For the code use this directory inside the checkout. Keep the sibling [unknown-model](../unknown-model/README.md) and [latest-reading](../latest-reading/README.md) directories. The interval checks reuse those proofs. The recorded environment used CPython 3.12.3, NumPy 1.26.4, SciPy 1.15.3 and python-flint 0.9.0. Leave assertions enabled.

## Two examples with an identical target record

```sh
export OPENBLAS_NUM_THREADS=1
run_sensor() {
    uv run --no-project --python 3.12 --with numpy==1.26.4 --with scipy==1.15.3 --with python-flint==0.9.0 python -B "$@"
}
run_sensor instrument.py --original --example apart
run_sensor instrument.py --original --example together
```

[instrument.py](instrument.py) evaluates the frozen integer sensor with exact rational comparisons on the decimal inputs and checks the chosen thresholds by interval arithmetic. Both examples have target excess zero. They return above and below, respectively. For another simulated reading use --channels followed by the 16 signed measurements in [the recorded order](experiment.md) and --excess followed by the measured value R = (m−Ĉ/n)/h. The target instrument and its calibration are defined in [section 1](mathematics.md). Channel errors must be at most 0.00001. The binary phase and camera geometry do not need to be entered.

Use --time with .0094, .0095, .00952, .009527, .009528 or .00953. By default the calculator uses the smallest verified alphabet among the recalibrated fits at that time or the original schedule at .0094. It uses three messages at .009528, where the minimum remains open. The --original option selects the first fit at .0094 or .0095. The calculator assumes the stated model, units and timing tolerance. It cannot determine whether they are valid in a different system.

## Verify the fixed evidence

```sh
sha256sum -c frozen.sha256
run_sensor certify.py
run_sensor adversary.py
run_sensor mirror.py
run_sensor mirror.py --fine
run_sensor messages.py
run_sensor ../latest-reading/bounds.py
run_sensor test_study.py
```

* [certify.py](certify.py) verifies the integer expansion, both original settings and the positive recalibrated fits. The two-message empirical failures at .009528 and .00953 are excluded from the approved schedules.
* [adversary.py](adversary.py) regenerates the adverse camera example and checks both the dense and compact decisions with intervals. [mirror.py](mirror.py) checks the reflected pair and the existence of a continuation to exactly equal final states. The optional --refit switch overwrites the proposed coefficients in mirror/ and should be used on a separate copy. The proof uses the decimal coefficients directly.
* [messages.py](messages.py) checks the three incompatible phases through 0.011491. The [circular proof](../latest-reading/finite.md) covers the rest of the period. [test_study.py](test_study.py) checks saved results, the examples, equivalence of the score formulas and the empirical segmentation.

## Repeat fitting and held-out scoring

Run this on a second copy to preserve the original frozen evidence. It overwrites the checkpoints, their hash file, the adverse example and the results. Recheck the proof inequalities on the reproduced fit. Alternative numerical libraries may differ in their last digits, fitted parameters and optimisation paths.

```sh
run_sensor train.py
run_sensor evaluate.py
run_sensor calibrate.py
run_sensor crosscheck.py
run_sensor attribution.py
```

Then repeat the verification commands above. [train.py](train.py) uses the simulator only to generate anonymous arrays. [net.py](net.py) sees those arrays and decision labels. [evaluate.py](evaluate.py) checks the checkpoint digests, uses independent simulated panels and writes per-rule counts, worst cases, permutation tests and learning curves. [calibrate.py](calibrate.py) is the subsequent calibration study. [crosscheck.py](crosscheck.py) checks selected flights with a second solver and evaluates the new thresholds on fresh panels. [attribution.py](attribution.py) reruns the retrospective tests from random starts.

The seeds and recorded order of choices appear in [world.py](world.py), the individual scripts and [the study record](plan.md). The hash file identifies the two saved training outputs. It provides no independent timestamp.
