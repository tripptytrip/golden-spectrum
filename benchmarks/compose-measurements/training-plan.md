# Anonymous comparison protocol

Fixed before fitting the anonymous network. The previous size experiment has already been run. Its route 176 → 88 → 44 used a supplied iteration loop. To test transfer of a learned local operation, remove sizes entirely.

## Observations and scope

Every step reports four agreements or disagreements between paired sign readings on its two ends. For this controlled model, a linked pair carries the same underlying sign or its reversal. Its four reports are identical. On an unlinked pair both agreements and disagreements occur in the four calibration probes. This separability assumption is supplied. We will explicitly break it in controls. The net receives the four individual bits in order, with no count, sign product, link type or length as inputs.

Training examples are chains of one or two comparisons. Draw each step independently from copies, reversals and independent restarts with equal chance. On a restart use a uniformly chosen mixed four-bit observation and an independent fair sign at the far end. A separate fresh sign experiment supplies the only training target, whether the signs at the endpoints agree (+1) or disagree (−1). There is no supervised message, correct-route label or training on a longer sequence.

## Architecture and evaluation

A shared ReLU network takes one scalar state and the four observations. Start at +1. Train through one or two continuous applications by squared error at the last endpoint. Quantise the fitted weights to thousandths. At deployment round every output at thresholds ±0.5 to −1, 0 or +1. This three-state memory, the initial state and the ability to reuse a module are supplied. The transitions are learned.

Train three independent fits per condition. Select one by validation error, without using long examples. Include an ablation using only one-step supervision with equal example counts. Audit the exact integer outputs for all 48 state and observation pairs. Report any failures. A separate question about how few endpoint tests can certify all lengths applies to a deterministic reusable three-state system, with all three states readable as final answers, reset to +1 between trials.

There will be separate longer chains and graphs with candidate settings. A graph supplies possible local comparisons, not the working path. At each round aggregate the signed messages arriving at a vertex by summing with its existing state and clipping to the three states. The target starts at +1 and the rest at zero. On a clean, sign-consistent graph the claim to test is recovery of the sign relative to the target throughout its reachable component and silence elsewhere. Zero means no justified inference from these links. It does not assert statistical independence between arbitrary settings.
