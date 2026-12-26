# Which velocity should we measure in a three-body system?

26 December 2026 · Numerical pilot following [Learning the price of a reading](../learned-influence/README.md)

**A measurement can sharpen the odds of a close approach while leaving the best yes-or-no forecast unchanged.** At half an orbit this happened at 21 of 24 starting points in our complete simulation grid. In the experiment with limited data, the probability forecasts improved at that horizon and the yes-or-no forecasts became slightly worse.

[Initial plan](plan.md) · [Simulations](orbits.cpp) · [Analysis](pilot.py) · [Held-out results and complete tables](data/results.json) · [Solver checks](data/checks.json)

## The question

Take a photograph of three equal masses on the [figure-eight orbit of Chenciner and Montgomery](https://www2.math.upenn.edu/~deturck/m320/3-body.pdf#page=2). We know their positions. Their velocities differ a little from the reference orbit. We can measure **one** of four relative velocity components exactly. Which should we choose to predict whether any two bodies will come within 0.60 distance units by a deadline?

We used Newtonian gravity to generate the outcomes. We reused the [previously trained networks](../learned-influence/data/discrete.json) to choose the reading from 64 simulated examples for that photograph and deadline. An empirical frequency in the selected group supplies the actual forecast. The weights stayed frozen. The simulator data are an essential input.

## What happened on unseen settings

The table gives the percentage of correct yes-or-no forecasts on the remaining 192 velocity settings. Each column averages over all 24 starting points and 64 overlapping splits. The last column gives the four deadlines equal weight.

| One live reading | Quarter orbit | Half orbit | One orbit | Two orbits | Mean |
|---|---:|---:|---:|---:|---:|
| No reading | 74.24 | 77.60 | 97.98 | 99.04 | 87.22 |
| Random component | 76.20 | 77.54 | 97.98 | 99.04 | 87.69 |
| Best fixed component overall, in hindsight | 79.35 | 77.50 | 97.98 | 99.04 | 88.47 |
| Direct count of majority errors | 82.49 | 77.40 | 97.98 | 99.04 | 89.23 |
| Frozen one-guess networks | 82.50 | 77.40 | 97.98 | 99.04 | 89.23 |

The best fixed component overall was the sideways relative motion of the pair. Allowing a different fixed component at each deadline raises the half-orbit baseline to 77.76%. The network's gain came from the first deadline. A direct count matched its performance to practical precision. There is no evidence of a neural advantage here.

For a probability forecast, we used the second set of networks. Here the **mean squared error of the probability** is the Brier score for a binary outcome, with smaller values better. Divide the two-ticket risks saved in the JSON by four to obtain these numbers.

| Probability forecast | Quarter orbit | Half orbit | One orbit | Two orbits | Mean |
|---|---:|---:|---:|---:|---:|
| No reading | 0.18930 | 0.17435 | 0.01994 | 0.00961 | 0.09830 |
| Random component | 0.16601 | 0.16305 | 0.02038 | 0.00992 | 0.08984 |
| Best fixed component overall, in hindsight | 0.14721 | 0.15560 | 0.02010 | 0.00985 | 0.08319 |
| Direct variance calculation | 0.12079 | 0.14785 | 0.02058 | 0.00997 | 0.07480 |
| Frozen two-ticket networks | 0.12080 | 0.14788 | 0.02058 | 0.00997 | 0.07481 |

At half an orbit the probability score improved at all 24 starting points when averaged over splits. At one and two orbits, nearly every setting had already produced an approach. Estimating four separate rates instead of one hurt the probability forecasts on average. In the complete grid the two-ticket networks also sometimes missed small differences. They incurred positive regret on 35 of 96 decisions, all at the two longest deadlines. The largest excess in normalised loss was 0.00232. The one-guess networks selected an optimal reading or a tie in all 96 full-grid decisions.

## A photograph where the answer changes

Consider a start one eighth of the way around the reference orbit, index 6. The following calculation uses all 256 settings to explain the result. Every entry counts the close approaches among the 64 settings consistent with that one measurement.

| First velocity reading | −0.06 | −0.02 | +0.02 | +0.06 | Correct guesses out of 256 |
|---|---:|---:|---:|---:|---:|
| Pair along AB | 27 | 14 | 12 | 12 | 191 |
| Pair across AB | 18 | 3 | 16 | 28 | 191 |
| Third body along AB | **39** | 16 | 4 | 6 | **205** |
| Third body across AB | 13 | 17 | 16 | 19 | 191 |

For the quarter-orbit forecast, only the group with 39 approaches changes the optimal guess to yes. In that group, 39 correct guesses replace 25. **Knowing one reading first and leaving one until last answer different questions.** If we already knew three components, the largest average gain would come from filling in the pair's sideways motion. That final reading would correct 51 errors, compared with 49 for the third body's motion along AB. At two of the 24 starting points, the best first and last choices had no overlap at this deadline.

Advance the deadline to half an orbit without changing the photograph. The pair's sideways reading now produces **64, 43, 37 or 54** approaches out of 64. Even the smallest count favours yes. This reading is the best for predicting a probability, and all four tie for yes-or-no accuracy. Across the 24 starting points the unique best first reading for probability switched nine times between the two deadlines. For yes-or-no accuracy no strict winner switched to another strict winner.

With perfect knowledge, observing a component cannot lower optimal accuracy because we can ignore it. A strict improvement requires some groups on each side of 50%. If all rates lie on the same side, the same guess wins in every group. In contrast, for a squared-error forecast the gain equals the variance of the conditional rates. Expand the mean square around their common mean to see this. Even when all rates exceed 50%, differences matter. With limited data an estimated rate may cross the threshold by mistake.

## Physical and statistical assumptions

* Set the gravitational constant and masses to one. Use Simó's rounded starting values and period 6.32591398 in figure 1 of the [original paper](https://www2.math.upenn.edu/~deturck/m320/3-body.pdf#page=2). We used this orbit previously as a reference in Geometry Atlas, stop 28. The reference orbit's sampled minimum separation was about 0.691. The threshold 0.60 defines an encounter in this model, without implying a collision or escape.
* Sample positions and nominal velocities at times iT/48 for i from 0 to 23. The two relative velocities are (vB − vA)/√2 and (2vC − vA − vB)/√6. Resolve each along the line from A to B and perpendicular to it, positive counterclockwise. Give each of these four normalised components an independent uniform offset of −0.06, −0.02, +0.02 or +0.06. The inverse transformation preserves total linear momentum. Energy and angular momentum vary across initial states. Times refer to the reference period. Perturbed trajectories need not be periodic.
* There are 6,144 perturbed initial states. The four deadlines reuse these trajectories. The second half of the reference orbit is a reflection check with the two perpendicular offsets reversed. All corresponding event labels matched. These photographs and splits are related, so we report finite averages without treating the repeats as independent evidence.
* In each of 16 randomisations, permute the four levels independently on each component and group by the sum of their new indices modulo four. Each group of 64 contains every triple of levels exactly once. Use each group alone as simulator examples, then score on the other three groups. Each possible reading has 16 examples and 48 test cases. Uniformly average tied component choices. Guess yes for a tied outcome. No test outcomes enter the selection rule. Example states for a given split can be reused across all four deadlines.
* We supplied the grouping by candidate reading. For each of its four possible values, pool the unknown settings and run the appropriate frozen price curve on the estimated event rate. Choose the reading with the **smallest average remaining price**. Our conversion from a last-reading value to a first choice is part of the experiment design. The network did not learn the conversion or the equations of motion. The direct rules substitute twice the minority rate or four times the binary variance for the learned curve. The simulator examples have a cost even though the one live reading is the only cost compared here.

## Numerical checks and replay

The [fixed-step solver](orbits.cpp) uses fourth-order Runge–Kutta without softening, stopping at the first sampled separation at or below 0.60. All event labels agreed at 3,072, 6,144 and 12,288 steps per nominal period. On the finest grid the reference orbit closed to within 4.2 × 10⁻⁸ in position. Maximum sampled absolute energy drift over perturbed runs was below 7.3 × 10⁻¹³. We sampled conservation every 64 steps and at the stopping event.

A [second implementation](check_orbits.py) uses adaptive DOP853, checks pairwise distance minima and deadlines, and stops early below 0.55. It agreed on all 24,576 primary event labels. These checks give numerical evidence. They do not formally enclose the exact trajectories. A [separate score check](check_scores.py) runs the original networks on the grouped records and scores each withheld velocity setting directly.

Keep the adjacent [learned-influence](../learned-influence/) directory. We used Python 3.12, NumPy 1.26.4, SciPy 1.15.3 for the adaptive check, and GCC 13.3 with OpenMP.

```sh
python3 -m venv /tmp/orbit-study
/tmp/orbit-study/bin/pip install numpy==1.26.4 scipy==1.15.3
/tmp/orbit-study/bin/python -B pilot.py --saved
/tmp/orbit-study/bin/python -B check_scores.py
/tmp/orbit-study/bin/python -B pilot.py --jobs 4
/tmp/orbit-study/bin/python -B check_orbits.py --jobs 4
```

[First encounter ticks](data/ticks.csv) have one row per starting phase, 256 columns in lexicographic offset order and zero for no encounter before or at two periods. One tick is T/12,288. [Reference positions](data/reference.csv) list three x,y pairs every T/384. The results JSON uses deadline, phase, component and level order for the complete counts. Use `pilot.py --rebuild` to replace the saved data locally.

## Scope

This is an AI-assisted numerical pilot, with a synthetic prior, noiseless observations and one orbit family. It gives no general solution to the three-body problem and makes no claim about long-term predictability, chaos, real telescope data or priority. Related questions include [Lorenz and Emanuel on targeted observations](https://texmex.mit.edu/ftp/pub/emanuel/PAPERS/lorenz98.pdf) and [Breen and colleagues on trajectory prediction](https://arxiv.org/abs/1910.07291). Here the immediate task is selecting an observation.

A useful next test would keep the forecast difficult at longer deadlines by asking which pair comes closest in a fixed future time window. Compare learning, direct counts and a policy allowed to decline the reading, with continuous offsets, noisy measurements and held-out initial configurations.
