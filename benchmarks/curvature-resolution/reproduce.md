# Replaying the study

[Results](README.md) · [Mathematics](mathematics.md) · [Decisions in sequence](plan.md)

## Commands

Keep this directory next to [physics-of-order](../physics-of-order/README.md), [one-survivor](../one-survivor/README.md), [hidden-directions](../hidden-directions/README.md) and [three-body-directions](../three-body-directions/README.md). From this directory use Python assertions and a little-endian Linux system. The reference setup was Python 3.12.3, NumPy 1.26.4, g++ 13.3 with OpenMP and, for the independent check, SciPy 1.15.3. The summary uses only the Python standard library.

```sh
python3 -B summary.py
python3 -B small.py
python3 -B study.py --jobs 12
python3 -B confirm.py
```

[summary.py](summary.py) reads the archived scores. [small.py](small.py) checks all 64 growth words at eight labels and 16,384 at sixteen labels, starting at zero. It checks the last-layer rule on all of them and the full theorem on the 10 and 890 words satisfying the earlier conditions. It also tests the order tolerance on 40 convex polygons.

[study.py](study.py) compiles the earlier numerical components in temporary directories. It checks the other 473 cases against the repeat rule where applicable, regenerates the orbits, verifies every predicted partition in the exact theorem by direct comparison and replays all five tables. The full run took about a minute and a half with 14 jobs. Reduce the job count on smaller machines. Only `--write` replaces the CSV files. Near-ties, different floating-point builds and small coordinate differences can affect numerical classification. The exact comparisons of binary partitions apply to the recovered permutations.

[confirm.py](confirm.py) independently integrates 4,096 trajectories at the exceptional centre using DOP853 in eccentric anomaly. It checks 16 orders from the two resolutions against the signed-area construction using the original solver. The largest absolute endpoint difference was below 5 × 10⁻¹¹. This check concerns that setting alone.

Open [explore.html](explore.html) locally to replay all 240 original examples. It works offline. [embed.py](embed.py) refreshes the data block in the HTML from the original records. The single-repeat slider changes a mathematical growth word. The recorded examples use their actual step positions.

## Sampling and evaluation

Each centre supplies three radii and four snapshots at 1, 2, 4 and 8 binary periods. The previous solver takes 4,096 steps per period. In [source.py](source.py) the centre generator draws successive uniform vectors for eccentricity in [0,0.35), phase in [0,2π), height in [−0.25,0.25) and speed in [0.45,1.60). The three standard radii are 0.00001, 0.002, 0.02. The stress comparison rescales eccentricity by 0.55/0.35 and uses radii 0.02, 0.05 and 0.10.

| Panel | Seed | Centres | Purpose |
|---|---:|---:|---|
| new | 26001228 | 128 | Earlier 512-state sample used to develop the method |
| rotation | 26001231 | 80 | New physics and sampling test |
| probe | 26001232 | 128 | First independent test of the four, eight and twelve readings. Development for anonymous matching |
| blind | 26001233 | 96 | First final anonymous test |
| stress | 26001234 | 96 | Final anonymous test under wider uncertainty |

The rotation experiment uses 4,096 equally spaced starts per ring. At N = 128, 256, 512, a view of offset s/8 takes every (4096/N)th state beginning at s × 512/N. The other new panels subsample 512 starts at zero offset. All indices begin at zero. Multiple views from one centre are correlated. The sequence of choices in [plan.md](plan.md) distinguishes development and later tests. This is a local research log.

* [views.csv](data/views.csv) records all views used in the geometry and probe comparisons. Codes 0, 1 and 2 mean original, incomplete and wrong complete. Eligibility requires code 2, an opening at an unused gap, full arc growth and the earlier step and triple hypotheses. There were 5,085 wrong complete views in the rotation panel, 5,047 eligible. The eight-probe estimator was devised after seeing those results.
* [orders.csv](data/orders.csv) gives one row per eligible view. The opening is the first original label, and first gives the direction of step 1. A signed step of −171 means that step 171 repeats the left extension. Together these fields reconstruct the whole order. The mask adds h for each surviving move 2h → h. The column named `last` is the destination width of the alternating question, or zero for no match. A predicted last of −1 indicates an inconsistent rounded path. The columns ending in `moves`, `profile`, `order` score the exact mask, mask plus final width, and entire order respectively. The other width is always the single shared half. The columns ending in `quarter` give a yes-or-no prediction for h = N/4, except that `quarter` itself is the truth. Compare four, eight, twelve and fixed with this value. The fixed control uses the height axis. Phase is the first positive label modulo h, or −1 if absent.
* [rotation.csv](data/rotation.csv) includes each setting and possible move with all eight offsets eligible. Successes and predicted are integers out of eight. Drift, bend and both are continuous phase probabilities. Matched comparisons use the intersection of eligible settings at all resolutions and h = 1,2,4,8,16,32. These widths stay fixed in labels while their physical angular spans change. The reported mean absolute errors compare each cell's observed fraction to its continuous probability before averaging.
* [sparse.csv](data/sparse.csv) uses every unshifted 512-state view of the development and rotation panels. Interpolate from 64, 128 or 256 equispaced states with a real Fourier series, splitting the Nyquist coefficient equally. `class` predicts the three-way code. `order` scores exact agreement on wrong complete views only. `error` is the maximum Euclidean error against the full cloud. The signed-area construction, radius checks and rank among halves use the actual labelled endpoints and are evaluated on wrong complete views only. The perturbation test moves the limiting triangle 90% and 110% of the threshold and checks its sign. Reported tolerances apply to the dense reference. A sparse estimate alone cannot supply its own true error.
* [routing.csv](data/routing.csv) covers all 11,520 views of the three anonymous panels. Each panel uses its own row permutations starting with seed 26001235. The previous reader sees only shuffled coordinates. The selector gets a centre-based angle and two reference callbacks. Every complete view uses eight identities, including those compatible with original order. The angle calculation includes the tensor to orient the axis. Reversing it merely permutes the four corners. Extra counts individual binary side queries. Truth is the number of actual matches from observed width N/2 to original N/4 for complete views, with −1 for incomplete. Correct checks both phases of the offered match. Baseline checks the earlier relative-step opening shifted by N/4 after the same positive probe. Guesses counts positions consistent with the eight labels before any extra replies. Incomplete, compatible, negative and conflict produce no match. The evaluator unblinds the complete order only after the proposal.

## Interpolation control

| Panel | Simulated starts used | Correct category on all views | Exact order on wrong complete views | Incomplete called complete |
|---|---:|---:|---:|---:|
| Development | 64 | 1,530 / 1,536 | 209 / 240 | 3 |
| Development | 128 | 1,536 / 1,536 | 235 / 240 | 0 |
| Development | 256 | 1,536 / 1,536 | 240 / 240 | 0 |
| Rotation at zero offset | 64 | 950 / 960 | 142 / 167 | 2 |
| Rotation at zero offset | 128 | 956 / 960 | 157 / 167 | 1 |
| Rotation at zero offset | 256 | 959 / 960 | 166 / 167 | 0 |

At 64 starts on the 166 fresh certified orders, the maximum interpolation error was smaller than the full order tolerance 111 times and smaller than the specific half's tolerance 155 times. This use of sparse trajectories asks for a whole curve. The eight-identity experiment asks about a specific grouping using a cloud already observed.
