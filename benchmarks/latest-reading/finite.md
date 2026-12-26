# A deadline for 256 starts under the nonlinear equation

[Overview](README.md) · [Exact contact equation](contact.md) · [General timing law](law.md) · [Interval checks](bounds.py) · [Run the instrument](reproduce.md)

This is a constructive proof with numerical inequalities checked by real ball arithmetic. It awaits independent review. The two sides of the argument are a working instrument and a pair of allowed histories for which **every** instrument of the stated kind fails.

## 1. Experiment

A circular binary has period 2π and half-separation 1/2. In the dimensionless height and velocity coordinates used in the [previous study](../reference-mismatch/moving-centre.md), the small third body obeys

    z″ = F(z)(1+η),       F(z) = −z / (1/4+z²)^(3/2),       |η| ≤ δ = 0.001.

Time-dependent piecewise continuous errors are allowed. The positive result uses just the bound along the actual path. It also covers bounded height-dependent corrections whenever the trajectories exist. The negative examples use time-only errors. A separate reference can be nominal while the target has its full allowance, so the target–reference mismatch cap here is D = δ. This is a new finite example in the moving-centre setting.

Use these 256 possible starting states,

    z* = 1/√8,    r = 0.00001,    θⱼ = 2π(j+1/2)/256,    j = 0,…,255,
    (z,v) = (z* + r cos θⱼ, r sin θⱼ).

The question is the sign of cos θⱼ, **above or below the central starting height z***. All starts here are above the orbital plane. This choice of centre maximises the magnitude of the nominal force, making the finite bounds especially tight.

Keep the final target measurement at T = 2π and the option of a separate calibration run. Permit one earlier reading of the target at a chosen time t, along a chosen unit direction in (z,v), with absolute error ≤ ε. All other timing and starting data are exact unless indicated. We give the observer even the exact final target state and all separate reference histories for the impossibility argument. The proposed earlier reading can decide on its own.

Set

    s = sin(π/256),     h = r s,      U = r cos(π/256),
    f = 8/(3√3) = max |F|,            A = δ f.

Here h is half the smallest initial height gap between the two classes. The main numerical example takes ε = h/4 ≈ 3.06788457143 × 10⁻⁸. This fixes the extra instrument's error in terms of initial resolution. The [general law](law.md) also treats an instrument with the same error as the final one.

**Claim.** For ε = h/4 the supremum of useful times is strictly between 0.01149076 and 0.01149077. Height alone has a deadline between 0.006223005 and 0.006223009. Even with ε = 0 the deadline is between 0.01358479 and 0.01358480. The term deadline denotes a supremum. A guaranteed readout uses a time strictly on the safe side.

## 2. Two acceleration bounds

Let z_c be the nominal central flight from (z*,0), and x = z − z_c. Take

    B₊ = 1.000001 A,        B₋ = 0.9999994 A.

We prove a bound for all trajectories with B₊ and show that a useful set of candidate motions is realisable with B₋.

**Forward bound.** Through time 0.014 all possible heights differ from z* by at most

    r(1+0.014) + f(1+δ) × 0.014²/2 < 0.000162.

On this interval |F′| ≤ L = 0.0027. Indeed F′(z) = (2z²−1/4)/(1/4+z²)^(5/2), with numerator zero at z*. For p = cos θⱼ, integrating |x″| ≤ A + L|x| twice gives

    max |x| ≤ [r |p| + 0.014 U + A × 0.014²/2] / [1−L × 0.014²/2],
    |x″| ≤ B₊ + 0.00271 r (|p|−s).                                 (1)

The extra term tracks the larger initial displacements of labels farther from the decision boundary.

**Reverse construction.** Consider two histories z_c ± y with initial offsets (h,−U) and (−h,U), the actual labels 192 and 64. If |y| ≤ h and |y″| ≤ B₋ through a time ≤ 0.014, both are feasible. Define the two time-only corrections along the specified curves by

    η±(t) = [F(z_c(t)) ± y″(t)] / F(z_c(t) ± y(t)) − 1.              (2)

