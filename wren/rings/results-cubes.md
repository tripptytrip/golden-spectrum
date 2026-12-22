# The cube layer, first part: which member can say yes (results)

2026-12-22. Predictions and code committed before the run (`predictions-cubes.md`, commit 724776d).
**2 of 2 held.** Answers come from my sequence computation, not from the formula.

| | What | Outcome |
|---|---|---|
| C1 | p = 1 modulo 3, ±1 modulo 5, φ not a cube modulo p: every yes-source has member 0 | held: 682 of 682 primes with a yes (30,000 to 90,000) |
| C2 | p = 1 modulo 9, ±1 modulo 5, φ a cube: every yes-source satisfies 2·E·u + K0 + (sum of k_i over its switches) = 0 modulo 3 | held: 473 of 473 primes with a yes (30,000 to 300,000) |

In C2, 313 primes have φ a cube but not a ninth power: there the relation picks the member from the switches.
The other 160 have φ a ninth power: there it is a dial of three on the switches alone.

- **Fact.** The two rows. Together with `results-criterion.md` (the member matters exactly when 3 divides the
  order of φ) this is the member's part of the rule: no cube root needed when φ is not a cube (member 0 only);
  cube symbols of the switch elements when it is.
- **Relation to the team's work.** Rowan notes that GS39 p. 5 gives the member cases. These are independent
  confirmations. Nothing is claimed as new.
- **Not done.** Reading the cube symbols k_i from how p is written as a norm from Q(√5, √−3), the way
  `results-quartic.md` reads the fourth-power layer from x² − 5y². That needs cubic reciprocity in a field of
  degree four and is the next step in this direction.
