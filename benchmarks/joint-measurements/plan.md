# Which links should we observe together?

26 December 2026 · Plan before fitting or testing. Local design record following the [two populations](../compose-measurements/noise.md).

We know each link's reversal probability exactly. Each specimen has binary reversal indicators. Their probabilities sum to one. The endpoints either always agree or always disagree. Only link indicators can be requested. A panel returns their exact joint law on the same specimens. Overlapping panels share no specimen identifiers. We count panel requests and width separately. No access to the two endpoint readings together, an intermediate sign, or the parity of an arbitrary unmeasured set. A direct comparison of both endpoints on one noiseless specimen would answer the question immediately.

First separate the two specific populations in the previous study. Next allow every joint distribution with the same marginal probabilities and fixed endpoint parity. Seek optimal numbers of width-limited panels for even uniform chains, and optimal single-panel widths and two-link query counts for heterogeneous probabilities. Distinguish a population observation from sampling individual specimens.

## Informed design of a small learner

The mathematical idea came first. An even population can be hidden if its reversal probabilities are the row and column totals of a nonnegative table supported on unobserved ordered pairs. A symmetric table supplies a population of pairs and empty specimens. A general even specimen can be split into pairs. An odd population must have one reversal every time. These statements need proof.

For training use 4, 5 and 6 links. Take every sorted positive integer profile of total at most 12 with no count exceeding half the total. These are rational probabilities after normalisation. For every assignment of links to three roles, ask for all pairs within a core, plus all pairs between the core and a set of partners. The remaining links are left out. Skip empty designs. Supply these candidate designs to the learner. Labels say only whether the design forces a distinction. Generate labels by attempting to match individual copies of the links to unobserved partners. No inequality or optimal plan is a training label.

Use two threshold units with integer weights in −1, 0, 1 and biases 0 or 1. Inputs are the core count, one partner count, the remaining partner count and the unused count. Apply to each partner separately, or a zero placeholder with no partners. A positive output from any unit in any application accepts the design. Exhaust the one-unit and two-unit classes. Minimise classification errors over all labelled assignments. Report ties. In a second fit, try all six orders for assigning the largest counts to roles. Maximise how often the order preserves a successful design at each fixed pair of role sizes when one exists. Break ties deterministically. Save weights and order before testing. Include a one-unit comparison.

We supply the roles, architecture, summation, integer search, sorting and cost comparison. The question is whether small examples identify a decision rule within this class that can be certified beyond training. The mathematics will also need to show whether arbitrary pair schedules or adaptive responses can improve on these designs. No claim that the architecture itself is discovered.

## Checks after fitting

Check predictions against a different feasibility test, including unrestricted pair schedules on small cases, new profiles, changed scale, tied probabilities, near-equalities and the original 100 links. Compare with testing one link against partners and with observing every pair in a single group. Check the width tradeoff by exhaustive search on small chains. Test finite sampling separately. Specify test cases and controls before computing their results. Keep failures and any revisions visible. Lean will check stated parts of the argument where feasible. This design is an internal timestamped record, not external preregistration.
