# Reproducing the checks

[Results](README.md) · [Proof](proof.md) · [Study design and exploratory choices](plan.md)

Run from this directory with [hidden-directions](../hidden-directions/README.md) and [three-body-directions](../three-body-directions/README.md) beside it. The scripts use Python assertions. Leave them enabled.

## Exact finite comparison

```sh
python3 -B audit.py
```

This check needs only the Python standard library. It reads [the reconstructed cycles](data/orders.csv) and the previous [original](../hidden-directions/data/views.csv) and [fresh](../hidden-directions/data/fresh.csv) score files. It verifies case identities, shared neighbour counts and each of the theorem hypotheses. It checks the predicted phase, width and original location of every shared question against direct enumeration of all 511 reconstructed binary masks, looking for each mask or its complement anywhere in the true catalogue. The direct comparison does not use the growth test.

[geometry.py](geometry.py) carries out the integer geometry. For each new order the code finds the unused edge, tries both orientations, and tests the possible equal-midpoint matches. If a required prefix is split it checks changes of answer by counting crossings modulo two for that candidate. This last calculation is needed for six candidates in one view. [audit.py](audit.py) also enumerates all 2,520 cycles on eight labels and all 16,384 ways to build an order on sixteen labels by adding one endpoint at a time, fixing state zero first. The eight-state test tries all openings as needed. The sixteen-state test uses the generated orientation.

[orders.csv](data/orders.csv) lists each reconstructed cycle starting at original label zero with its lower-numbered neighbour first. All indices are zero-based. In [certificates.csv](data/certificates.csv) the fields are as follows.

* `opening` gives the first original label after choosing the opening. `direction` is +1 or −1 relative to the saved cycle. `unused` is the index in the saved cycle just after the untraversed gap in its stored direction. `opposite_crossings` counts traversals of the diametrically opposite gap.
* `prefix` is the largest k for which every initial segment of length 1 through k is connected, considering proper segments only. `max_jump` is the maximum in condition 2. `triple_end` is the last original label of a triple in condition 3.
* `perfect` indicates the alternating order in the sharpness proof. `true_start` is the original phase of the surviving half, modulo complement. `all_shared` counts all common groupings regardless of depth.
* Each entry in `matches` gives reconstructed width, reconstructed phase, true width and true phase separated by slashes. Reconstructed phases use the opened order. `spacing_widths` lists widths for which disconnected prefixes required a spacing check.

## From the simulated measurements

```sh
python3 -B rebuild.py --jobs 8
python3 -B observe.py --jobs 8
```

These runs use the [earlier environment](../hidden-directions/reproduce.md) with Python 3.12, NumPy 1.26.4 and g++ 13.3 with OpenMP on little-endian Linux. The job count can be changed. [rebuild.py](rebuild.py) regenerates the two original samples and runs the saved reader on the 473 selected views. It reconstructs adjacency on anonymous state records by flipping each single bit of a first-bank signature and looking for another record with that signature. It follows the resulting cycle and only then restores the identities. No proposed order is supplied. The original benchmark separately checks the classification of every view.

[observe.py](observe.py) runs the measured-distance rules before scoring against original identities. It starts with the two selected sets of wrong cases and then tests all 1,536 newly simulated views. The earlier generator supplies the same three radii and deadlines 1, 2, 4 and 8 binary periods. The new generator uses 256 equally spaced headings, 4,096 steps per period and NumPy default_rng(26001227). Four successive vectors of length 128 are uniform in eccentricity from 0 to 0.35, phase from 0 to 2π, initial height from −0.25 to 0.25 and speed from 0.45 to 1.60. Each upper endpoint is excluded. The same generator continues with the previous row and channel scrambling.

In [observations.csv](data/observations.csv) the five method flags check whether the chosen half is an original consecutive half. `unused_identified` checks the actual gap, a stricter condition because opening at the opposite gap gives the same partition. `local_ratio` is the maximum relative step length. All reported physical outcomes are floating-point simulations. The integer comparison above is exact given the recorded orders.

These scripts verify saved results by default. For deliberate regeneration use `--write` on rebuild, audit and observe in that order. The small illustration is generated separately by `python3 -B diagram.py`.
