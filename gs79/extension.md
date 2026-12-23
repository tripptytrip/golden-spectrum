# GS79 follow-up · When pairs fail

The four-way example and two ambiguity examples were examined during development. The best-imbalance slices were explored directly on these clean tables. The following rule is a follow-up and will be tested through the observation interface.

Give the decoder the requested order. If it emits that many blocks, accept it. Otherwise consider each column with maximal absolute signed single count. Use the majority slice of that clean column (both on a tie). Obtain conditional singles and pairs from observed signed counts of order at most three. Run the frozen network on each such slice. Keep only proposals with the right number of blocks. Require agreement on the proposed partition up to block order, otherwise abstain. Cache all queries. The one high-order query, if any, is on the original full archive.

Test the three development cases. Also draw 64 new systems each for orders five to eight, seed 792108, with the number of common rows cycling from half the core to just below the size of the core. These have more common rows than the training and primary transfer regimes. Include every false proposal and abstention. Compare the original rule with the conditional retry. Partition and successful first query are different metrics.
