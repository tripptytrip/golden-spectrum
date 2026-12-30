# When the first answer changes the next question

Study 243 · The PolyLabs Experiments · 30 December 2026

[Offline exercise](viewer/standalone.html) · [Methods](method.md) · [Proofs and limits](theory.md) · [All four studies and evidence](../README.md)

**The researcher learned to pay for a first check that leaves its odds at 50–50, even when it could have bought a better immediate guess.** In one example, the reply tells it which of two other checks will settle the question. Among 239 instances of this four-row design it attained the best possible score in 238. A simple two-step search solved all 239.

Two facts matter for interpreting this. The prime readings are real. We constructed the competing explanations and supplied their possible responses, so this is a controlled test of planning. And the network has a blind spot. Two longer problems that require different opening decisions look identical to it.

## Try the second challenge first

Choose **Which check next?** in the [offline experiment](viewer/standalone.html). Someone picks one of these four rows uniformly and hides its identity. You need to name its group, A or B. You may pay 0.08 points to check whether a number at a chosen offset from the first prime is itself prime. A correct answer earns one point.

| First prime p | Group | p + 6 | p + 12 | p + 20 |
|---:|:---:|:---:|:---:|:---:|
| 159,195,420,401 | A | No | No | No |
| 159,925,750,001 | A | Yes | No | Yes |
| 159,142,927,961 | B | No | Yes | No |
| 159,708,979,601 | B | No | No | Yes |

In each row p + 42 is also prime. All four rows match on 48 preliminary checks. The other permitted offsets, +8, +26 and +30, never give a yes in these four rows.

**The researcher chose +20.** Either answer leaves exactly one row from A and one from B. The odds are unchanged. Look at which columns still vary.

- If +20 is composite, check +12. A prime means B.
- If +20 is prime, check +6. A prime means A.

The first reply decides both where to look and how to interpret a prime on the next check. Any pair picked in advance leaves two opposite-group rows indistinguishable. Even a perfect decision rule with that pair can only get three out of four right on average.

| Strategy | Correct | Checks | Expected score |
|---|---:|---:|---:|
| Guess | 50% | 0 | 0.50 |
| Check +6 or +12 alone | 75% | 1 | 0.67 |
| Always buy any two displayed checks | 75% | 2 | 0.59 |
| Check +20 and let the reply decide | 100% | 2 | **0.84** |

[Why this design recurs](theory.md#when-the-first-reply-must-choose-the-next-test)

## Return to the original four records

In [Study 242](../prime-question/README.md) the question was whether +12 and +38 agreed. Either check alone left the odds unchanged. In the new test a competing **simulated** gauge predicts the answer correctly 80% of the time, independently of the row given the group. It can be consulted once. We shuffled the menu 48 times per price. The researcher saw no names, recommended pairs or prescribed number of purchases.

| Price per check | What the researcher bought | Expected score | Greedy score |
|---:|---|---:|---:|
| 0.08 | Both exact checks in either order | **0.84** | 0.72 |
| 0.24 | The gauge alone | **0.56** | 0.56 |
| 0.32 | Nothing | **0.50** | 0.50 |

All three decisions were optimal in every shuffle. A price sweep at increments of 0.01 from 0.01 through 0.36 also attained the optimum. The two boundaries, 0.20 and 0.30, follow from comparing 1 − 2c, 0.80 − c and 0.50. A simple two-step search matched the network. In a separate test using 36 new matched quartets from 34 groups, each with the same simulated gauge, both methods earned the optimum at all five tested prices. Those groups overlap the main test.

[Optimality proof](theory.md)

## What happened across four new ranges

From 9,347,652 eligible central primes we obtained 1,296 groups with at least four different interior patterns. For each group we tried all assignments into two groups as balanced as possible, identifying assignments that differ only by swapping names. That produced 5,520 tasks, each given equal weight. No gauge was added. Every score averages over all possible hidden rows of that task. We charge for actual checks and allow stopping after every reply.

At 0.08 per check there were **485 particularly telling tasks** in 473 groups. In every one, a single check could earn an immediate gain after cost, yet *every* optimal opening gave zero information about which label was correct. We defined this test before looking at the fresh decisions. The final column counts complete strategies attaining the maximum expected reward within this subset.

| Strategy | Correct overall | Mean checks | Mean score | Best on all 5,520 | Best on 485 |
|---|---:|---:|---:|---:|---:|
| Immediate gain | 92.36% | 1.250 | 0.823592 | 3,656 | 0 |
| Random useful order | 100% | 2.125 | 0.830006 | 21 | 0 |
| Two-step search | 99.67% | 1.561 | 0.871874 | 5,347 | 465 |
| Trained researcher | 99.87% | 1.581 | 0.872199 | 5,339 | **472** |
| Researcher with one extra planning step | 99.997% | 1.582 | 0.873418 | 5,514 | **485** |
| Three-step search, added after the test | 99.997% | 1.582 | 0.873416 | 5,513 | **485** |
| Exact optimum | 99.997% | 1.582 | 0.873435 | 5,520 | 485 |

The 485 cases included 459 with four profiles, 24 with six and two with eight. Of the 459, a fixed pair could give certainty in 220. The other 239 needed an adaptive second question for certainty in two checks. All 239 share one underlying design after accounting for renamings, repeated readings and reversed replies.

**The evidence supports planning ahead. The advantage of learning over short search is small and uncertain.** The researcher missed fewer strict optima than two-step search but its mistakes cost more. Its mean score on those 485 was 0.836062 against 0.836873. Across all tasks it beat two-step search on 92, lost on 57 and tied on 5,371. Giving each original group equal weight reduced its mean advantage to 0.000046, below the descriptive standard error across groups of 0.000062. At 0.24 two-step search was optimal on all 5,520 while the researcher missed 37.

## Three things that went wrong

1. **A misleading choice at +6.** In one six-row task the network started with +6 and achieved 5/6 accuracy for a score of 0.6867. Starting with +36 leaves both groups equally likely and permits certainty in 2.5 checks on average for 0.80. One extra planning step found this plan.
2. **Counting versions of the same question.** In the one missed four-row routing case, eight locations offered just three different ways of splitting up the rows. The network started with +2 and earned 0.82. Merging identical and reversed splits at each decision made it choose +30 and earn 0.84. Across all tasks at 0.08 that change improved 31 and worsened 94. It is a diagnostic, and we retained the original policy.
3. **Two problems that the network sees as identical.** Give it eight fair binary readings and the gauge. The answer depends on the parity of three readings in one problem, four in the other. At 0.08 the best first choice switches from an exact reading to the gauge. Every number the network receives to compare opening choices is identical. It bought the gauge in both. More training on this input alone cannot make both decisions reliable. [Proof](theory.md#a-limit-that-training-alone-cannot-remove)

## What to use in the laboratory

For a small, trusted table of possible readings, use exact planning or [upper and lower bounds](theory.md#how-to-check-a-plan-without-assuming-the-required-depth). The bounds agreed by two simulated steps on 5,154 tasks and by four on all 5,520 at the main price. The learned policy itself bought between one and five observations depending on the replies. Thinking through a branch is different from paying to observe it.

The next test is whether the researcher can recognise that its own summary is insufficient and choose the cheapest extra comparison to make **before** it buys an observation. Hold out whole problem designs, include redundant readings and compare computation as well as measurement cost with the bound-based planner.

These are archive lookups, constructed targets and simulated prices. The laboratory still needs an independent way to learn or check the proposed response table for an unfamiliar physical system.

[Selected evidence](evidence/probe.json) · [How to check the examples and what this edition includes](../README.md)
