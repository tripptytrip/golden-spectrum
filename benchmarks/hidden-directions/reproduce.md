# Reproducing the experiment

[Results](README.md) · [Mathematics](mathematics.md) · [Full run](study.py)

Keep this directory beside [three-body-directions](../three-body-directions/README.md). Run from this directory on little-endian Linux with Python 3.12, NumPy and a C++17 compiler named g++ with OpenMP. The original run used Python 3.12.3, NumPy 1.26.4 and g++ 13.3.

```sh
python3 -B study.py --jobs 8
```

The command retrains 60 models, checks their traces and weights, builds the native components in temporary directories, makes shuffled inputs, records every discovered partition, scores them and checks the archived reports and diagram. The original replay took about a minute using 12 jobs. Use fewer jobs on smaller machines. The simulation and analysis use several hundred megabytes of temporary storage. As with any floating-point comparison near coincident projections, other numerical environments can differ.

`--write` replaces the stored results. To run just the binary controls, read the saved weights with `python3 -B controls.py`. To repeat the blind portion independently, supply an empty work directory and run the two programs separately.

```sh
work=$(mktemp -d)
python3 -B prepare.py "$work" --jobs 8
python3 -B reader.py "$work/views.npy" "$work/guesses.npz" --jobs 8
```

Only the shuffled pairs and stored network are used for discovery. The answer file stays in the work directory for evaluation. The separation is a reproducibility convention. The processes run on the same machine.

## Computation

* [Training](train.py) uses eight independent binary columns with 128 rows per seed and all 56 ordered pairs of distinct columns. Project away a constant and the existing columns by QR. The four possible responses let us precompute the residual quadratic form. The first model maximises its mean on a tanh output. The revision divides by the output mean square plus 10⁻⁸ and uses a linear output during training. Adam takes 600 steps of size 0.025. The run checks all 65 derivatives for each loss against finite differences at one start, and checks the residual calculation against direct least squares. The [original fits](data/networks.json) and [revised fits](data/revised.json) retain their weights and response histories in input order 00, 01, 10, 11.
* [Preparation](prepare.py) reuses the [previous integrators](../three-body-directions/simulate.py) and [adds a short run](early.cpp). Each trial offsets height by r cos θ and velocity by r sin θ. In the figure-eight test, offsets apply to the two velocity directions of the earlier experiment. The observation is (2q₃ − q₁ − q₂)/√6 for the three planar positions q. The original comparison uses 4,096 and 2,048 steps per binary period, and 1,536 and 768 per figure-eight period. The largest early coordinate change was below 8 × 10⁻¹³. One late output changed at the lower resolution. All 3,672 exact recovery verdicts agreed. The new centres were tested at the higher resolution only.
* [Reader](reader.py) evaluates the stored network on the four binary input pairs. Compiling these signs into a table permits exact reuse of the network on packed bits. The [native code](discover.cpp) enumerates balanced divisions by finding lines through two observations with equal open-side counts, keeping both ways to assign the two middle observations. It uses angles of rays from observed pivots for efficient enumeration. It has no access to the initial angles, row names, deadlines or expected bank sizes. The numerical routine assumes general position and rejects detected duplicates and unresolved collinearities. None of the simulated inputs was rejected.
* [Scoring](evaluate.py) generates the target bank after discovery. Complementing rows is immaterial. Recovering the cycle uses the first bank's Hamming distances and verifies the proposed order against every level. The reference order supplied by the renderer is consulted separately. [Controls](controls.py) compare the C++ code with exhaustive projection intervals and direct pair composition on 40 small clouds and all 16 binary gates. The [single-error calculation](repair.py) batches the possible damaged versions of one question, using only the other intact questions to form the common context.
* [Forecasts](forecast.py) use the sum of squared height and velocity errors. Each calibration subset is sampled without replacement and reused at all four times. Ties to relative tolerance 10⁻¹² with a small floor receive equal weight. The reference catalogue is scored separately on the same outcomes. The primary run also checks conditional means and errors by direct enumeration for seven groups of four forecasts. The later calibration repeats only change the calibration identities.

## Data guide

* [views.csv](data/views.csv) and [fresh.csv](data/fresh.csv) have one row per snapshot. The original zero-based centre indices follow the [previous grid](../three-body-directions/simulate.py). The independent draws are listed in [centres.csv](data/centres.csv), rounded for display. The seeded generator reconstructs them at full precision.
* `size` and `size1` count all discovered questions and first questions. `matching` counts matches in the correct layer. `exact1` through `exact9` indicate equality of whole banks. `hits1` through `hits9` count individual matches.
* `opposite_pairs` counts true opposite pairs separated by every first question. `height_pair` checks the pair at zero and half a turn. `cycle_polar_edges`, `cycle_true_edges` and `polar_true_edges` count shared undirected neighbour edges between the indicated cycles. A value of −1 means there was no certified cycle.
* [prediction.csv](data/prediction.csv) reports fractions of held-out squared error removed by a random first question, the first bank, all banks and the first two banks. `deeper` and `beyond_two` give the shares of tied winning questions past those thresholds. `base_mse` uses the calibration mean and `mean_top_layer` is one-based.
* [summary.json](data/summary.json) includes the counts, sensitivity analyses, calibration repeats and the complete mistaken order for centre 183. Within `false_positives_by_anchor`, index j denotes either states j and j+256 or the first question positive on the 256 successive states starting at j.
