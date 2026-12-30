# What the researcher was given and what it learned

[Study 243](README.md) · Evidence and scope

## The information boundary

This is a new, small policy trained for this experiment. The earlier studies supplied the records and the question. We did not transfer neural weights. A simulator holds a finite table of possible rows with their binary labels, prior weights and binary readings. One hidden row supplies every reply in an episode. We construct the labels and supply a uniform prior over distinct retained profiles. For the simulated gauge only, each profile has two possible versions with weights proportional to the assumed reliability and error rate.

The simulator conditions the table on each **possible** response to an offered test. For each branch the policy receives a summary of the single measurements that would still be available. It has access to conditional predictions. This is substantial information about joint behaviour, even though no named interaction is supplied. No live measurement is taken to evaluate a hypothetical branch. At execution the actual reply filters the table. A column constant on remaining rows is discarded for free. The procedure stops on a pure label, when no column varies, or when no offered gain is positive. The prediction at stopping is the more likely label. Correct earns 1 and incorrect earns 0. There is no forced number of readings.

Let s denote the probability of the more likely label. A question i has immediate gain gᵢ equal to the expected value of s after its reply minus s now. The estimated net gain from taking i and then deciding again is

    gᵢ − c + P(no) × V(after no) + P(yes) × V(after yes).

V is the network's forecast of the additional score attainable over stopping in the indicated state. We cap it between 0 and max(0, 1 − s − c) and use zero when no useful test remains. These are supplied decision bounds. Ties favour stopping, then the first slot in the shuffled menu. Immediate gains are rounded to 12 decimals and decisions to 10.

The network uses 16 numbers for each state. These are the current minority probability, number of available questions, fraction independent of the target, and the maximum, average and standard deviation of each of three single-question quantities. Those quantities are immediate gain, probability of the less frequent reply and absolute covariance of reply and label. The remaining four inputs are price, minority probability less price, best immediate gain less price and the positive part of that last quantity. The input scales are fixed. Independence is checked by integer cross-products of counts. Merely leaving the most likely label unchanged is weaker than independence.

The network never receives the offsets, central primes, test identities, which row was selected, a known order of interaction, a best plan or the party supplying the evidence. The use of expected gains, conditioning, terminal majorities, costs and bounds is part of our design. The trained component is the continuation value.

## Development and freeze

The fitting script takes 200 groups per earlier window ending at 150, 450, 650 and 850 billion. Training distances are 12, 18, 24, 30, 36 and 48. Random balanced labels give 800 tasks. It adds 2,400 generic random binary tables with four to twelve rows and two to six columns. Labels alternate between randomly balanced and random nonconstant vectors. Some random profiles can coincide. Each task independently has a 25% chance of an extra simulated report with integer right and wrong weights drawn uniformly from 2–9 and 1–2 respectively. Each task has one randomly drawn price from 0.005 to 0.36 for all training rounds. The test menu ordering, target and price sweep are independent of this draw.

We cache every reachable subset of rows, expanding only impure subsets with a possible split. At training time we evaluate the current policy from every eligible training state, including states the current opening policy would never visit. We average terminal correctness and paid checks over the weighted hidden rows. The target is twice the resulting net score less twice the score for stopping immediately. No optimal continuation appears in those targets. States with no useful column or with no room to improve after one payment are omitted from fitting.

The initial policy buys only immediate positive gain. Four rounds fit the previous policy's return and update choices using the formula above. Two tanh layers of 32 and 24 units and one linear output give 1,361 parameters. Each round uses 500 Adam updates with batches of 1,024 states sampled with replacement. The learning rate is 0.006 for 390 steps and 0.0015 for the last 110, divided by the square root of the round. CPU training and data generation use seed 2430201. At evaluation, NumPy runs the saved weights and halves the output before clipping. The 3,200 tables yielded 104,457 cached states of which 51,617 were eligible for fitting.

Training mean reward was 0.68354 for the initial rule, then 0.70109, 0.70049, 0.70064 and 0.70075. We retained the preselected fourth round. The fresh-record score by round was examined only afterwards.

