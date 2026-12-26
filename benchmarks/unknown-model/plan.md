# Study record · 26 December 2026

Follow-up to [the previous deadline](../latest-reading/README.md). Keep the 256 starts and the decision about the initial height relative to the ring centre. Allow the starting height of the whole ring to be uncertain, and separately allow an unknown background law. A bound on how fast its acceleration can vary may be more useful than a bound on its value. Test the single projection z − t v/2 with unit normalisation. Its kernel integrates to zero against a constant acceleration. Look for an upper obstruction even with an exact final state, then ask which extra calibration matters.

Separate a broad, locally bounded family of equations from a smaller set of time-independent force laws. In the latter, test whether the broad guarantee is needlessly conservative. Compare frequent changes with a fixed model error of similar amplitude. Include the earlier nonlinear force. Use independent numerical checks and keep outcomes on new laws separate from any worst-case result. A positive margin for one time is not evidence for failure at every later time. Record the protocols before running the new laws.

## Families chosen for the proof

Retain the binary period 2π, centre near 1/√8, radius 0.00001, and the error h/4 on the extra reading. In a new model family the residual acceleration is additive with absolute bound A = 0.001 × 8/(3√3). This matches the size of the largest correction in the prior example. Allow the centre to move by up to h/4. First allow a background acceleration changing at rate at most J, from 0 to 0.04, along the flight up to time 0.014. Separately allow autonomous height-dependent laws with local acceleration between −2 and −1 and slope at most 5. These are different hypotheses. Give explicit failure examples and check whether calibrating the centre or learning an acceleration offset gives greater guaranteed time.

## Before nonlinear scoring

The bounds suggest calibrating the centre before the target reading. At t = 0.0094 a prior centre error of 0.25 h defeats even knowledge of one exact background, while reducing the centre error to 0.05 h should work for either unknown class. Test this comparison with a deliberately difficult pair and with other models.

For the position class test the original circular force, its matching linear restoring law, the upper-bound pair of clipped restoring forces and 64 unseen continuous piecewise linear laws with seed 26001251. Use 40 intervals spanning z* ± 0.00025. Draw the central magnitude in [1.005,1.995] and independent slopes in [−5,5]. Also test the rate-limited pair from the proof. Hold the error k = 0.25. Store the proposed settings before scoring. Use the scheduled time 0.0094, all 256 labels, both extreme centres and three clock offsets (0, ±1e-8), with the residual opposing the projection for each label. Test both the 0.25 h prior and the 0.05 h calibrated bound, including the centre reading at the common midpoint. Retain failure counts rather than averages alone.

Check each impossibility profile at contact and afterwards. Use an independent nonlinear solver for selected checks. To test model misspecification, try a faster changing background with rate beyond 0.04. Keep out-of-class results separate. These simulations validate the construction under selected inputs. The proofs supply the uniform claims.

The settings were written before the simulation. The two additional comparisons are a nominal constant-force design on the same flights and a field changing five times as fast as the rate limit. The SHA-256 checksums of the stored inputs are

    3fcfb3b960ec587b2dd03f9d2fdafd74e6314731fbfca48fede155bed36139e0  data/laws.csv
    12c05f30a31f7ea12558ac3ada7f357b470abc90f89d57362e0d54ef518997f4  data/protocols.csv

## After the first run

The faster field defeated the protected reading on 6 of 3,072 calibrated trials. This raised a separate question. Could an observer recognise the faulty model from the observations and withhold the answer? Look for two entire experiments, one inside the assumptions and one outside, that give precisely the same evidence. Check the original numerical results by doubling the integration grid.

## A follow-up on when to decline

Use the calibrated centre (d = 0.05), the same time, sensor, labels and centre extremes. Reduce the clock allowance to ±4e-9 for this separate test. Compare always using the sign with withholding whenever the absolute measured difference is at most 0.012 h. Exercise the limit of 0.09 on the rate of change, both ramps and 64 fresh fields. For field i use a central value uniform between −1.99 and −1.01 and a piecewise linear function of time with eight equal segments up to 0.014. Independently draw the slope magnitude on each interval uniformly in [0.045,0.09]. Alternate the overall slope sign between successive fields. Add the two steeper ramps of magnitude 0.2 from the first experiment as a check beyond the revised promise. Use seed 26001252. Use the same adverse residual and choose the extreme measurement error against the correct decision. Record decisions, errors and refusals. The 70 original in-class laws can be checked by the analytic lower bound and the new clock offsets.

## Physical transfer after the broader study

Return to the prescribed eccentric binary equation and the earlier multiplicative force error. Keep the calibrated centre and the same target projection at exactly 0.0094. Vary the eccentricity and initial phase together. Seek an interval bound that applies to every phase and all 256 starts. In the other direction seek opposite labels with the same scalar reading, allowing the phase to differ. This is a test of the single reading alone. The general impossibility constructions need not belong to this narrower physical class. Check numerically with the eccentric anomaly integrated as an extra state.

## Exact endpoint follow-up

The early intersection was checked first. If the correction is zero from the early observation onwards, the constructed pair near t = 0.0094 ends about 0.00655 apart at one orbit. A linear sensitivity calculation indicated that later corrections might remove the discrepancy. Test continuations that are constant on subintervals of eccentric anomaly, with two adjustable parameters. To extend the impossibility argument to an exact target endpoint we must prove that both coordinates can be made identical for the whole early time range. Numerical agreement to a tolerance alone is insufficient. Keep the binary phase unobserved in this comparison. A separate reference that constrains phase would add data.

## After the continuation check

The opposite early histories have different directions of radial motion in the binary. Test one extra bit from a sensor of the initial rate of change of half-separation. Allow either bit near a turning point. Shift the threshold down on expansion and up on contraction. Use a fresh numerical check with continuous random eccentricities and phases, seed 26001253, all boundary labels and extreme centre errors, both camera clock extremes and the same adverse disturbance and sensor errors. Check the three recorded one-bit schedules and the three schedules without it. This is a further test of sufficient conditions selected using the interval bounds.
