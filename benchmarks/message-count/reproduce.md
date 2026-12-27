# Reproduce the message-count experiment

[Overview](README.md) · [Methods](experiment.md) · [Proofs](mathematics.md) · [Results](data/summary.csv)

Open [explore.html](explore.html) locally for the offline replay. It applies the rounded weights to the selected labelled examples. No installation is needed for the replay.

For the numerical work use this directory inside the repository. Keep the sibling directories [discover-bit](../discover-bit/README.md), [unknown-model](../unknown-model/README.md) and [latest-reading](../latest-reading/README.md) in place. The run used CPython 3.12.3, NumPy 1.26.4, SciPy 1.15.3 and python-flint 0.9.0 on Linux. Keep assertions enabled. The commands use uv and a single OpenBLAS thread.

## Check the results without training

```sh
bash replay.sh
```

The script verifies the hashes, runs [window.py](window.py) including the earlier three-phase continuation, and runs [checks.py](checks.py). This rechecks the physical upper and lower bounds for both budgets at every scheduled time. It checks the initial failed calibration at 0.00966, the 118 selected pairs, the rounded decisions on those pairs, 2,048 small finite problems and 256 direct comparisons with the training recurrence. It regenerates the window and summary files. Run the earlier circular check as well to cover times beyond 0.011491.

```sh
export OPENBLAS_NUM_THREADS=1
run_message_study() {
    uv run --no-project --python 3.12 --with numpy==1.26.4 --with scipy==1.15.3 --with python-flint==0.9.0 python -B "$@"
}
run_message_study ../latest-reading/bounds.py
```

## Use the checked instrument

```sh
run_message_study controller.py --time 0.009528
run_message_study controller.py --time 0.009528 --clean
run_message_study controller.py --time 0.009528 --score .00159463 --excess .001
run_message_study controller.py --time 0.00966
run_message_study controller.py --time 0.00967
```

The first two commands give three and two messages respectively. The third shows the comparison for illustrative decimal inputs. Message indices start at zero. The last two commands use 23 messages and decline respectively. The calculator checks the stored schedule before use. It selects the corrected noisy fit at 0.00966. With --clean only the orbital channels become exact. Enter the normalised target reading R defined in [the model](mathematics.md) as --excess. Supply either --score or --channels followed by 16 decimal readings in the same order as the previous study.

Selection and comparison use fractions for exact arithmetic on decimal inputs. The calculator cannot validate the physical model, timing or error budget of an external reading. It accepts the 28 recorded times only. In particular it does not interpolate through an untested interval.

## Try the frozen gate on other labelled readings

With NumPy installed, the following example can run from this directory independently of the simulator. Each row is a distinct calibration setting. Its two columns are repeated measurements for starts below and above. Here each has one reading. The same rule also accepts intervals by passing different lower and upper score vectors.

```python
from learn import decide

scores = [-0.03947903, 0.00159463, 0.04013682]
observed = [
    [[0.01462805], [0.05916424]],
    [[-0.01420414], [0.01459324]],
    [[-0.05937379], [-0.01423894]],
]
print(decide(scores, scores, observed))  # 3
```

This counts groups supported by the supplied calibration sample. The function uses floating point and requires ordinary finite inputs and resolvable gaps. A physical guarantee requires separate checks. See [learn.py](learn.py) and the [finite result](mathematics.md#1-why-the-gate-can-count).

## Full replay

In a fresh checkout, the following commands replace the generated tables, retrain the controller and refresh the offline replay.

```sh
bash replay.sh --full
python3 -B embed.py
git diff -- data explore.html
```

Set PYTHON_FOR_STUDY to a local Python 3.12 executable to use it for the script. The full run stops on a mismatch with a frozen hash. Differences in the numerical stack can change the last digits of learned weights or lead to a different search path. Preserve both original hashes when investigating such differences.

| Stage | Code | Record |
|---|---|---|
| Generate and fit | [orbit](orbit.py), [gate](gate.py), [train](train.py) | [Eight fits](data/gates.json), [checkpoint](frozen.sha256) |
| Inspect training exposure | [audit](audit.py) | [Counts](data/exposure.csv), [integer search](data/integer_search.csv) |
| Propose counts | [propose](propose.py) | [Frozen decisions](data/predictions.json), [sample sizes](data/sample_sizes.csv) |
| Centre thresholds | [calibrate_gate](calibrate_gate.py) | [First fits](data/policies.json) |
| Test first fits | [upper](upper.py), [fresh](fresh.py) | [First interval pass](data/upper.csv), [held-out challenges](data/fresh.csv) |
| Force distinct symbols | [lower](lower.py), [noisy](noisy.py) | [True phases](data/lower.json), [reports](data/noisy.json) |
| Probe and recalibrate | [stress](stress.py), [precision](precision.py) | [Correction](data/stress.json), [precision fits](data/precision.json) |
| Compare exact encoders | [ideal](ideal.py), [tight](tight.py), [moments](moments.py) | [Exact fits](data/ideal.json), [enclosures](data/tight.json) |
| Check time intervals | [window](window.py) | [Continuous bounds](data/window.json) |
| Replay selected examples | [witnesses](witnesses.py), [embed](embed.py) | [Readings](data/witnesses.json), [interactive replay](explore.html) |

In the summary, “exact” refers to complete initial binary information. In the enclosure records the boolean exact indicates whether the verifier may select any safe threshold separately for each parameter box. When false, it enforces the thresholds of the specified scalar, including all compatible messages. Margins are in units of h and are rounded for display. The strict inequalities are checked in real ball arithmetic before conversion to floating point.