Heights remain in the same interval since f × 0.014²/2 + h < 0.000162. The magnitudes of the corrections are bounded by

    (L h + B₋) / (f − 0.000162 L) < δ.

A continuation will also be useful. From any time at most 0.014 with |y| ≤ h and |y′| ≤ 0.000020, bring y and y′ to zero over the next P = 0.065 by the cubic

    y = y₀(1−3u²+2u³) + P y′₀ u(1−u)²,    u = elapsed time / P.

Then |y| ≤ h + P × 0.000020 < 0.0000015 and |y″| ≤ 6h/P² + 4 × 0.000020/P < 0.00145. Up to time 0.08 the paths stay within 0.005 of z*, with |F′| ≤ 0.10. Equation (2) gives a correction bounded by (0.00145 + 0.10 × 0.0000015)/(f − 0.10 × 0.005) < δ. Thereafter both follow the identical central flight. The accelerations can jump at the joins. Height and velocity are continuous. All reference laws may be zero in both experiments.

## 3. A measurement and its precision

For 0 ≤ ℓ ≤ t use the unit direction

    w = (1,−ℓ) / √(1+ℓ²).

Measure w·(z,v) and compare with the known central projection w·(z_c,v_c) at t. The sign of the difference is the proposed answer. Let

    Q(t,ℓ) = [(t−ℓ)² + ℓ²]/2.

The exact identity

    x(t) − ℓ x′(t) = x(0) + (t−ℓ)x′(0) + ∫₀ᵗ (t−ℓ−u) x″(u) du

explains the velocity coefficient. Its integral of absolute weights is Q. By (1), after multiplying by sign(p), the unnormalised measurement has a lower bound

    h − U(t−ℓ) − B₊ Q + r(|p|−s) [1 − 0.00271 Q].

The last term is nonnegative. Thus **any absolute error strictly below**

    [h − U(t−ℓ) − B₊ Q(t,ℓ)] / √(1+ℓ²)                              (3)

suffices when the displayed value is positive. The error budget includes any uncertainty in the threshold. This rule covers every label, with no need to know its starting velocity.

## 4. Choosing the last time

For 0 ≤ ε ≤ 0.70 h define

    M_B(t,ℓ) = h − U(t−ℓ) − B Q(t,ℓ) − ε √(1+ℓ²).

Take B equal to either acceleration bound. On 0.0066 ≤ t ≤ 0.014, the maximum over 0 ≤ ℓ ≤ t occurs at the unique solution of

    U + B(t−2ℓ) = ε ℓ / √(1+ℓ²).                                    (4)

The left side decreases strictly, and t > U/B. The derivative of M_B in t at that maximiser is −U − B(t−ℓ) < 0. The maximum is positive at 0.0066, as seen by testing ℓ = 0.00654 at the largest ε and B. At 0.014 it is negative even at ε = 0 and B = B₋, where the maximum is h − Ut/2 − Bt²/4 + U²/(4B).

Write t(B,ε) for the unique time when this maximum vanishes. Our bounds are

    t(B₊,ε) ≤ supremum of useful times ≤ t(B₋,ε).                    (5)

For the lower side use (3) and (4) strictly before t(B₊,ε). All earlier times also work. Before 0.0066 hold ℓ at 0.00654 or t, whichever is smaller. Along this path M decreases with t. Its value at 0.0066 is already positive.

### The obstruction at every later time

Take t₁ = t(B₋,ε), with maximiser ℓ, and t₀ = t(B₋,0) ≥ t₁. For the two histories of section 2 use y(0) = h, y′(0) = −U. Give y acceleration −B₋ until t₁−ℓ and +B₋ thereafter until t₁. The velocity starts negative, decreases, then rises. At t₁ equations (4) and M = 0 imply

    y′ = −U + B₋(2ℓ−t₁) = −ε ℓ / √(1+ℓ²),
    y − ℓy′ = h − U(t₁−ℓ) − B₋ Q = ε √(1+ℓ²),
    (y,y′) = ε (1,−ℓ) / √(1+ℓ²).

