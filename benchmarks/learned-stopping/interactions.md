# Exploratory interaction model and new evaluation

The original ensemble missed the route on every case reaching five readings. A separate pilot on training layouts 3200, 3201 and 1100 found that a sum of 24 products could fit the label function from complete calibration records. Use this as a fresh research direction and keep the original failures.

## Model fixed before the new test

* Fit a scalar predictor using only 8,192 complete practice vectors and terminal feedback. Evaluate three initialisations with 1,200 updates each and keep the lowest practice squared error, reporting all three losses. No held-out predictions, paths or depths enter selection. Use initialisation seeds 100 times the layout index plus 0, 1, 2.
* Supply two kinds of calculated inputs to a shared policy head. One is the conditional mean prediction. The others are expected conditional variances, one per unread button, when resampling that button last. Use the known uniform independent reply distribution and the fitted predictor only. These summaries are an explicit new mathematical prior. Compute them by products of small moment matrices.
* Train three policy coefficients from terminal success less 0.05 per reading, with no intermediate reward. Use only layout 1300, whose useful path length is always two, and its practice half. The terminal scores are opposite slopes on the mean. Reading scores use a shared affine function of the corresponding variance. Do not supply or supervise length, button roles, routes or signs of the weights. Freeze that head for all later runs.
* Test on 12 previously unused layouts of the five-reading mechanism (4100–4111), plus 8 further standard layouts (4200–4207). Refit only the predictor on each layout. Use the same half-sample convention as before. Score all policies on withheld vectors and separately on all possible vectors. Compare with the direct planner. Test whether replacing the variance by the variance of the next conditional mean, which measures immediate information, preserves performance.
* The analytical guarantee for a perfect predictor is conditional on the learnt score inequalities. Verify the inequalities and the moment calculations separately. No claim of a generally optimal search algorithm.

## Amendment before opening the transfer layouts

With the full price from step one, the shared policy (seed 61) learnt to stop without looking on the training layout. Preserve this head and report it as a failed control. This result preceded evaluation on the 20 new layouts. Compare a cost curriculum with identical training objects, random seed and 600 updates. Make readings free for the first 200 updates, increase their cost linearly to 0.05 over 200 updates, then keep 0.05 for 200 updates. Freeze this second head for the new evaluation. The schedule changes only the monetary reward. It supplies no path or length. Also repeat both head fits at seeds 62–65 as a diagnostic, without choosing among them.
