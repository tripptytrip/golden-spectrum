# Can a learner discover complementary observations?

26 December 2026 · Controlled simulation following [learning without reversal rates](../blind-measurements/README.md)

**Yes. With the wiring hidden, a learner discovered how to read every link exactly once in 20 out of 20 runs. Only three of those runs divided the readings equally.** The two achievements respond to different incentives.

[Explore the saved choices](explore.html) · [Why coverage and balance separate](proof.md) · [Training and controls](methods.md) · [All fitted choices](data/certificate.json) · [Reproduce](#reproduce)

Save the HTML file and open it locally. **Show scrambled buttons** displays what each learner controls. **Reveal hidden wiring** puts the two buttons belonging to each link back together. Try the shorter training budget, then switch between the 20 wirings.

## The hard test

Imagine 200 buttons in a random order. There are 100 links, each available on two specimens. A panel means the links read on one specimen. The learner gets no map of the buttons to the links or specimens. Each button starts as a fair coin and has its own trainable probability. Any combination is allowed.

Each trial hides a new random pair of links. In three quarters of trials they reverse together on half the specimens. In the remainder just one reverses on each specimen. Both kinds look the same on any single link. The learner earns one point for seeing at least one reversal and pays one point per 300 readings. Both panels are chosen in advance.

We compared two ways of training the same simple network. The first spreads credit using the overall hit score. The second knows **which button supplied the only visible reversal** when there was exactly one. Neither gets a bonus for avoiding repeats, covering all links or dividing the work equally.

| Feedback after 15.36 million trials per fit | Perfect complements | Also 50 / 50 | Mean repeated links | Mean missed links | Mean net score |
|---|---:|---:|---:|---:|---:|
| Global hit score | 0 / 20 | 0 / 20 | 9.15 | 2.80 | 0.345009 |
| Credit for the sole hit | 20 / 20 | 3 / 20 | 0 | 0 | 0.354711 |
| Exact optimum | Required | Required | 0 | 0 | 0.354798 |

The first ten runs were exploratory. The next ten used new wirings and histories under a [fixed repeat plan](replication-plan.md). Each round separately gave 10 successes against zero. At one tenth of the training budget the local method had only **one** perfect complement in 20 runs. These are final greedy choices. The flat network learns one wiring at a time.

The global method saw slightly more reversals because it spent more. Its average panel pair used 106.35 readings. The local method used 100. The comparison measures discovery after paying for the readings.

## Why exact halves are harder

A 54 / 46 split is almost as good as 50 / 50. Turning on one more button repeats a link. Turning one off misses a link. Either change **lowers** the expected score. A useful move changes two buttons together, moving a reading to the opposite specimen. [The calculation](proof.md#why-an-uneven-split-can-persist) applies to all observed imbalances.

A second architecture could recognise the two buttons of each link and see the running panel sizes. It learned from the global reward alone on 8, 10 and 12 links. It started with all possible masks equally likely. With symmetry between the panel names, the learned greedy rules have [exact guarantees at every size](proof.md#what-the-fitted-weights-guarantee).

| Fraction of pairs that reverse together when active | What maximises the score | Three fitted splits at 100 links |
|---|---|---|
| 75% | Complementary, as even as possible | 50 / 50 in all three |
| 50% | Any complementary split | 100 / 0 twice, 50 / 50 once |
| 25% | One complete panel, leave the other empty | 100 / 0 in all three |

Without panel symmetry, all three still covered every link once. Their splits were 53 / 47, 54 / 46 and 51 / 49. Panel symmetry helps with exact balance. It permits concentration too. The model and price were chosen with these mathematical predictions in mind.

## The next observation

In the [previous study](../blind-measurements/README.md) we supplied two half-panels and asked for 51 more readings. Here a separate reader learned from random independent panels and chose its own size. Its reward on a fresh specimen was a **double** reversal less the price of the readings.

One of three fits learned a rule that holds across all 25 possible local histories before a double. **Drop a link exactly when it read clear beside a visible reversal.** Validation selected that fit. One other fit read everything and the third read nothing.

| What the two complementary panels showed | What the selected reader requests at 100 links |
|---|---|
| Nothing | All 100 links |
| One reversal | That link and the opposite half, 51 links |
| One reversal in each panel | Just those two links |
| Two reversals together | Stop under the experiment protocol |

With the learned balanced pilots, the reader caught **30,627 double reversals in 65,536 prospective trials**, exactly the same cases as inspecting all 100 links whenever a third specimen was needed. The combined reading count fell from 11,890,000 to 9,860,518, a **17.1% reduction** including both pilots. [All seven comparisons](methods.md#three-specimens)

The equality follows from the hidden pair staying fixed and firing together whenever active. A member could never have read clear beside a reversal. Silence alone cannot identify the pair type.

## What this establishes

The structure that emerged depends on what we reward. For a first signal, the balanced design gives a 68.81% hit probability against 64.45% for independent fair masks at the same expected cost. For a double, a complete first panel and an empty second panel followed by the same reader did better, with **36,802** witnesses in the matched trials and fewer readings. The two learning stages had different objectives and were trained separately.

These are results about a synthetic pair model. They give no guarantee about an unknown physical system, a moving pair or the error rate of a complete parity diagnosis. The 20 fits demonstrate a behaviour. They do not establish convergence or reconstruction of the wiring.

## Reproduce

From this directory, use Python 3.12 with assertions enabled. The first check needs only the standard library.

```sh
python3 verify.py
python3 verify.py --lean
python3 -m venv /tmp/panels-env
/tmp/panels-env/bin/python -m pip install -r requirements.txt
/tmp/panels-env/bin/python verify.py --full
```

The optional Lean check uses the pinned Lean 4.35.0 toolchain and Std. The full replay runs all training in a temporary directory and uses the adjacent [archived pair scores](../blind-measurements/data/types.json). Exact floating-point reproduction can depend on Python, NumPy and BLAS. [Checks and scope](methods.md#verification)
