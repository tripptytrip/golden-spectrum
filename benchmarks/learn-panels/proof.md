# Coverage, balance and evidence

[Study](README.md) · [Experiments](methods.md) · [Exact checks](theory.py) · [Lean](lean/)

## The hidden pair

Let n ≥ 3. Draw two distinct links uniformly, once per episode. With probability p the pair is **even**. An independent fair coin on each specimen reverses both or neither. Otherwise the pair is **odd**. A fair coin chooses just one endpoint to reverse on each specimen. All other readings are clear. Each individual link reverses with probability 1/n in both populations.

Plan two arbitrary subsets A and B before seeing any outcomes. Both are charged. Write a and b for their sizes, u = n − a, v = n − b, z for the number of links read in neither, t = u + v, δ = u − v and D = n(n − 1). The objective is the probability of seeing at least one reversal minus c(a + b)/n. Our price is c = 1/3.

## Every mask is covered by three counts

For an even pair the miss probability is

```text
[1 + {u(u−1) + v(v−1) + z(z−1)} / D] / 4.
```

The four terms correspond to neither specimen active, just the first, just the second, and both. For example, when both fire, both endpoints have to be in the z omissions.

For an odd pair the miss probability is

```text
[uv + (n−2)z] / (2D).
```

The two specimens choose the same endpoint half the time, giving z/n. When different endpoints fire, there are uv − z possible ordered choices that miss both. Combining these cases gives the formula.

Multiply the expected loss by 4D and drop constants independent of the design. What remains is

```text
F = t²/2 − pt + (p−1/2)δ² + pz(z−1) + 2(1−p)(n−2)z − 4c(n−1)t.
```

The number of repeats equals n − t + z. For 0 < p < 1, at fixed u and v, F strictly increases with z. The least feasible z is max(0, t − n). It can always be attained by moving any repeat into an omission until one kind disappears.

At fixed t, the smallest possible |δ| is 0 or 1 according to parity, and the largest is min(t, 2n − t). Both extremes permit the minimum z. The coefficient of δ² changes sign at exactly **p = 1/2**. This explains the switch between balance and concentration.

## Why the total number of readings is n

Minimise first over δ and z. Leave out the price term for a moment. For p ≥ 1/2 the forward difference from t to t + 1 is

```text
t                  for even t
t + 1 − 2p         for odd t
```

plus zero below n and 2p(t − n) + 2(1 − p)(n − 2) at or above n. These differences are nondecreasing. For p < 1/2 the reduced unpriced expression is p t(t − 1) up to n. Above n, writing s = t − n, it is pD + 4(1 − p)(n − 1)s + 2ps(s − 1). Again the differences are nondecreasing.

The price subtracts 4c(n − 1) from every difference. To put the unique minimum at t = n choose c strictly between the adjacent slopes divided by 4(n − 1).

| Regime | Lower price | Upper price |
|---|---|---|
| 0 < p < 1/2 | p/2 | 1 − p |
| 1/2 ≤ p < 1, even n | (n − 2p) / [4(n − 1)] | [n + 2(1 − p)(n − 2)] / [4(n − 1)] |
| 1/2 ≤ p < 1, odd n | 1/4 | (3 − 2p)/4 |

The price 1/3 lies strictly inside these intervals for each tested mixture, at every n ≥ 3. Thus z = 0 and repeats = 0. At p = 3/4 only the most even splits win, at p = 1/2 every complementary split wins, and at p = 1/4 all readings belong on one specimen. A randomised design averages the corresponding deterministic scores and cannot beat the best of them.

This depends on price. For example, at 100 links and p = 3/4 the open interval is approximately (0.24874, 0.37626). At p = 1, removing a reading from a balanced complement at n = 100 improves the score at our price. A missing signal is less informative when silence is common.

[Exhaustive check](data/certificate.json) · [Lean proof of the reduced inequality](lean/Optimum.lean)

The exact check covers all 87,360 pairs of binary masks for n = 3 through 8, with every hidden pair and every flip pattern. For p = 3/4 set s = t − n. In units of 1/(48D), regret relative to a balanced complement is

