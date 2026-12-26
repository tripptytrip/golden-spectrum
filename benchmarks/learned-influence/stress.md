# Follow-up after the primary study

The first five shared two-ticket fits all recover the strict two-button rankings. The unoffered mixing weights lie between 0.9974 and 1. They allow a little information to leak across contexts. In a constructed parity test the five-fit mean first makes a strict reversal at 635 active signs and one irrelevant button, based on a floating point calculation. Check this with rational bounds. An ordinary reduction in precision of both mixing weights to two decimal places eliminates the leakage in these five fits. This change was chosen after inspecting them.

Check the worst absolute error over the five possible counts on one four-colour button for the rounded mean. Use exact rational interpolation on the saved binary weights. Derive what this implies, including failure cases, and test the following internal replication.

* Train ten additional two-ticket shared fits with consecutive seeds 301–310 and the same training protocol. Use all ten. Report how many unoffered weights round to one at two decimal places. Report the corresponding count at one place for scale sensitivity.
* Test their average and each part separately. If even one retained weight differs from one at the specified precision, the dimension-independent argument using a pure match does not apply to that average. Keep this result. No dropping individual networks or tuning the number of decimals.
* Also test the different margins predicted by the two types of reward. After inspecting the complete two-button rankings we constructed a three-button example. Use the original ten shared fits for its evaluation. Its inputs and design follow the primary test, so this is a worked example.
