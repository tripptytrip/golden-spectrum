# Uncertain gravity · study record

26 December 2026. Follow-up to [predicting robustness](../predicting-robustness/README.md). The question is which labelled divisions remain usable when the gravitational model is a little wrong. Keep the labels, their orientation and the nominal time fixed. A change in the physical trajectories can destroy the division, turn it, or simply move it relative to the expected line. Count these separately.

## Before the first altered trajectories

Use the ten-start nominal half from the preceding study. Its nominal full hull radius R sets a primary noise budget of R/4 in the same coordinates. Include failures and nominal zeros. Give every test point independent Euclidean error of at most this amount. An optional separate calibration experiment returns one height or velocity at the same deadline from one known start with the same absolute error allowance. It shares the force law with the test, and must be chosen before seeing any outcomes.

Perturb the third body's acceleration only. Keep the prescribed binary motion fixed for the first family. Set s = z²/(ρ²+z²). Multiply the force by 1 + δ[(1−s)a + sb], with a,b in [−1,1]. The five forecast models comprise the nominal law and the four corners. Compare absolute state error, the nominal line, a single best line for all the models, a line chosen separately per model, and one calibration to shift a line. Optimise an affine dependence on the reading with the nominal normal held fixed. Derive what the result protects for common mixtures of calculated trajectories.

Withhold intermediate coefficients. Separately try an unmodelled periodic multiplier of size at most δ, and small eccentricity errors. Keep their fixed-time, fixed-height force discrepancies within the same relative allowance. Keep the distinction between interpolating trajectories and interpolating forces. Count a policy as failing if even one challenge model or one allowed noise choice defeats it. Check decisions with the direct margin and selectively with an adaptive solver.

Use 16 standard and 16 wider centres for development. Try δ of 0.0001 and 0.001. Decide on the final strategy before forecasting fresh centres, save the forecasts and score the hidden variants separately. The study uses synthetic controls, no fitted network and no real observations.

## Pilot and fixed rules for new centres

Seeds 26001242 and 26001243. At 0.1% error, of 384 settings, 301 had positive nominal tolerance. Among those, 298 retained more than a quarter of it with a separate line for each of five models. A single common line worked in 14. With a nominal direction and optimised affine dependence on one height or velocity we obtained 182. But 36 of those 182 failed when confronted with the four periodic perturbations. This motivated an expanded model list and a calibration that uses exactly the same projected coordinate as the test. This is one scalar if directly observed. An instrument that separately measures height and velocity needs both to compute it.

Use two new groups of 64 centres, seeds 26001244 and 26001245, with 512 standard or 256 wider starts and a 0.31-spacing offset. For each test 100 and 1,000 parts per million, primarily the latter. Three radii and four deadlines per centre as before. Use all views, with a separate tally for the earlier arc conditions, evaluated on the nominal ring only. Forecast at 1,024 steps per period. Compare 11 models comprising the five above plus ±cos M and ±sin M multipliers scaled by δ, and eccentricity displaced by ±δ(1−e)/4. M is the instantaneous mean anomaly. Also compare the five-model proposal on its own.

The primary policy uses a common oriented line if available. Otherwise try to subtract one known start's projection along the nominal normal from every target projection. Choose the reference and intercept to maximise the worst tolerance across the eleven models. Withhold if neither exceeds R/4. Keep the maximum among the ordinary height or velocity options as a comparison, plus a free coefficient on the projected reference. As a low-cost control choose the first nominal positive support as the reference.

A second policy keeps the same direction options and expands the required set to include the first-order response to a relative force error constant in each quarter-period and arbitrary in [−δ,δ] between quarters. Allow the common line intercept to change. Otherwise reselect the reference and intercept. Also track a stricter gate that requires the second policy to exceed 1.5 times the target. Save both policies' predicted worst quarter sequences before scoring. Use one common history for the entire ring and reference. Check both histories against both policies where both make a prediction. This is a targeted finite stress test. The linear response extremum covers all sign choices only in that approximation.

Reference integration at 2,048 steps. Check the 11 planned variants again and test six unseen coefficient pairs on edges or inside the square. Challenge separately with ±(0.6 cos M + 0.8 sin M), ±cos(2M) and a different spatial profile ±[1−8s(1−s)], each multiplied by δ. Record every false assurance, including the distinction between an incorrect line and an inseparable partition. The coefficients are deterministic stress cases. No distribution over unknown laws is inferred.

## After scoring

The time-aware rule missed 19 decisions at 1,000 ppm. Check all 19 limiting trials with the independent solver, the three closest retained successes for each new panel and allowance, up to three losses of intrinsic tolerance per panel and allowance under the basic rule, and the incorrect nominal label choice. Use a complex directional perturbation to investigate a large finite-difference discrepancy. Preserve the real-step result.

Separately seek an exact example with a common unknown correction to a circular binary. Use a much smaller starting velocity and an explicit bound on spatial variation. The proof and its illustrative grid sizes constitute a new construction. They are independent of the test scores and do not turn the empirical decisions into guarantees.