```text
6s² + (7−4n)s + 3(δ² − n mod 2) + 9z(z−1) + 6(n−2)z.
```

Here “n mod 2” means only the remainder of n. Lean proves nonnegativity and equality exactly at s = z = 0 and δ² = n mod 2, using z ≥ 0, z ≥ s and δ = n + s − 2v. The reduction from probabilities is the argument above.

## Why an uneven split can persist

With 100 links and a complementary split (50 + k, 50 − k), the exact score loss is k²/39,600. For 54 / 46 this is about 0.000404. A single-button change has a different scale.

* Dropping one reading creates an omission. The smaller loss of the two possible orientations, in units of 1/(4D), is 17 − |δ|/2.
* Adding a reading creates a repeat. The smaller loss in those units is 33.5 − |δ|/2.

These expressions follow by substituting s = 1, z = 1 or s = −1, z = 0 and replacing δ by δ ± 1 in the regret identity. Every complementary split with |δ| < 34 is therefore a strict local maximum for a single-button move. Lean checks both orientations. Moving a link from the larger panel to the smaller one changes two buttons, keeps coverage and improves the score by (2|k| − 1)/39,600 when k ≠ 0.

This is a property of the objective on hard masks. It explains how an imbalance can be stable. It does not prove why any particular stochastic training trajectory ended there.

## What the fitted weights guarantee

Start with the structured pilot network, which knows that the current link has two available readings. At running counts a,b let x = a/n, y = b/n. A hidden unit has preactivation U = αx + βy + γ and activation H = max(0,U). Denote its four outgoing weights by w₀ through w₃ in the order skip, A, B, both. Write f for the raw four logits. The symmetric network averages f(x,y) with f(y,x) after interchanging the A and B outputs.

**Coverage.** Suppose previous steps chose exactly one reading per link. Then x,y ≥ 0 and x + y ≤ 1. The minimum L and maximum R of U on this triangle are γ + min(0,α,β) and γ + max(0,α,β). For j equal to skip or both, put q = w₁ + w₂ − 2wⱼ. A lower bound on the unit's contribution to f₁ + f₂ − 2fⱼ is

```text
min(q max(0,L), q max(0,R)).
```

Add the analogous output bias and sum over units. Both bounds are strictly positive for **all twelve fitted networks**. Positivity survives the panel exchange average. Therefore at least the larger of the two single logits beats both alternatives. The triangle assumption holds again after taking the next step up to the final link.

**Direction.** For x > y, twice the symmetric B-minus-A logit difference is the sum of

```text
(w₂ − w₁) [H(x,y) − H(y,x)].
```

Each difference of activations equals (α − β)(x − y) times a number in [0,1]. That number can be taken as 1 when L ≥ 0 and 0 when R ≤ 0. For a unit with uncertain activity, bound its signed contribution divided by x − y from below by the smaller of zero and (w₂ − w₁)(α − β). Reverse the sign for the concentration test. The resulting strictly positive lower bounds, after dividing by two, include the following.

| Mixture | Seed 0 | Seed 1 | Seed 2 |
|---|---:|---:|---:|
| 75%, favour smaller | 5.43 | 8.44 | 4.11 |
| 50%, fitted direction | 5.22 larger | 1.28 larger | 0.34 smaller |
| 25%, favour larger | 3.22 | 1.26 | 2.16 |

Bounds are rounded down. At a tie, symmetry makes either orientation equivalent. Otherwise a balancing policy chooses the smaller panel, keeping the difference at most one. A concentrating policy keeps adding to the first chosen panel. Induction gives the claimed sizes for every link count. The untied fits have the coverage bound only.

[Exact rational values](data/certificate.json) · [Lean bounds](lean/Bounds.lean) · [Scaled weights and finite checks](lean/Model.lean)

The proof interprets the saved binary floating-point coefficients as exact rationals. It applies to greedy inference. Softmax sampling can choose any action and finite-precision rounding at enormous sizes could erase tiny differences.

## The reader and the missing 51

