# Testing a predicted reading time against nonlinear motion

[Overview](README.md) · [General law](law.md) · [Study record](plan.md) · [Replay](reproduce.md)

The [finite proof](finite.md) gives a guarantee for one specific family. The following experiments test a calculation that is easier to apply to other trajectories. They address two different questions. Is the short-time law already accurate at practical grid sizes? Can a calculation along the whole nominal flight predict when a pair of possible readings will touch?

## 1. Experimental design

We simulated the restricted three-body equation in the [timing law](law.md). The two primaries follow a prescribed orbit with eccentricity e and start at pericentre. One binary period is 2π. The third body moves perpendicular to their plane. The coordinates of the starting ring are height and velocity. The sign of the initial height offset from the given centre is the target decision.

We used four pilot centres, including the [three previous moving centres](../reference-mismatch/experiment.md), and sixteen fresh centres. For eight fresh centres the nominal starting height was positive. The other eight started on the plane with nonzero velocity. Each used 256, 1,024, 4,096 and 16,384 labelled starts. There were 64 fresh centre and grid combinations and 16 pilot combinations. The [plan](plan.md) records the inputs, a root-finding problem during development and how predictions were frozen before testing.

For each grid set

    s = sin(π/N),       r = s²,       h = r s,       δ = s^(5/2).

The correction to the target force may range between −δ and δ. A reference, if present, follows the nominal law. The mismatch allowance is δ. Allow an absolute error of h/4 on the extra unit projection and Euclidean error h/4 on the final state. In this regime a perfect extra reading of a separate nominal reference cannot distinguish the two experiments.

## 2. Predicting the time, direction and a challenging history

We use the transition matrix J(t) from the [timing law](law.md). Along one nominal central flight integrate J and the primitive

    P(t) = ∫₀ᵗ J(u)⁻¹ e₂ |F(u,z_c(u))| du.

Compare adjacent opposite labels from the same arc with starting offsets (±h, ±r cos(π/N)). The second sign is common to the pair. Repeat on the other arc. The relative acceleration caused by a fractional change depends on the sign of the nominal force, which may reverse in mid-flight.

In the positive experiment take correction −δ sign(F) up to a switch time a and +δ sign(F) from a to the measurement time t. Use the opposite profile for the negative experiment. In the linearised equation the half difference of the two states, divided by h, is

    y = J(t) [e₁ + (δ/h)(P(t) − 2P(a))].

The unit direction w is perpendicular to J(t)J(a)⁻¹e₂ and oriented with positive first component. Solve the two equations y = w/4 for a and t. This puts the pair at the point where their error discs touch and gives a single scalar to measure.

**Why this particular pair?** For a chosen w, to reduce the projected separation most, choose the force sign against w·J(t)J(u)⁻¹e₂ times F. When the first factor changes sign only once, at a, these are precisely the two profiles above. If the residual y points along w and is positive, this same pair attains the minimum Euclidean distance in the linear model. Every other pair has at least its projection along w. The program checks the sign pattern at 1,000 sampled times. This is a numerical check of a proposed contact. It does not exclude other switches or later useful windows.

The early measurement may still leave different final states. To challenge the whole protocol we choose a further correction with amplitude fractions uⱼ in 16 bins between t and T, multiplying the sign of the nominal force and reversing between the two histories. Solve for the minimum Euclidean norm coefficients satisfying

    Σ uⱼ [P(tⱼ₊₁)−P(tⱼ)] = −(h/δ)e₁ − P(t) + 2P(a).

This makes the predicted final difference zero. We require every |uⱼ| ≤ 1. In fact no fresh continuation needed more than 8.52% of the allowance. The bins have equal lengths in eccentric anomaly, and all quoted measurement times are in physical model time.

Recompute the direction, switch and continuation at 98% and 102% of the predicted contact time, solving for y parallel to w. All 240 protocols were recorded before the perturbed integrations. These are separate experiments for each candidate reading time. The adversary is allowed to know the proposed schedule.

