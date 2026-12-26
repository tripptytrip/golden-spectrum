# Transfer design after the six fits were frozen

Use 100 links and 51 readings per specimen. No refitting. Deploy the lowest combined validation loss for each representation. Compare six policies. Fill every unchosen slot by a fresh uniform sample from remaining links. Break score ties uniformly. The learned policies use logits rounded to millionths.

* Uniform chooses every panel afresh.
* Joint uses the whole-panel output from the network with inspection coincidences. This is primary.
* Pair uses the same model's two-link output.
* Individual uses the whole-panel output of the network with individual counts only.
* Frequency takes the two most frequent observed hits, scored by their sum.
* Compatible assumes one persistent pair that is active on half the specimens. Any single-hit panel must have inspected exactly the member that reversed. Among pairs consistent with every single hit, prefer the pair touching the fewest blank panels. With no compatible pair, use frequency. This is a strong informed comparison for a persistent pair.

## Decision probes

1. Construct 98 four-specimen records. Links 0 and 1 are always inspected. Link 0 reverses on the first two specimens, with no other visible reversal. One of the other 98 links appears only on the two blanks. A second appears only on the first two specimens. Split the other 96 into two groups of 48, each seen once with a hit on 0 and once on a blank. Each panel contains exactly 51 links. Under the one-persistent-pair assumption only one partner fits. Vary this partner across the 98 records. Compute the exact probability of picking the true pair under uniform ties.
2. Use 8,192 independent histories of six uniform panels on the one-persistent-pair population. Assess all histories with no double. Report exact hits on the hidden pair and the conditional probability of catching a double on one extra panel given the actual pair and selected action. For a control, permute the *mask histories* of non-hitting links within each equal-inspection-count group. This preserves the count representation and the size and observed hit of every panel, while breaking its association with the unobserved partner. Show both representations on the same trials.

## Closed loop

Generate 2,048 matched pairs of odd/even episodes in each family below, independently shuffling the locations for every pair of episodes. Generate new specimens independently. All methods have the same potential specimens, fresh random completion orders and tie random numbers on the same episode. Only evaluated panels are shown to a policy. Start with one uniform observation. Allow two targeted slots on specimens 2 through 10 only. Use the stopping and verdict rules in [the plan](plan.md). Count every cost, including the first panel. Score errors and cost by parity and family. Give paired uncertainty for differences in mean panels versus uniform and individual. Treat common-history pair discovery and closed-loop cost as separate outcomes.

* One persistent pair.
* A 95% share on one pair plus a 5% share on uniform random pairs.
* Three disjoint pairs with shares 60%, 30%, 10%.
* Seven equally likely pairs sharing a centre.
* Fifty equally likely disjoint pairs.
* A uniform pair from all 4,950.
* A fixed group of four.
* All 100 at once.

Draw the indicated group, then in the even arm reverse the whole group with probability one over its size, and otherwise nothing. In the odd arm reverse one random group member. Each matched pair of populations has identical single-link probabilities. These are synthetic tests. Evaluate rates empirically and check the universal risk bounds independently using exact arithmetic.
