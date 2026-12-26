# How reliable must the local evidence be?

[Main study](README.md) · [Follow-up plan](reliability-plan.md) · [Simulation](reliability.py) · [Results](data/reliability.json)

## A limit even with infinite data on every neighbouring pair

Consider an even number d of links. Each trial starts with a fair sign. In the first population, with probability 1/d every link reverses the sign. Otherwise no link does. In the second population exactly one uniformly chosen link reverses the sign.

At any one link the two populations have the same entire distribution of paired signs. The incoming sign is fair and independent of the reversal pattern. The outgoing sign differs with probability 1/d. Yet the two ends **always agree** in the first population and **always disagree** in the second. At d = 100, every link agrees in 99% of cases. Knowing all 100 adjacent distributions exactly still leaves the endpoint direction undetermined.

The [audit](verify.py) enumerates both populations for d equal to 2, 10 and 100. The ambiguity assumes access only to separate pair distributions. Jointly aligned trials across the chain would reveal the difference.

For a path with a specified expected sign on each edge and error probabilities bounded by εᵢ, the chance of an incorrect sign after composition is at most min(1, Σεᵢ). An error requires at least one failing edge. The bound is sharp under upper bounds alone. Assign disjoint failure events of probabilities at most εᵢ whose total is min(1, Σεᵢ). Exactly one link fails on their union. Independence is a substantive extra assumption.

## A controlled intervention on the same trained network

The first graph experiment forced every unrelated edge to give a mixture of agreements and disagreements. Replacing these by four independent fair reports made 519,927 of 4,157,056 unrelated edges appear unanimous. The exact probability per edge is 2/16. The trained update is doing what it was taught. The reports now tell it the wrong thing.

We tested a way to gather more evidence without refitting the network. Give a single edge K distinct probes. Keep the first as a shared reference and take three new probes per call. Reuse old ones only to fill a last group or make the number of calls odd. Start with a live state. If any observation differs from the first, at least one four-bit record is mixed. The trained cell then sends zero permanently. If all agree, it preserves the message. If all reverse, an odd number of reversals gives one reversal. The grouping is supplied.

For this restricted method, the smallest possible number of calls is the smallest odd q with 3q + 1 ≥ K. To see necessity, join two probe positions when a call reads both. A disconnected arrangement would accept opposite constant signs on different components with no mixed call. A connected arrangement begins with at most four positions and each additional overlapping call covers at most three new ones. Finally, the all-reversing record requires odd q. The shared reference construction attains both bounds. For K = 21 or 22, seven calls suffice.

## A quantitative threshold for these graphs

Consider one graph with 64 interfaces, each comparing 12 settings with 12 others. There are 9,216 edges. An intact graph has 768 true links and 8,448 unrelated edges. A broken graph has one fewer true link. Unrelated comparisons use fair signs, independent across probes and edges. For a true link, let e be the independent probability that a single final probe reports its sign incorrectly. Write M for unrelated edges and L for true links.

    Probability of recovering every edge
        = (1 − 2^(1−K))^M × (1 − e)^(K L).

For error-free true links, 20 probes give 98.40% and 21 give 99.20% on an intact graph. **21 is the minimum for 99% whole-graph recovery by this unanimity rule** in either case. For the entire earlier collection of 4,157,056 unrelated edges, the analogous threshold is 30. A correct endpoint can be obtained even if some edges were decoded incorrectly. These thresholds apply to the stronger event.

At a 1% raw error rate we also tested a fixed odd number r of independent readings of the same underlying probe. A majority vote gives an error probability equal to the binomial upper tail above r/2. For r = 5 and 7 these are 0.0000098506 and 0.0000003416698 respectively. Repeated measurements keep a fair underlying sign fair on unrelated edges. For efficiency the simulation samples the vote from its exact distribution.

With K = 22 and r = 7 the probability of a completely correct intact graph is 99.0247%. For the broken graph it is 99.0254%. Within the fixed, equal odd-repeat designs this is the least worst-case cost meeting 99% for both. Fewer than 21 probes fail because of unrelated edges alone. Five or fewer repeats fail because of real links alone even at 21 probes. Seven repeats at 21 probes fall just short. Nine or more repeats would cost more. This does not establish global optimality among adaptive designs.

The [code](reliability.py) checks the threshold inequalities with rational arithmetic. For independent elementary failure events with probabilities summing to S, the union probability lies between S − S²/2 and S. The upper bound uses the union bound and the lower one subtracts the sum of pairwise intersections. These bounds already separate the cases at the stated cutoffs.

## Matched trials

There are 1,024 intact and 1,024 broken fresh graphs per row. The rows share the graph geometry and random draws. The two endpoint columns count exact final vectors, including all zeros for broken graphs. An uninformative policy that always stays silent would score 0 and 1,024.

| Raw error on true links | K | Readings per probe | All edges, intact | All edges, broken | Endpoint, intact | Endpoint, broken |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 4 | 1 | 0 | 0 | 0 | 5 |
| 0 | 20 | 1 | 1,002 | 1,006 | 1,022 | 1,023 |
| 0 | 21 | 1 | 1,013 | 1,016 | 1,023 | 1,024 |
| 0 | 22 | 1 | 1,019 | 1,019 | 1,023 | 1,024 |
| 1% | 22 | 1 | 0 | 0 | 0 | 1,024 |
| 1% | 22 | 5 | 854 | 869 | 1,011 | 1,024 |
| 1% | 22 | 7 | 1,014 | 1,016 | 1,022 | 1,024 |

One raw reading per probe under 1% error left the machine silent on all intact graphs. Adding observations can destroy genuine evidence when every report must be correct. In the seven-repeat arm, one of the two misses on intact graphs was a silent answer.

## Cost if we stop at the first disagreement

After a disagreement the final unanimity result is known to be zero. For independent fair signs the expected number of distinct probes needed is 3 − 2^(2−K). For a true link it is one plus the sum of (1 − e)^j + e^j over j from 1 through K − 1. These are the probabilities that the first j reports are still unanimous.

In the seven-repeat, 22-probe arm, always finishing costs 1,419,264 raw readings per graph. Replaying early stopping on the simulated records gives a mean of 295,678 on intact graphs, a **79.2% reduction**. This comparison keeps the full batch of seven for every probe taken. It estimates the possible saving under the simulation assumptions. No physical measurement times or deployment costs were observed.