## 3. Nonlinear challenges

For each arc integrate the two target states with the assigned opposite corrections. The implementation also propagates the nominal trajectory started at the midpoint of that arc's two labels. Compare the extra reading with the projection of that nominal trajectory. The second component of J(T)⁻¹ applied to the deviation of the measured final target from the nominal central endpoint identifies the arc. We check the sign of this component with the allowed final noise. The nominal arc midpoint trajectory is a finite-grid refinement of the linear threshold in section 2 of the [timing law](law.md).

Report each pair's distance divided by twice the error radius. A ratio ≤ 1 permits a common noisy full state. For a signed scalar decision the corresponding test is that both labels land more than one error radius from the threshold on the correct sides.

| Test on 64 fresh settings | Result |
|---|---|
| At 98% of predicted time | All proposed projections separated the tested pairs and the final arc choices were robust. The smallest signed distance was 1.0986 error radii. |
| At the prediction | Both arcs were within 0.053% of contact in all 64 settings. |
| At 102% of predicted time | All 64 settings allowed the same noisy full states at both times for opposite labels. The largest ratio at the earlier reading was 0.90055 and at the end 0.00682 or less. |

The four pilot centres also passed these checks on all four grids. Different grids around the same centre are correlated. In the fresh contact tests, one arc could already overlap while the other was still separated. A predicted contact is a poor operating point if reliability matters.

These simulations probe the two selected boundary pairs per setting. Success for those pairs alone cannot certify all labels or force histories. A measured overlap in both channels is numerical evidence of impossibility at the selected time. The [finite proof](finite.md) is what establishes a whole terminal interval of impossibility for its own setup.

## 4. Why a single short-time calculation can be misleading

The simple leading formula holds the first nonzero term of the starting force. The calculation above uses its changes over the entire early trajectory. Here are the discrepancies for the fresh centres.

| N | Median absolute relative difference between leading and corrected times | Largest nonlinear departure from predicted contact |
|---:|---:|---:|
| 256 | 4.71% | 0.05266% |
| 1,024 | 3.67% | 0.00250% |
| 4,096 | 2.65% | 0.000162% |
| 16,384 | 2.09% | 0.0000113% |

The two columns measure different quantities. The first compares two time forecasts. The second compares the simulated separation at the corrected time with two error radii. Neither directly measures the error in a global latest time.

To check the limiting law we also evaluated the variational equations alone at resolutions through N = 2⁴⁸, without generating a ring or claiming a simulation of that many starts. At that resolution the median switch fraction was 0.500105 for the 11 off-plane flights, against the prediction 1/2. The nine crossings gave 0.707077, against 1/√2. The median velocity coefficients divided by reading time approached 0.499895 and 0.292925 respectively, in magnitude. The largest relative difference between the two time calculations over all 20 centres was about 0.1211%. Some individual series approached the limit non-monotonically.

## 5. Numerical cross-checks

The main solver integrates in eccentric anomaly using DOP853, restarting at every switch, sign change and bin boundary. It works with deviations from each nominal arc in units of h and uses a rationalised force difference. The [second solver](check_flights.py) uses RK45 in physical time, integrating eccentric anomaly as a separate state. It uses direct positions for 256 starts and a separate logarithmic force-difference expression at finer resolutions. Both use the same planned controls. The second solver verifies distances and signed projections. It does not independently derive the optimum.

The 60 direct comparisons agreed to within 2.51 × 10⁻⁸ in the reported ratios. The largest discrepancy over the other 180 was below 1.74 × 10⁻¹⁰. The before and after verdicts agreed throughout. Separately [test_instrument.py](test_instrument.py) checks every label of the finite circular example at the two recommended schedules under selected adverse sign changes, including both extreme clock errors at the earlier schedule. The guarantee for arbitrary histories rests on the inequalities in [finite.md](finite.md).