Thus 0 ≤ y ≤ h throughout, and the half distance of the two states is exactly ε. **Even full earlier states with error ε could both report their midpoint.** Any fixed unit projection permits the corresponding midpoint reading.

Keep y′ constant from t₁ to t₀. The height remains nonnegative since its ratio to the initial value on this segment is 1−ℓ(t−t₁) when ε > 0. The half distance can only decrease. Finish with the cubic from section 2 at t₀. This pair rules out every time in [t₁,t₀].

For every time from t₀ through T use a second pair, repeating the construction with ε = 0. Both differences now vanish exactly at t₀. Keep y identically zero afterwards. In both constructions the final states and every separate reference history agree. Together they prove the upper side of (5) without assuming that information from an arbitrary observation decreases monotonically in time.

## 5. Height alone

At ε = h/4, equation (3) with ℓ = 0 gives the lower time by solving h − Ut − B₊ t²/2 = ε. The corresponding time with B₋ gives the upper bound. To verify the upper bound until t₀, for any proposed time t in that range take the constant relative acceleration

    y″ = 2(Ut − h + ε)/t².

Then y(t) = ε and y′(t) = U − 2(h−ε)/t. The magnitude of y″ is bounded by B₋. Its most negative value occurs at the first time, and its positive part is at most U²/[2(h−ε)]. The final speed is below 0.000020 in magnitude. A positive acceleration here cannot turn the velocity positive by 0.014 since 0.014 U < 2(h−ε). Thus y stays within [ε,h]. Continue with the cubic after the measurement. From t₀ on use the exact merge as before. Height-only observations can have the same reported value in each pair.

## 6. Checked bounds and a usable setting

[The numerical checker](bounds.py) encloses the elementary inequalities with 180-bit real balls. It encloses each maximum by evaluating M at an approximate stationary point and adding at most (∂M/∂ℓ)²/(4B) since ∂²M/∂ℓ² ≤ −2B. Bisection uses only definite signs. The following times are rounded outwards.

| Earlier absolute error | A time that works | Impossible from |
|---|---:|---:|
| 0 | 0.01358479 | 0.01358480 |
| 0.10 h | 0.01277450 | 0.01277451 |
| 0.25 h | 0.01149076 | 0.01149077 |
| 0.40 h | 0.01010807 | 0.01010808 |
| 0.50 h | 0.00911841 | 0.00911842 |
| 0.60 h | 0.00806162 | 0.00806164 |
| 0.70 h | 0.00692186 | 0.00692188 |
| 0.25 h, height only | 0.006223005 | 0.006223009 |

At 0.01149076, choose ℓ = 0.008992637886729549. The signed clearance remaining after ε = h/4 exceeds 4.22 × 10⁻¹⁵. The calculated central threshold 0.35359654147176939 has error below 10⁻¹⁵. This setting assumes exact timing.

For a less demanding clock, use **t = 0.011 and ℓ = 0.008747260331195893**. The central threshold is 0.35359485760059284 within 10⁻¹⁵. At ε = h/4 there is still over 6.70 × 10⁻⁹ of clearance. A clock error of ±10⁻⁷ costs less than 3.6 × 10⁻⁹ since |v| + ℓ|z″| < 0.036 near this time. This also covers the change in the nominal part of the reading. Keep the stated direction and threshold fixed when using this allowance.

For the threshold check, integrate the residual F(z_c)+f against the same kernel as in section 3. It lies in [0,5 × 10⁻⁷] by the derivative bound. Hence z_c(u) lies between z*−fu²/2 and that value plus 5 × 10⁻⁷ u²/2. Using these intervals in each of 8,192 subintervals bounds the integral, including the small correction to the velocity. The [computation](bounds.py) rationalises the force difference to avoid cancellation. No numerical orbit solver is required for the proof.
