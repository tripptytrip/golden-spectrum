# The cube layer, first part: which member can say yes (predictions before the run)

Written 2026-12-22 after `results-quartic.md`. Rowan notes (scratchpad log 7) that GS39 p. 5 gives the member
cases; I have not read it. These are my own readings of the formula θ, tested on my sequence computation.

- **C1** For p = 1 modulo 3 and ±1 modulo 5 with φ not a cube modulo p (30,000 to 90,000): every yes-source
  has member 0. Reason: a character of order 3 sees only the member factor, because every switch element enters
  as a cube. (93%)
- **C2** For p = 1 modulo 9 and ±1 modulo 5 with φ a cube modulo p (30,000 to 300,000): every yes-source with
  switches S and member u satisfies 2·E·u + K0 + (sum of k_i over S) = 0 modulo 3, where E, K0, k_i are the
  indices of φ^((p−1)/9), (γ_1⋯γ_10)^((p−1)/3) and γ_i^((p−1)/3) against one cube root of unity. When E is not
  0 this picks the member from the switches; when E is 0 it is a dial of three on the switches alone. (88%)

Not attempted here: reading the k_i from how p is written as a norm from Q(√5, √−3) (cubic reciprocity).
A failure is reported as a failure.
