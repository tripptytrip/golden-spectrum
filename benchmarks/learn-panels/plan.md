# Can complementary measurements be learned from scratch?

26 December 2026 · Local design before fitting. Follows [the earlier masked-history study](../blind-measurements/README.md).

The earlier experiment gave the learner two complementary half-panels and supplied the number of links to inspect next. This study removes those instructions. The competing mechanism, amount of information and cost of a reading matter. We will test them separately.

## Environment and reward

Each episode hides a uniformly located persistent pair among d exchangeable links. Specimens are independent conditional on the pair and population type. In the even population the two links reverse together with probability one half and otherwise neither reverses. In the odd population exactly one of the two reverses, chosen uniformly on each specimen. The two populations have identical single-link probabilities.

First train a network to plan two observations **before seeing either result**. Each specimen has d eligible readings. Every binary mask on the 2d positions is legal, including all readings, none, repeats across specimens, unequal panel sizes and omissions. The initial distribution is independent fair coins. Pay one unit if at least one reversal is seen on either specimen, less one third of a unit per d inspected positions. Readings on both panels are charged. There are no labels for correct actions and no direct reward for number of different links, overlap, complementarity, or balanced panels. Observing a single reversal is an initial discovery goal. It does not settle endpoint parity.

The mathematical tradeoff informed the choice of price and populations. In preliminary algebra we expect a half split to win with 75% even populations. At 50% we expect several splits to tie. At 25% we expect concentration in one specimen to win. Test all three mixtures and retain the same architecture and reward. Check other prices analytically. Do not describe the design as theory-blind.

## Pilot policy

Visit links in random order. The decision for the next link has four possible actions, skip, first only, second only or both. A small shared ReLU network receives the two running panel sizes divided by d. No link identity, group, latent probability, remaining quota, reference split or indicator of a desirable action is an input. Average the logits with their panel-exchanged copy to remove a preference for a panel name. Include a separate untied control with no such averaging at the primary 75% mixture. Use stochastic policy gradients from realised binary outcomes and cost. Test the greedy policy, randomising top ties symmetrically. A greedy policy is different from drawing from the fitted training distribution.

Use 8, 10 and 12 links in training. Keep three independent initialisations for each condition. Choose a checkpoint and a seed on separate 14-link validation episodes by the same observed net reward. Log initial and final behaviour. Freeze weights before testing on 16, 100 and larger systems. Compare the learned designs to the optimum over unrestricted panels and random alternatives. Check which conclusions hold at every size. Retain failures and report any changes of architecture or objective.

## A separate follow-up policy

Train a second network from scratch to choose all readings on a third specimen. Its training pilots are independent fair masks, without a designated partition. On unresolved histories its only reward is observing both reversals on this fresh specimen minus the cost of the third panel. Use the 75% mixture and the same price. It can choose any subset. No pilot outputs, partner identity or required size are given as action labels. Measure the complete three-specimen cost on fresh trials when combining the two policies. Include a comparison with random pilots and the previous hand-designed strategy. Distinguish the two rewards. We make no claim of joint optimality from separate training.

## Scope

Compare policies on fresh draws and by direct enumeration where feasible. Look for counterexamples when the measurement goal changes or when later decisions have access to earlier readings. Separate learned properties from statistical or mathematical guarantees. These synthetic design notes are local records, not an external preregistration.
