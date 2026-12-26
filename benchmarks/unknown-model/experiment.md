# Numerical checks and failures

[Study](README.md) · [Study record](plan.md) · [Reproduce](reproduce.md)

All measurements here are simulated. The counts describe selected challenges to a decision rule. There is no statistical model of instrument failures and no training set. Repeated tests of the same orbit are dependent. No frequency in these tables estimates the probability of an astronomical event.

## 1. Gravity with unknown orbital phase

The [physical experiment](binary.md) allows a multiplicative error up to 0.001. The bounds guided the choice of the six settings. After selecting them, [sample.py](sample.py) drew 2,048 new pairs of eccentricity and initial eccentric anomaly uniformly on [0,0.0214] and [0,2π] with seed 26001253. For each pair test the four boundary labels, both extreme calibrated centres and both clock extremes. For the one-bit schedules also test both extremes of the error on the initial half-separation rate, keeping duplicate bit reports. Use the sign of the correction that opposes the explicit projection kernel, switching at actual observation time minus the fixed velocity coefficient. Charge the full adverse sensor error.

| Scheduled time | Binary bit | Tests | Failed | Least observed signed margin / h |
|---:|:---:|---:|---:|---:|
| 0.00939 | No | 32,768 | 0 | 0.00105910 |
| 0.0093995 | No | 32,768 | 0 | 0.00029765 |
| 0.0093996 | No | 32,768 | 0 | 0.00028849 |
| 0.0094 | Yes | 65,536 | 0 | 0.01146179 |
| 0.0095 | Yes | 65,536 | 0 | 0.00251514 |
| 0.00952 | Yes | 65,536 | 0 | 0.00103980 |

All 294,912 trials passed. Fourth-order Runge–Kutta integration of anomaly, height and velocity used 8 and 16 steps on each side of the switch. The largest change in margin was below 1.5 × 10⁻¹¹ h. [Results](data/sample.csv)

### How the indistinguishable pair behaves

[binary_check.py](binary_check.py) integrates in physical time and finds the phase shift for the opposite boundary pair. At 0.0093996 the half distance of the selected states is about 0.2500361 h. At 0.0094 it falls to 0.2499913 h. Two balls of radius 0.25 h then overlap. The two unperturbed reports relative to the comparator Ĉ/n at that time are about +0.25017777 h and −0.24980478 h, before measurement noise. Their midpoint gives the interactive example.

At 0.0094 the terminal distance would be about 0.006554 if the subsequent force corrections were zero. Adjusting two parameters in twelve later segments gave a distance below 3 × 10⁻¹⁴ in a second integration. Ten independent time settings were checked with DOP853 and RK45. [Numerical examples](data/binaries.csv) tabulate the fitted controls, change in the early half difference and final residuals. The [endpoint proof](endpoint.md) supplies the exact existence result for every time in the relevant interval.

## 2. Entirely unknown force functions

The [broader models](theorem.md) use absolute additive disturbances. The same target schedule and the same disturbance histories are used for two rules. One cancels the constant acceleration with ℓ = 0.0047 at time 0.0094. The other optimises the tilt for a known fixed acceleration −8/(3√3) and uses its corresponding threshold. It has no access to the true force. This measures the risk of applying that calibration across the whole library. The disturbance opposes the first rule. It was not separately optimised against the second.

For each law use all 256 labels, both extreme centres and clock offsets −10⁻⁸, 0 and +10⁻⁸. Each test includes the worst additive measurement error. A failure means the signed margin is nonpositive. The table scores the raw signs even when the planner would withhold the schedule. The [settings](data/protocols.csv) and [fresh force curves](data/laws.csv) were generated before scoring. The two cases use d = 0.25 and 0.05, respectively. The constructed laws are recomputed for the relevant d.

| Background | Trials per d | Cancellation failures at 0.25 | At 0.05 | Fixed calibration failures at 0.25 | At 0.05 |
|---|---:|---:|---:|---:|---:|
| Circular gravity | 1,536 | 6 | 0 | 0 | 0 |
| Linear restoring | 1,536 | 6 | 0 | 0 | 0 |
| 64 fresh position laws | 98,304 | 384 | 0 | 29,889 | 29,889 |
| Two clipped position laws | 3,072 | 12 | 0 | 1,536 | 1,536 |
| Two rate-limited fields | 3,072 | 12 | 0 | 12 | 0 |
| **Total within assumptions** | **107,520** | **420** | **0** | **31,437** | **31,425** |
| Outside, rate 0.2 | 3,072 | 12 | 6 | 6 | 0 |

The constant-force calibration worked on these gravity and linear flights. It broke down on new laws with large offsets. A negative clearance for a particular rule alone would not establish that every rule fails. The general negative results use full pairs of histories.

[score.py](score.py) compared the classifications on grids of approximately 128 and 256 steps, restarting at switches. They agreed on all trials. The largest grid change was below 0.0000035 h. Adaptive DOP853 checked the least favourable cancellation example for each of 432 rows with discrepancies below 0.00000024 h. [Detailed scores](data/scores.csv)

[witness.py](witness.py) separately integrated 138 pairs to contact and evaluated their explicit continuations. The greatest difference from the predicted half difference at contact was under 8 × 10⁻¹¹ h. No sampled acceleration exceeded its allowance. The tail check includes the varying mean acceleration in the two unequal rate fields. Using a fixed mean there would require excessive correction. [Contact checks](data/contacts.csv)

## 3. Testing a rule that declines

The 0.2 field failures prompted the [refusal question](refusal.md). In a separate test set d = 0.05 and reduce the clock error to ±4 × 10⁻⁹. Withhold when the absolute difference from the comparator is at most 0.012 h. Use the same adverse sensor error. The new time-dependent fields have eight constant slopes in time, of one sign per field, with independent magnitudes in [0.045,0.09]. Include both slopes ±0.09 as single ramps. The faster fields test the limit of the rule.

| Sample | Trials | Wrong without refusal | Declined | Wrong after refusal |
|---|---:|---:|---:|---:|
| Original 70 backgrounds | 107,520 | 0 | 0 | 0 |
| 64 new fields and two limiting ramps | 101,376 | 91 | 198 | 0 |
| Two ramps at rate 0.2 | 3,072 | 6 | 0 | 6 |

[guard.py](guard.py) checks the new time-dependent fields by exact integration of the piecewise polynomial integrands in floating point and by Runge–Kutta integration with restarts. The discrepancies were below 6 × 10⁻¹³ h. [Row results](data/guard.csv)

A refusal can protect a user against a specified widening of the model class. The last row shows why abstaining near the decision boundary offers no general protection against an arbitrary model error.
