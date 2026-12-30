# What can one more observation tell us?

**Golden Spectrum studies 240–243 · 30 December 2026**

In each of two pairs, the primes are 42 steps apart. The same 48 divisibility clues leave exactly the same six places to check in each gap. Yet one pair is consecutive and the other hides three more primes. Which clues can tell them apart?

[Download all four exercises](https://github.com/tripptytrip/golden-spectrum/releases/download/v0.27.0/prime-gaps.zip), extract the folder and open [index.html](index.html) in a browser. They work offline. Try the two pairs in Study 241 before opening 242. The visible clues agree at every position. What single observation could separate the pairs?

| Study | Finding | Limit |
|---|---|---|
| [240 · Before or after?](prime-return/README.md) | Both predictions about the direction of the difference in ring membership held in [all eight ranges](prime-return/evidence/confirmation.json). | These are differences after adjusting for remainders modulo 360. The raw comparisons point the other way. The counts describe finite ranges. |
| [241 · Which pairs made the cut?](prime-selection/README.md) | After exact counts became available, the learner selected the rule “no prime in between”. It identified [all 15,539 consecutive pairs](prime-selection/evidence/long.json) among 196,608 longer pairs with no false positives. | This recovered a known definition from supplied choices. The [two matched examples](prime-selection/evidence/challenge.json) show why the original divisibility clues alone cannot always settle the question. |
| [242 · One question, two explanations](prime-question/README.md) | Checking four steps after the first prime separates the two specified records. | With only the shared clues, the learned choice detected an intervening prime in [31.16% of cases versus 31.02%](prime-question/evidence/results.json) for a random plausible check, averaging over 29,711 matched groups. |
| [243 · Which question comes first?](prime-sequence/README.md) | The first reply can leave the odds unchanged while revealing what to ask next. The learned policy achieved the optimal score in [238 of 239 cases](prime-sequence/evidence/probe.json) of the four-row design. | Simple two-step planning solved all 239. Prime observations were real. The competing explanations and prices were constructed. |

## What is included

Each study has a report, an offline exercise and extracts from the recorded evidence. The [direction argument](prime-return/directions.md), [selection limits](prime-selection/limits.md), [one-check limits](prime-question/limits.md) and [decision proofs](prime-sequence/theory.md) are written mathematical arguments. The [Lean index](https://github.com/tripptytrip/golden-spectrum/blob/v0.27.0/LEAN.md) covers different results in this programme.

The study reports describe the original experiments. This edition includes the binary selections in Study 241 and omits the underlying scoring maps, model weights, training logs and large census files. The methods explain how the measurements were made. The source digests identify the original files used for the extracts. The [release checksums](SHA256SUMS) apply to this edition. Study 240 groups the adjusted differences by range. In Study 242, “blind” uses only the shared clues and “uniform” picks a plausible location at random.

## Check the examples

From the extracted folder, run the following with Python 3.10 or later and GNU core utilities.

```sh
sha256sum -c SHA256SUMS
python3 check.py
```

The script checks both directional comparisons, tests primality in the worked examples by trial division, verifies the identical clues and compares every possible first choice in the four-row decision. It also checks the published counts against the extracts. These checks do not repeat model training or reconstruct the full census.

To exercise the offline pages as well, install Playwright for Node.js and set `CHROME` to your browser if it differs from `/usr/bin/google-chrome`.

```sh
for name in prime-return prime-selection prime-question prime-sequence
do
    node "$name/viewer/test.cjs" || exit 1
done
```
