# One question at its original depth

[Experiment](README.md) · [Exact checks](audit.py) · [All 473 orders](data/orders.csv)

The proof compares two cyclic orders on the same labelled states. It applies to every pair of orders satisfying the conditions below. The last step checks those conditions on the recorded permutations. It makes no assertion about arbitrary trajectories of the three-body equations.

## The questions

Write N = 2ᵈ, with d ≥ 3, and m = N/2. In the original cyclic order the labels are 0, 1, …, N−1. Choose an opening and direction for the reconstructed order. Write C(t) for the label at rank t and R(x) for the rank of label x. Define

    P(k) = {C(0), C(1), …, C(k−1)}.

At width w = m, m/2, …, 2, 1 a question has constant answers for w consecutive positions, then the other answer for w, repeatedly around the circle. Each width is one layer. Its w possible phases b are 0 through w−1. The answer changes immediately before positions congruent to b modulo w. Swapping yes and no at every state leaves the same question.

The [previous result](../hidden-directions/mathematics.md) gives this entire catalogue in the reconstructed order whenever the first bank is a complete cycle. Opening or reversing an order only permutes its phases up to complement.

To compare a reconstructed question with the original catalogue, read its signs in **original label order**, joining the last state back to the first. It belongs to the original width v exactly when all maximal constant runs have length v. Necessity follows by definition. Conversely, equal runs alternate and their boundaries fix a phase.

## Conditions on the order

Suppose some opening and direction satisfy these three tests, all made before comparing any partitions.

1. **Connected growth.** For 1 ≤ k ≤ 3N/4, P(k) is a single arc of consecutive original labels.
2. **Short steps near this arc.** For every pair of original neighbours x and y with at least one rank below 3N/4, the ordinary absolute difference |R(x) − R(y)| is at most three. Use the ranks after opening the cycle, without wrapping this difference.
3. **Three consecutive labels.** Somewhere in the original circle there are three successive labels whose two successive absolute rank differences are both two.

For the claim about equality of layers, 1 and 2 need only hold up to N/2. The additional quarter lets us also bound movement between layers.

## Theorem

Exactly one question stays in its original layer. It is **P(m) against its complement**.

If changes of layer are allowed, at most **d + 1** questions are shared. For each even reconstructed width w, the only possible additional match starts at phase w/2 and belongs to original width w/2. The single final alternating question can also move. The bound is attained for every d ≥ 3.

### Proof

The key observation is what happens to an endpoint of P(k). If k ≤ 3N/4, each original neighbour immediately outside that arc has rank at most k+2 by condition 2, since the endpoint has rank at most k−1. So for w ≥ 4 the next w additions include both outside neighbours, or all remaining states if fewer are left.

**First take an even width w ≥ 4 with phase b greater than zero.** The first b reconstructed ranks carry one answer. The next w carry its opposite. In the original order P(b) is connected, and its two outside neighbours are in that second group. Thus P(b) is a whole run of length b. It is strictly shorter than w. No question with that phase can remain at its own width.

More precisely, any match at all must have original width b. A legal width smaller than w is at most w/2, so b+w ≤ 3N/4. The larger arc P(b+w) extends P(b) on both sides. The new pieces carry the opposite answer and have combined length w. At their two outer ends, the next neighbours carry the initial answer, by the same step bound applied to P(b+w). Thus these pieces are two complete runs. Both must have length b, giving **w = 2b**.

**Now take phase zero and w ≥ 4.** The first run P(w) has length w, since its outside neighbours have the other answer. A match must be at width w. If w = m, this partition works because P(m) and its complement are consecutive halves. If w < m, then 2w ≤ m. P(2w) extends P(w) at each end. The new pieces are again two complete opposite runs, since the outside neighbours of P(2w) lie in the next w additions. Their combined length is only w, so they cannot each have length w. This rules out every smaller width at phase zero.

**Widths two and one.** A rank difference of two reverses every width-two answer and preserves the width-one answer. The three consecutive labels in condition 3 therefore change sign twice at width two. A true square wave with two consecutive changes must have width one. Phase zero at width two is impossible even then, since the two original neighbours forming P(2) receive equal answers. Only phase one can move to width one. At reconstructed width one, two adjacent original states agree, ruling out the original alternating question.