When no double has been seen, one link on one specimen has five possible local histories. It can be unread or clear on a quiet panel. On a panel showing one hit, it can be unread, clear or the hit itself. The two specimens give 25 combinations.

The validation-selected reader has a positive output logit exactly when **neither state is clear beside a hit**. The other two readers give constant actions. [Lean checks all 75 signs](lean/Model.lean). The signs impose no link count.

Suppose a persistent group fires together and no other link fires. Any signal establishes that the group fired on that specimen. No group member can then appear clear. Deleting links clear beside hits preserves **every** member, even with arbitrary pilot overlaps or group size. Thus for the hidden even pair the next opportunity to see a double is preserved for every realisation. An odd pair cannot produce a double anyway. The argument fails with false negatives, changing groups or several independently firing groups.

For complementary halves of size h, after one visible hit, the hit and each of the h members of the opposite half are compatible as a pair. For each candidate the other specimen could have been quiet. Covering all compatible pairs forces all h + 1 links. The reader takes exactly these, reproducing the earlier [minimum cover](../blind-measurements/selection.md) with the size learned too.

## Is the third panel worth its price?

There is a stronger conclusion for balanced complementary pilots, p = 3/4, n = 2h ≥ 4. Given either type of pair the probability of straddling the split is r = h/(2h − 1). Let e be the posterior probability of an even pair. For a third subset S the conditional expected reward is

```text
(e/2) × P(pair contained in S | even, observed history) − |S|/(6h).
```

Odd episodes contribute only cost. The pilot cost is already paid. Conditional on the exact visible links, symmetry gives the following cases.

* **One hit, other panel quiet.** Given even, the probability of this history type is r/2. Given odd, it is 1 − r/2. Hence e = 3r/[2(1+r)] > 1/2. Conditional on even, the hit is certain and the other endpoint is uniform over the h opposite links. With the hit included each possible partner adds e/(2h) in return, more than its price. The full h + 1 costs (h + 1)/(6h) ≤ 1/4 and returns e/2 > 1/4. Keeping all of them strictly beats the empty set.
* **One hit each.** Only the two visible links can be the pair. The probability of this history type is r/4 under either mechanism, so e = 3/4. Reading both returns 3/8 at cost 1/(3h). Extra links contribute nothing.
* **Both panels quiet.** The probabilities are (2 − r)/4 given even and r/4 given odd, so e ≥ 3/4. Conditional on even and silence, every vertex has the same probability of belonging to the hidden pair by symmetry within and between halves. A uniformly chosen endpoint is therefore uniform on all n links. The probability of containing both endpoints is at most |S|/n. Expected net return is at most (|S|/n)(e/2 − 1/3), strictly maximised by all links since the bracket is positive and equality holds there.

Thus each learned third action uniquely maximises its own conditional objective on these histories. This is a proof in prose with direct enumeration of every third mask and every unresolved history at n = 4, 6, 8, 10 in [verify.py](verify.py). On general overlapping pilots the reader can retain unnecessary links. For instance two distinct hits can identify the only possible even pair while links absent from both panels are still kept.

## A different goal changes the design

For complementary pilots the probability of a double on the pilots given even is (1 − r)/2. The reader keeps the pair if still unresolved, so the chance of a witness by the end is p(3 − r)/4. At n = 100 this is 247/528, about 46.78%. Expected total readings are 19,883/132, about 150.63. These include the full n on the two pilots, n on a blank history, h + 1 on one hit and 2 on separate hits, weighted by their respective probabilities.

For comparison, take a full panel and leave the second empty. A double appears immediately on half the even trials. On every remaining even trial the first panel is quiet and the reader inspects the whole third specimen. The overall witness probability is 3p/4 = 56.25%. On an odd trial the reader retains only the single hit. The expected cost at 100 links is 100 + 37.5 + 0.25 = 137.75 readings. This design loses on first-signal discovery at equal pilot cost and wins on double discovery with the same reader.

There is also an information boundary. If the aim is a first signal and the second panel can be cancelled after seeing a hit in the first, that cancellation strictly saves expected cost whenever both panels are nonempty. The open-loop optimum cannot be carried over unchanged to that setting.