## Fresh decisions

The collector reconstructed four new intervals totalling 149,559,180 primes. The learner, controls, assignment rule, baselines and scoring code were hashed before running the controlled and fresh decisions. The hash files are local integrity records. Development excluded both the worked Study 242 ranges and these four windows.

For each interval take eligible p with p + 42 prime. Group by complete 48-bit preliminary mask and retain the first p in ascending order for each distinct profile at +2 through +40. Each permitted position survives divisibility through 31. Ignore groups with fewer than four profiles. The specified cap of eight never removed a profile. For n rows use all choices of floor(n/2) rows as one class, requiring row zero on that side when n is even to remove duplicates. Shuffling uses seed 2430203. Mask groups contain 1,095 fours, 158 fives, 34 sixes, eight sevens and one eight. Every assignment counts once, with a second calculation giving each group equal total weight.

| Range end in billions | Groups | Tasks | Strict | Immediate | Two steps | Learned | Extra step | Best |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 160 | 412 | 1,755 | 156 | 0.825159 | 0.872820 | 0.872823 | 0.874298 | 0.874339 |
| 360 | 333 | 1,417 | 132 | 0.821431 | 0.870883 | 0.871466 | 0.872378 | 0.872378 |
| 640 | 283 | 1,193 | 104 | 0.822909 | 0.871411 | 0.872034 | 0.873259 | 0.873279 |
| 840 | 268 | 1,155 | 93 | 0.824569 | 0.872132 | 0.872319 | 0.873520 | 0.873520 |

All scores above are net at 0.08. For a strict case, the best immediate gain exceeds c and the optimal opening is strictly better than stopping or any label-dependent first test. We count complete strategy performance separately from getting the first question right. At the main price the trained researcher took an optimal first action in 5,346 tasks and attained an optimal final score in 5,339.

Each method estimates the value of its first question assuming it will use the same strategy for the remaining decisions. To score the full strategy, we average the net reward over all possible reply sequences.

## Baselines and uncertainty

- Immediate gain sets V to zero. Rolling two steps uses the best positive single-question net gain for V. Replan after each reply. A rolling strategy may purchase more observations than its lookahead.
- The extra step uses one further application of the expected-gain formula before the same network estimate. The exact benchmark computes the best continuation including stopping on every smaller subset. Rolling three and deeper searches, bounds, duplicate removal and the larger fixed menu are exploratory diagnostics added after the frozen test.
- The random rule chooses uniformly among nonconstant remaining columns while the minority probability exceeds price. All branches and random choices are averaged exactly. It can continue long after a good guess was available. At 0.08 it reaches certainty but spends 2.125 checks per task.
- The separate quartet test finds all pairs of disjoint pairs of profiles with equal column sums, using the bitwise union and intersection as keys. Each pair is one class. It augments each task with the 80% report and shuffles using seed 2430204. These 36 quartets share groups with the main tasks. The original and simulated controls use seed 2430202.
- Conditional on these tables, priors and shuffles, the decision scores integrate over every hidden row. They have no Monte Carlo error from drawing rows. Assignments repeatedly use the same groups. The descriptive standard error is the sample standard deviation of paired group-average differences divided by the square root of the number of groups. Dependence across groups, one fitted seed, our constructed priors and selected windows all limit extrapolation. We make no claim about a population of natural labels. Thirty-two tie reorderings using seed 2430205 changed the two-step score within 0.871801–0.871922. The trained policy's mean stayed at 0.872199.
- The longer control used one irrelevant bit and 24 shuffled menus at each length. At cost 0.02, the trained policy opened with a relevant test for two necessary bits, then with the 80% report on all trials for three, four and five. Despite that wrong opening it could still choose later readings. Its corresponding net scores were 0.9600, 0.9133, 0.8933 and 0.8700 against optima 0.96, 0.94, 0.92 and 0.90. Eight-bit comparison uses seed 2430206 to hold the menu and order fixed across lengths.
