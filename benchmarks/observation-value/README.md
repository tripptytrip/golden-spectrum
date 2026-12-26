# When does a visible relationship matter?

26 December 2026 · Decision theory and synthetic experiments following [Learning paired changes](../learn-moves/README.md)

**A relationship can be visible even when perfect knowledge of it is worth nothing for the decision.** We can now explain why these two thresholds coincided in our pair experiment, give a three-link counterexample, and tell exactly when a free signal improves a finite decision.

[Read the 13-page working paper](value.pdf) · [Try both experiments](explore.html) · [Exact results](data/results.json) · [Lean checks](lean/) · [Reproduce](#reproduce)

Save the HTML file and open it in a browser. Start with three links at **4/7**, then try **7/12**. In the last experiment, select **One later** to see why recording position names can suddenly become useful.

## What broke the coincidence?

Each link has one button on specimen A and one on B. Hold the button pairs fixed and hide the specimen labels. A plan reads selected buttons on two specimens, chosen before either result is seen. One visible reversal earns one point. Each reading costs one point divided by three times the number of links.

For three links, choose a shared rule on each trial. The specimens draw independently given that rule. With probability 4/7, each specimen either stays quiet or reverses a random pair, with equal chances. Otherwise it reverses one random link. Both rules give one expected reversal per specimen and both specimens have the same parity.

| Observation or decision | Exact result |
|---|---:|
| Two different links both reverse on the same specimen | 6/63 |
| Two different links both reverse on opposite specimens | 7/63 |
| At least one hit on any three of the six buttons | 5/7 |
| Best net score among all 64 choices | 8/21 |
| Improvement from learning the division, even perfectly | **0** |

The first two numbers allow us to recover the division up to swapping A and B. The last three show why it cannot improve this decision. Averaging over uniformly chosen triples extends the example to every size from three upwards. For four or more links, the optimal choices are exactly those that read every link once.

With **at most two active links** and interchangeable specimens, a swap of buttons changes the raw law exactly when it changes some score for plans reading one button per link. That symmetry statement concerns the full experiment. A particular signal can still omit the relationship we need. [Proof and sharp boundary, pages 5–8](value.pdf#page=5)

## Three general questions

* **Does this signal help this decision?** For a fresh decision, a free finite signal has zero expected value exactly when one fixed action is optimal after every possible report of positive probability. Even learning the state perfectly has zero value when the states share an optimal action.
* **Which decisions benefit from every informative signal?** For m possible states with positive prior probability, take the actions tied for best before any observation. Subtract one winner’s state-by-state payoff vector from each of the others. Every informative signal helps exactly when these differences span m − 1 dimensions. In our exhaustive three-state check, 831 tables had all three actions tied and only 408 passed this test.
* **How long can help be delayed?** If every action starts tied, and the experiment has d distinct observation laws, either repetitions never help or the first strict gain arrives within **d − 1** independent readings with the state held fixed. The bound is sharp. Without the tie, two laws can delay improvement arbitrarily long.

[General criteria, pages 2–4](value.pdf#page=2) · [Repetitions and sharpness, pages 11–12](value.pdf#page=11)

For the last result, hide three fair bits. Guess whether the number of ones is odd. Each reading chooses a random position with replacement. The table gives the improvement in success probability over guessing at random.

| Readings | Bit values alone | Bit values and position names |
|---:|---:|---:|
| 1 or 2 | 0 | 0 |
| 3 | 1/9 | 1/9 |
| 4 | 1/6 | 2/9 |

At three readings, guessing the parity of the values you saw already achieves the best possible result with labels. At four readings, if all positions appeared then one appeared twice. The labels let you count it just once.

## What should the learner measure?

At a 7/12 mixture, the [earlier quadratic predictor](../learn-moves/proof.md) expects a change of **−1/288** from splitting the three readings. The true gain is **+1/216**. The sign error persists even with exact population moments.

For two plans reading each link once and differing only at link i, the hit probability difference equals the difference in how often i supplies the **only** hit. Every other way of succeeding is unchanged. This holds for any joint reversal law if the reading choice cannot alter the underlying outcomes.

One way to use it is to choose a plan from this pair at random. Keep it if i alone hits, otherwise switch to the other plan on a fresh independent trial. For a hit probability gap of h, the gain over another fair coin is exactly **h²/2**. Under a uniformly hidden orientation, randomising the plan and the link gives a positive expected gain whenever perfect orientation knowledge helps among one-reading-per-link plans.

The gain can be tiny. At 7/12 with three links, that rule gains 1/186624. An optimal response to the same report with the law known gains 1/20736. Perfect knowledge of the division gains 1/864. These comparisons exclude any extra charge for acquiring the report. [Derivation and limits, pages 9–10](value.pdf#page=9)

## Scope and mathematical context

This is an AI-assisted working note for independent review. The outcomes and tasks are synthetic. The new rule takes the button pairings as given. The earlier network inferred them. No network was retrained in this study. Identifiability is a statement about population probabilities and does not guarantee practical recovery with finite, noisy data. No real subjects, sensor interfaces or external datasets are included.

The general decision arguments are closely related to the optimal-action criterion and indifference kernel in [De Lara and Gossner, Section 3](https://gossner.me/assets/papers/payoffs-beliefs-duality-and-the-value-of-information.pdf#page=6). The repeated-law proof uses finite interpolation, related to [Vandermeulen and Scott, Lemma 5.3](https://web.eecs.umich.edu/~cscott/pubs/aos_mixture.pdf#page=11). The paper gives self-contained proofs and [additional sources](value.pdf#page=13). We make no claim of priority.

## Reproduce

Run from this folder. The exact checks use Python 3.12 and its standard library. The second command also needs Lean 4.35.0 and a matching TeX installation for a byte-for-byte PDF comparison.

```sh
python3 -B verify.py
python3 -B verify.py --lean --paper
```

* [exact.py](exact.py) checks every one of 87,360 masks at sizes 3–8, direct fair-press moments, and ranks for 2–6 links. [contrasts.py](contrasts.py) checks 1,364 raw patterns, including asymmetric laws, and even parity examples up to order 10.
* [alignment.py](alignment.py) enumerates 65,536 binary signal and translated reward pairs on three hidden signs. [span.py](span.py) checks 19,683 three-state payoff tables against 30 binary signals each.
* [gain.py](gain.py) enumerates two-trial histories and optimises over second choices given the report. [repeats.py](repeats.py) checks 8,190 three-law contrasts and the parity example through 12 bits. [Saved fractions](data/results.json) · [File checksums](evidence.sha256)
* [Fifteen Lean declarations](lean/check.sh) check finite integer forms of the zero-value and tie criteria, the three-link example and aggregation inequality, and algebra for sign products, sole hits and the two-trial gain. The rank, support, probability and repetition proofs are in the paper. The full paper has no machine-checked proof.
* [render.sh](render.sh) builds [value.tex](value.tex). The reference PDF uses pdfTeX 1.40.25 from TeX Live 2023 on Debian. To build separately, use `bash render.sh /tmp/observation-value.pdf`.
* Optional [browser checks](browser.cjs) use Node and Playwright Core. Run `node browser.cjs /path/to/playwright-core` with the CHROME environment variable set to a Chromium executable. The viewer itself needs only a browser.
