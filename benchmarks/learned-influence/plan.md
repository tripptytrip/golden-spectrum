# Learning the price of a reading

26 December 2026 · Local design after development pilots, before the primary fits and test suite.

## Question

Can a network learn the total effect used in the previous study from paid outcomes alone? Distinguish a ranking from a calibrated score. We supply a price game, an attention architecture and a complete table of binary outcomes for each practice game. The learner gets no conditional variance, sign count within a matched row, route, time, advantage label, value of a button, or single-button training offer. The environment uses a separate forecaster. At evaluation compare the models with mathematical quantities hidden from the trainer.

## Pilot decisions

First we supplied the grouping of records to a pooled network. Two different payoffs produced different bids for imbalanced outcomes. We removed grouping, tried dense attention with a lookup table of colour similarities, and saw sensitivity to colour names. A shared interpolation between matching a colour and averaging all colours gave much more consistent bids even when internal weights differed. Pilot seeds were 1, 2, 3, 8 and 11. The tests below are internal replications. No external registration.

## Fixed experiment

* Each model sees binary answers on a full grid of three or four independent, uniform four-colour variables. Alternate (available, offered) as (3,2), (3,2), (4,2), (4,3). Generate a random function on a random subset, with random sign bias. The offer conveys the last missing bundle. The other colours will be revealed after the choice. The network receives a mask, a grid, a random price and feedback for one randomly selected action.
* Buying earns one minus the price. Otherwise, given the other colours, a separate fitted forecaster makes a fixed best guess from its predicted probability (one) or issues two independent draws from that probability, winning if at least one is right (two). No direct control of either draw. The learner sees the resulting one or zero. Fit the forecaster from sign feedback on different rows of 16 and 64 outcomes. Never provide it with the value of information.
* Use seeds 201 through 205 for each reward. Primary shared attention starts from identical mixing weights 0.5 for included and excluded axes. Learn both and a piecewise linear response for each action with 12 intervals and a separate price slope. Run 12,000 Adam steps of 128 games. Also run unrestricted colour logits with the same designs and steps. Diagnostics on 201 and 202 hide the offer mask or permute the grids against feedback. No seed selection. Report the first fit, individual fits and the mean of all five scalar bids.
* The measured bid is the price where the two fitted payoffs cross. Quote it in units of the theoretical cost of guessing on a fair sign under each reward. No fitted offset, clipping or test calibration. Primary benchmark is the mean absolute error on both single-button offers for all 65,536 binary truth tables on two four-colour buttons. Include worst case errors, strict ranking, error against the other reward and the constant and balanced cases.
* Test transfer to the 20 seven-button layouts of the previous paper with the saved outcome predictors, using their predicted signs only. Check every true prefix and all alternatives, stopping decisions and estimates of remaining length. Keep the previous three decision coefficients fixed. Then fit the previous outcome model with identical restarts on twelve previously unused extended layouts 6100–6111. Evaluate the price networks without refitting. Record both actual decisions and comparisons using exact outcome tables separately. The supplied forecaster and the per-layout predictors are distinct models.
* Explore what the experiments permit us to prove. Derive a bound for networks with the learned mixing factors and show why rankings or the original routed family alone do not identify the general rule. Keep further designs separate.
