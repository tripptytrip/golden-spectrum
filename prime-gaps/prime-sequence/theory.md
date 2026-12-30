# When should the first observation leave our odds unchanged?

[Study 243](README.md) · Exact decision benchmarks · 30 December 2026

Give a correct answer one point, a wrong answer zero and charge c > 0 per reading. We can stop and guess at any time. A reading always concerns the same hidden case. We maximise expected points after costs.

## The prime example with a tempting alternative

The [four records from Study 242](../prime-question/README.md#when-no-single-observation-can-work) give all four combinations of the answers at +12 and +38. Choose a row uniformly. Our target is whether the answers agree. At every other interior position all four rows give the same reply.

Each of the two useful locations gives a fair yes or no under either explanation. Reading just one leaves us at 50–50. After it, reading the other gives certainty.

Add a **simulated** report that names the correct explanation with probability 0.80 under either explanation. Its error is independent of the record given the explanation. The report is available once and costs the same as one exact reading. The archived prime replies are unchanged.

| Price per reading | Stop now | Report alone | Both exact readings | Best opening |
|---:|---:|---:|---:|---|
| 0.08 | 0.50 | 0.72 | **0.84** | Either exact location |
| 0.24 | 0.50 | **0.56** | 0.52 | Report |
| 0.32 | **0.50** | 0.48 | 0.36 | Stop |

The same observations call for two, one or zero purchases solely because the price changed. A rule that always pursues certainty fails the last two tests. A rule that always takes the greatest immediate gain fails the first.

## Why no more complicated strategy wins

Generalise to k ≥ 2 independent fair binary measurements. The answer is whether the number of yes replies is even or odd. Keep one report with symmetric reliability r between ½ and 1, independent of the measurements given the answer. This is a controlled family of tasks. Only the opening two-location example uses the four actual prime records.

**Claim.** The optimal expected score is

    max(½, r − c, 1 − kc).

Take any history with at least one exact measurement still unread. Flipping one unread bit pairs each possible completion with another of the opposite answer. Both yield the same exact replies so far. This pairing works with adaptive choices too, since the observed replies determine the path. Before considering the report the completions have equal probability. The report, if read, gives its named answer probability r, regardless of the partial history.

Consequently every terminal history falls into one of three classes.

* With an incomplete set and no report, accuracy is at most ½.
* With an incomplete set and the report, accuracy is at most r and cost is at least c.
* With a complete set, accuracy is at most 1 and cost is at least kc.

Each history has conditional expected score bounded by the displayed maximum, so their average is bounded too. Guessing fairly, trusting the report alone and reading all k attain the three respective terms. This also proves the same optimum for worst-case expected score over the hidden bit patterns, if the symmetric report error law is fixed and a fair random guess is allowed. Each candidate policy has the same expected score on every pattern. No policy's worst score exceeds its uniform average.

All k readings strictly win when c is below both 1/(2k) and (1 − r)/(k − 1). The report strictly wins when

    (1 − r)/(k − 1) < c < r − ½.

Stopping strictly wins above both 1/(2k) and r − ½. Shared maxima give ties. There is an open interval for the report only when r > ½ + 1/(2k). In our example the switches come at 0.20 and 0.30.

**A limit on planning.** A search that allows fewer than k purchases and scores its leaves by stopping there can only achieve max(½, r − c). It cannot justify even the first exact reading when the full plan strictly wins. This applies to any fixed search depth by choosing a larger k and sufficiently low positive cost. A learned estimate of what lies beyond the search horizon changes the premise of this bound.

## When the reply determines which question to ask

A separate simulated example has three independent fair bits X, Y and Z. The target is Y if X = 0 and Z if X = 1. Each bit costs c and there is no extra report.

X alone leaves the target equally likely either way. Y alone gives 75% accuracy, since half the time it is the target and otherwise it agrees by chance half the time. Z does just as well. But starting with X and following its instruction yields certainty in two checks for a score of 1 − 2c.

For **0 < c < ¼**, X is the unique optimal first choice. To see why, suppose Y came first. After either reply, stopping gives ¾ − c including the first purchase. Continuing can give at most 1 − 2c. Equality would require certainty after exactly one further reading. Asking X still leaves Z unknown when X = 1. Asking Z leaves X unknown when Y and Z differ. Both events have positive probability after either first reply. The argument for starting with Z is symmetric. Guessing immediately gives only ½.

At c = ¼, stopping, reading one arm alone and starting with X all tie. Above it stopping wins. Even with two purchases, a pair of locations fixed in advance gives just 75% accuracy. Here the entire gain over a fixed pair comes from letting the first reply determine the second question.

## When the first reply must choose the next test

This section follows the fresh-record test. It explains why a particular small design recurred in the archive. There are four distinct, equally likely binary rows. Two carry each label. A test reads one column at price 0 < c < ¼. We call the case **strict** when some test improves our expected score if we stop immediately after it, yet every optimal first test leaves the label probabilities unchanged. Guessing at once must be strictly worse than the optimal plan.

A column is constant, singles out a row, separates the labels perfectly or groups the rows into two mixed pairs. Exchanging yes and no gives the same partition. Call a row isolated if some column singles it out.

**Four-row rule.** A case is strict exactly when all three conditions hold.

1. No column separates the labels perfectly.
2. At least one row is isolated.
3. At most one row of each label is isolated.

**Proof.** A perfect column wins outright if present. Otherwise only an isolating column helps on its own, raising accuracy from ½ to ¾. Any mixed split leaves one row of each label in either branch. Since the rows are distinct, another test distinguishes those two rows. This is worth paying for in both branches. The best score starting with any mixed split is 1 − 2c.

If two rows of the same label are isolated, check for one and then the other if needed. That resolves the target in 1¾ checks on average, beating every mixed start. This proves necessity.

For sufficiency, the three conditions force a mixed split. Without one at most two rows are isolated and the other two would be identical. Suppose we open by isolating A and miss it. The remaining triple contains A's label partner B and two opposing rows. No further test can single out B from this triple. In the original table that would require either isolating B or perfectly separating the labels. Every useful second test must therefore leave an opposing pair in one branch. This pair can and should be resolved. The best score for starting with A is the larger of ¾ − c and 1 − (9/4)c, allowing a stop after missing A. Both are strictly below 1 − 2c. The same reasoning applies to every isolated row.

**Consequence.** With two distinct mixed partitions, checking both gives four different answer patterns. With just one mixed partition, any fixed pair can reach at most ¾ accuracy. A mixed split and one singleton leave one opposing pair unresolved. Two singletons leave opposing rows among the others. Repeating a partition cannot help. But the first mixed reply tells us which pair remains, so we can select the second test accordingly. The best plan limited to a preselected pair, including early stopping, earns ¾ − c. The adaptive advantage is exactly ¼ − c.

In this last design, each mixed branch must contain one isolated row to distinguish its two members. The two isolated rows have opposite labels. Up to renaming, complementing columns, constants and repetitions, this gives just one four-row design. Direct enumeration matched the rule on all 3,285 four-row assignments at price 0.08. There were 459 strict cases, 220 with two mixed partitions and 239 with one. These are repeated instances of a small design, so 239 successes would say little about learning 239 different strategies.

## A limit that training alone cannot remove

Keep the menu fixed at eight fair binary readings and one 80% report, with exactly k of the eight readings used in the parity answer. The identities of the k readings are hidden from the policy. The simulator has the full response table. Examine what the [trained policy](method.md) is actually allowed to compare.

For k ≥ 3, after a single exact reading at least two necessary bits remain. Every remaining exact column is individually fair and independent of the answer, even when the first reading was irrelevant. The report remains 80% reliable. After the report instead, every single exact column is still fair and independent of the answer, whose posterior probability for the reported label is 80%. Thus the per-action reply probabilities, immediate gains and both branches' entire single-question summaries are identical across k = 3 through 8.

At c = 0.08 the two problems below require disjoint openers.

| Necessary readings | Best exact plan | Report alone | Best start |
|---:|---:|---:|---|
| 3 | 0.76 | 0.72 | One of three relevant bits |
| 4 | 0.68 | 0.72 | Report |

The earlier bound proves the values. An irrelevant reading wastes c. Opening with the report in the first problem yields at most max(0.72, 1 − 4c). Opening with a bit in the second yields at most max(½ − c, 0.80 − 2c, 1 − 4c). Thus no function of these inputs can guarantee a best first choice on both problems. Even a randomised policy faces worst-case expected loss of at least 0.02 across this pair, since each wrong kind of opening costs at least 0.04. The limit concerns this particular summary. The full joint tables differ.

The controlled test verified byte-identical input arrays across all six k values at each price. It also revealed a separate learned error. With only two relevant bits in this larger menu the inputs do differ, but the learner still picked the report. Its success with one distracting bit did not survive six.

## How to check a plan without assuming the required depth

At any node let s be the score from guessing immediately, excluding past costs. Stop now for a lower bound s. For an upper bound use max(s, 1 − c) if a useful test remains, and s otherwise. Even a perfect continuation requires one more payment. Back up both bounds separately, taking the larger of s and the best expected child bound less c. Induction preserves both inequalities. When the two bounds agree, the best plan used for the lower bound is certified optimal. Each useful split reduces the number of candidate rows on either branch, so on a finite table the procedure terminates.

On the fresh tasks at 0.08 the two bounds met on 1,791 tasks by one simulated step, 5,154 by two, 5,510 by three and all 5,520 by four. On the eight-bit controls at 0.02 they met at depth k for each k from 2 to 8. At 0.08 they met by depth three throughout that family. This is a supplied mathematical check. The replay enumerated the full graph to audit it. Planning depth measures computation, whereas checks paid for depend on the actual branch taken.
