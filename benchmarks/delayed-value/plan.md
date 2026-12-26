# Delayed value · test plan

26 December 2026. Written locally before the first fit. This is a project record, with no external preregistration.

## Question

When no first reading alone helps the decision, will final success train a network to choose a first reading that makes the second more useful? All tasks are synthetic binary decisions. The scalar objective is the probability of a correct final guess with two different readings. There is no charge for calibration in that score. We count calibration separately.

## Training and selection

* Use only newly generated routing tasks with 3, 4 and 5 buttons. A uniformly selected button routes its different outcomes to different second buttons. The target is the product of two signs. Shuffle button names and every button's answer alphabet. Train five initialisations, seeds 201 through 205.
* For each fresh layout, collect independent labelled examples separately for every unordered button pair. Use eight times the number of joint answer cells per pair on average, with sampling variation across cells. A policy sees empirical signed label means for each cell. Empty cells are zero. Use the empirical majority for the final guess and a fair coin for a tie.
* An eight-unit shared network with two levels of pooling chooses both readings. Supply the order of pooling, the two-reading budget and the terminal guess rule. Train from sampled terminal correctness. Supply no first-button labels, preferred follow-ups, branch map, true means or lookahead values. Use 600 updates of 64 fresh layouts per seed. Score all final fits, with the first seed as the worked policy.
* Choose deterministically at evaluation, averaging uniformly over exact ties. Report both the selected first button and the expected accuracy using the true law only for scoring.

## Transfer and controls

1. Freeze all five fits before transfer scoring. Test 3, 4, 5, 6, 8, 12 and 16 buttons. For sampled calibration use 128 independently permuted layouts per size and budget, shared across fits. Test 1, 8 and 32 times the joint cell count per pair. Use a separate seed stream starting at 46000. Also test population means.
2. Withhold the family where every fixed pair is equally useful. In the main version one button spreads its follow-ups over different answers while every other button concentrates all follow-ups on the same answers. Test exact population inputs on the same sizes. Probe finite calibration on 3, 4 and 6 buttons at 8, 128 and 2048 times the cell count, 128 layouts each. Treat those costs as a limitation.
3. Compare with the exact best fixed pair, the best adaptive policy, an arbitrary first button with optimal continuation, and a direct empirical planning rule. Remove the dependence of the first selection on the first answer when aggregating potential partners. Also test whether a one-step policy can choose from population single-button scores.
4. Check small cases by enumerating full outcomes and verify the upper bound on adaptive value. Distinguish the effect of architecture, learned parameters and the supplied guess rule. Label any subsequent architecture or training change as exploratory.