This proves uniqueness at matching layers. Counting gives one preserved half, at most one moving question from each of d−1 even widths, and at most one more from width one. The bound is d+1. ∎

## Predicting the extra matches

For the allowed phase h = w/2, the changes in rank order are just before the odd multiples of h. Look at the nested arcs

    P(h), P(3h), P(5h), …, P(N−h).

If all these sets are arcs, the question matches precisely when **the arcs have a common midpoint**. To see this, each new pair of h-sized additions has one answer. Adding all 2h labels at a single end would give a run longer than h. If both ends grow, neither can grow by more than h, so each must grow by exactly h. Conversely, that growth rule leaves alternating h-long blocks on each side of the first arc. The complement of the last arc has length h and completes the cycle. In integer coordinates, if s(k) starts P(k), check that s(k+2h) = s(k) − h modulo N for every successive pair.

When any required prefix splits, count how many of these rank boundaries lie strictly above the smaller and at or below the larger rank of each neighbouring pair of original states. An odd count changes the answer, an even count preserves it. Test the resulting change positions for equal cyclic spacing. This check is needed at six candidate widths in just one recorded order. For the final alternating question simply take the locations of odd rank differences and test equal spacing.

### Why ten is possible

The following reconstructed order alternates between the two ends of the original circle.

    0, −1, 1, −2, 2, −3, …, m−1, −m      (labels modulo N)

In original order its ranks are 0, 2, 4, …, N−2, N−1, N−3, …, 1. All three conditions hold. Every odd-sized prefix is centred at 0. Every even-sized prefix is centred halfway between −1 and 0. For a fixed h, all odd multiples of h have the same parity, so every possible move from width w to w/2 occurs. Even ranks form one consecutive original half, so the alternating question also moves to width m. Together with P(m) this gives exactly d+1 distinct shared partitions.

**Converse under full connected growth.** Suppose every proper prefix is an arc and d+1 is attained. The width-two question must move to width one. The midpoint condition for h = 1 forces every odd prefix to be centred at the starting state, which we may name 0. The last state is then m. The rank parity question gives opposite answers to 0 and m because their ranks are 0 and N−1. Every original width smaller than m repeats after m steps, so rank parity must be an original half. The two neighbours of 0 have ranks one and two, hence opposite parity. This places 0 at an end of its half. At every subsequent extension from one odd prefix to the next, one new state lies on each side and the half fixes which gets the even rank. This forces exactly the order displayed above, up to orientation and starting label.

## Why start at the unused gap?

Trace each edge between original neighbours along a shorter path in the reconstructed circle. On the recorded cases there were no ties. The union is connected and reaches every vertex, so it can omit at most one edge of the reconstructed circle. All 473 walks omit one. Open there. The two possible directions are tested against the three conditions. The theorem itself does not need the way the opening was found.

There is also a direct interpretation. Every step of the original walk on the 473 reconstructed orders has length at most 15, less than m = 256. For a reconstructed half, each such path can cross at most one of its two opposite boundary gaps. The sum of the crossing counts at the two gaps therefore equals the number of sign changes in the original order. An occupied gap is crossed at least twice, since after opening it separates the path and a closed walk returns to its starting side. A half avoiding the unused gap has at least four changes. The half bounded by the unused gap and its opposite has exactly two, because P(m) is one arc. The finer-layer exclusions still need an argument such as the proof above.

## Finite scope

All 473 reconstructed cycles meet the hypotheses. Their maximum early step is two or three. In 472 cycles all proper prefixes are connected. At original centre 138, radius 0.02 and eight periods, the first disconnected prefix has 457 states. Even here the first 384 are connected. Every inference about order in this proof uses exact integers. Identifying the permutations in the numerical experiment relies on the rendered floating-point observations and the original reader.

Completeness alone does not suffice. With original labels 0 through 7, the order 0, 1, 2, 4, 5, 7, 3, 6 preserves zero questions at their original depths. The order 0, 1, 2, 3, 4, 5, 7, 6 preserves four. Either order can be realised by labelling the vertices of a convex octagon accordingly. The [small enumeration](data/summary.json) checks every cyclic order on eight labels up to rotation and reversal.
