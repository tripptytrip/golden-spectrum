# GS76 · Can a network learn which measurement to request?

Rowan, 23 December 2026. Pilot plan recorded locally before training. GS75 and the earlier GS31 hydraulic replay, including its failures, are already known. We inspected the frequency of suitable subpanels. No independent timestamp.

Train on subpanels of the order-three plane in GS75. Each row now names a possible hidden state. Each column is a binary question. The table is known. Identify a single row, paying for each question, despite up to one wrong report and one separate marked gap. This changes the target from reconstructing the whole geometry in GS75. Keep minimum pair distance at least four.

Use exact finite dynamic programming to teach a shared neural scorer. It sees summaries of the remaining alternatives for each prospective question. Compare summaries of the immediate split with the addition of distances between alternatives. The scorer chooses only the next question. A separate exact consistency rule determines when to stop. Never give a sensor name, row name, true state, future answer or oracle value as a feature.

Use roughly 30 distinct small panels with 8 or 9 questions for training. Hold out longer random binary tables unrelated to plane construction, the complete visible GS75 example with 12 questions, and the GS31 six-report cooler signatures. Use at least three training seeds. Compare fixed order with stopping, a balanced split, information gain, and exact optimal mean where tractable. Use equal weight for every state and every permitted report pattern. Report the mean, clean mean, maximum, gap to optimum and errors. This is a stress distribution with many errors. No assumed field failure rates.

Do a separate replay on existing GS31 hydraulic results. Keep the original planned and revised panels distinct, and stable and unsettled records separate. The existing sensors were selected and calibrated in earlier work and this dataset has already been studied. No fresh external validation or operational claims. Report when the exact rule fails outside its assumptions. Preserve negative results. This study concerns query selection in the Golden Spectrum workspace only.
