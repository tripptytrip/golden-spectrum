# Predicting a deadline without choosing the force law

[Overview](README.md) · [Calibration](calibration.md) · [Experiments](experiment.md) · [Interval checks](bounds.py)

This is a proof in prose with interval arithmetic for the numerical inequalities. It awaits independent review. The exact statements concern the model families below. No claim is made for arbitrary unknown dynamics.

## 1. The information available

Use the units of the [earlier circular experiment](../latest-reading/finite.md). The last observation is at T = 2π. The number of starts is N = 256. Set

    z* = 1/√8,      r = 0.00001,     θⱼ = 2π(j+1/2)/N,
    h = r sin(π/N),      U = r cos(π/N).

The true centre C may be anywhere within D = d h of z*, with 0 ≤ d ≤ 1/4. The initial state is

    (z(0), v(0)) = (C + r cos θⱼ, r sin θⱼ).

Decide the sign of cos θⱼ, the side of **the actual centre** on which the target started. The least absolute height offset is h. The largest speed is U. The goal is a correct decision for every allowed law, disturbance, label, centre and sensor error.

In addition to the final target state, take one earlier unit projection of (z,v) with absolute error ≤ ε = k h, 0 ≤ k ≤ 1/4. Choose direction and time before observing the target. The impossibility proofs even grant an exact final state, both earlier coordinates with Euclidean error ε and any separate reference histories from independently known starts subject to the same background law and their own allowed disturbances. A reference that directly reveals C or the exact law changes the information available. [Calibration](calibration.md) treats that change.

## 2. What is unknown?

Write the dynamics as

    z″(u) = a(u) + w(u),      |w(u)| ≤ A = 0.001 × 8/(3√3).

Here a is the acceleration predicted by the unknown background law along the trajectory. The residual w can vary independently in each run and is allowed to be piecewise continuous. A is the largest absolute acceleration correction in the previous 0.1% example. The new residual is additive. The stated bounds on the background are local to the first 0.014 time units. Assume the motions exist to T.

We use two descriptions of possible physics.

* **Rate bound.** Along the flight, a is Lipschitz in time with constant J = 0.04. For the numerical family take −2 ≤ a ≤ −1 on the early interval. This allows time-dependent fields and forces depending on position and velocity that obey the same limit along the path. The argument also covers every 0 ≤ J ≤ 0.04, including an unknown constant acceleration.
* **Position dependence.** The law is a fixed, unknown function a = G(z) with −2 ≤ G ≤ −1 and Lipschitz constant at most K = 5 whenever |z−z*| ≤ 0.00025. It can be nonlinear. The prescribed interval contains the full early path since, up to a possible first exit, with M = 2+A,

      |z−z*| ≤ r + h/4 + 0.014 U + M × 0.014²/2 < 0.00025.

  Both the original circular force −z/(1/4+z²)^(3/2) and the linear restoring acceleration −(8/(3√3)) z/z* satisfy these bounds. Arbitrary mixtures and many other functions are possible. No derivative measurements are supplied.

Neither description requires the observer to know a trajectory, a force parameter or the functional form. They are distinct classes. If even the class is unknown, allow their union.

## 3. One scalar removes the unknown level

Set n(t) = √(1+t²/4). Take the reading

    m = [z(t) − (t/2) v(t)] / n(t) + measurement error.

Compare m with z*/n(t). A positive difference predicts the positive class. The identity behind the choice is

    z(t) − (t/2)v(t) = z(0) + (t/2)v(0) + ∫₀ᵗ (t/2−u)[a(u)+w(u)] du.

The time kernel integrates to zero. This removes **every constant background acceleration**, however different the models' starting accelerations are. The initial velocity costs at most Ut/2 and the disturbance costs at most At²/4. Write

    H(t) = h − D − ε n(t) − Ut/2 − At²/4.

The remaining background term equals −∫₀ᵗ u(t−u) a′(u) du / 2 by integration by parts. The derivative exists almost everywhere and the bounds imply absolute continuity. Thus the signed clearance before normalisation is bounded below as follows.

| Background | Guaranteed signed clearance times n(t) |
|---|---|
| Unknown constant | H(t) |
| Rate bound J | H(t) − Jt³/12 |
| Position dependence K | H(t) − K(Ut³/12 + Mt⁴/24) |

For the last line use the speed bound U + M u, hence the rate bound K(U+M u) along the path. Every strictly positive value guarantees the correct decision. For the union use the smaller of the last two. These are predictions made before any measurements. Each expression decreases through a unique zero on the early interval.

This accounts for a difference in the powers of time. An arbitrary bounded disturbance has a quadratic cost. A background with bounded rate of change contributes a cubic cost. For a position law there is a cubic term from initial speed and a quartic term from acceleration. The quartic term dominates the latter cost when Ut³ is small compared with Mt⁴. These are costs in a decision inequality, not universal power laws for a deadline.

## 4. Why no other reading can wait longer under the rate bound

Let τ solve H(τ) − Jτ³/12 = 0. This is exactly the supremum of useful times, for each J in the stated interval. We construct a single pair of experiments that defeats every time from τ through T, even allowing the stronger observations in section 1.

Use positive label 192 at centre z*−D and negative label 64 at centre z*+D. In the two experiments the target paths are m₀ ± y, where m₀ begins at (z*,0), and

    y(0) = h−D,       y′(0) = −U,       m₀″ = −f,       f = 8/(3√3).

Put b = U/τ − ε/(2 n(τ)). Use two different background laws, fixed before each flight. Through τ the background accelerations are

    a±(u) = −f ± [b + J(u−τ/2)].

Continue each at its value at τ. Choose disturbances ±A sign(u−τ/2) through contact. Then

    y″ = b + J(u−τ/2) + A sign(u−τ/2),
    y′(τ) = −U + bτ = −ε τ/(2n(τ)),
    y(τ) − (τ/2)y′(τ) = h−D − Uτ/2 − Aτ²/4 − Jτ³/12 = ε n(τ).

Consequently the half difference in state at τ is exactly ε (1,−τ/2)/n(τ). The two full-state error balls touch. A measured midpoint is compatible with opposite answers, in every direction. For ε = 0 the two states coincide.

For the permitted d,k,J one has 0.00757 < τ < 0.01251 and

    0 < b−Jτ/2 ≤ b+Jτ/2 < B = 0.001525 < A.

The upper bound follows by maximising the convex function U/τ + 0.04 τ/2 at the ends of this interval. These and the other constants are checked by [bounds.py](bounds.py). The half velocity starts negative, falls during the first half and rises during the second to a nonpositive value. Thus 0 ≤ y ≤ h throughout.

### A continuation that stays indistinguishable

Write y₀ = ε/n(τ), P = 5 and c = Pτ/2. For x = (u−τ)/P between 0 and 1 put

    y(u) = y₀ (1−x)² [1+(2−c)x].

It has the required initial value and derivative, reaches zero with zero derivative, and thereafter stays zero. We have c < 1, y nonincreasing and |y″| ≤ 6y₀/P². On the first half y ≥ y₀/4 > 6y₀/P² if y₀ > 0. On the second half y″ ≥ 0. It follows that

    (y² + y′²)′ = 2 y′(y+y″) ≤ 0.

The full half distance never exceeds ε again. For y₀ = 0 simply take y = 0. Keep m₀″ = −f. The necessary disturbances are ±[y″−(b+Jτ/2)], within the bound since B+6h/P² < A. The two target paths coincide exactly before T. Each separate reference may follow the common background −f by taking the opposite of the small model offset as its disturbance. Hence its entire observed history can agree. The construction proves the upper bound for all later times without any assumption that information decreases monotonically for other pairs.

The constant acceleration used to continue the two paths is one admissible mathematical example. If desired both backgrounds can switch to the same field after the early interval once the paths have merged. The physical assumption of a fixed restoring force is addressed separately below.

## 5. Fixed, autonomous restoring forces

The previous obstruction uses explicitly time-dependent backgrounds when J > 0. We next require each experiment to use one fixed law depending on height alone. Let t₋ be the zero of the last row of the table in section 3. A second time t₊ is the unique early root of

    h − D − ε n(t) − U t/2 − (A−K h)t²/4 − K g t⁴/24 = 0,
    g = 1.9984,       K = 5.

**Claim.** The deadline for this family lies between t₋ and t₊. At t₊ and every later time there are incompatible answers that admit the same observations.

For the upper bound set τ = t₊ and use the same starts and b as above. For any scalar x let clip(x,L) clamp x to [−L,L]. Define the following fixed functions of height,

    S(z) = clip(z/0.30,1),            G₀(z) = −g S(z),
    Q(z) = clip(b + K(z* − |z| − g τ²/6), B),
    G±(z) = G₀(z) ± S(z) Q(z).

These functions are odd, globally Lipschitz and restoring. In the required neighbourhood S = 1. The bounds on g and B keep the accelerations in [−2,−1] there, and each law has local Lipschitz constant at most K.

Let the mean m₀ follow G₀ from (z*,0). Up to τ it is z*−g u²/2. Choose the relative trajectory

    y″ = b + K g (u²/2−τ²/6) + (A−K h) sign(u−τ/2).

The quadratic term has zero integral over the interval and contributes −K g τ⁴/24 to the projected gap. Thus the final half difference at τ is again exactly ε (1,−τ/2)/n(τ).

For this root 0.00757 < τ < 0.01193. Over that range

    b − K g τ²/6 − K h > 0,        b + K g τ²/3 + K h < B.

For the second inequality, bound b by U/τ and check the two endpoints by convexity. Since B < A−K h, the relative acceleration is negative on the first half and positive on the second. Therefore 0 ≤ y ≤ h. The two targets stay on the upper plateau of S, and Q never clips along the constructed early motions. Substitution gives

    G±(m₀ ± y) = −g − K y ± [b + K g(u²/2−τ²/6)].

The required disturbances K y ± (A−K h) sign(u−τ/2) have magnitude at most A.

Use the continuation of section 4 with m₀ still following G₀. Now G₀ is globally Lipschitz with constant below 7 and each G± is within B of G₀. The required disturbances are at most B+7h+6h/P² < A. The targets can coincide for the rest of the observation period while both fixed laws remain in force. A separate reference can always follow G₀ with disturbance bounded by B. This proves the claim. Only the upper examples need these particular clipped functions. The positive guarantee covers the entire local class.

## 6. Consequences for model uncertainty

With k = 1/4 the following times are rounded outwards. The lower times are safe. The upper times already permit ambiguity.

| Centre error D/h | Rate-limited deadline, approximate | Position law, safe through | Position law, impossible from |
|---:|---:|---:|---:|
| 0 | 0.01001580164 | 0.00995647 | 0.00995828 |
| 0.05 | 0.00956106938 | 0.00951939 | 0.00952106 |
| 0.10 | 0.00909085016 | 0.00906464 | 0.00906618 |
| 0.125 | 0.00884946709 | 0.00883016 | 0.00883162 |
| 0.25 | 0.00757067206 | 0.00757714 | 0.00757825 |

The union of the two families has a sufficient time up to the smaller lower bound and an obstruction at the smaller upper bound. When D = h/4, the rate-limited root occurs before the position bound, so it is the **exact** deadline for the union. At D = 0 or 0.05 h the two position bounds instead control the bracket. An observed model identity could change the relevant range.

## 7. When the question itself is ambiguous

If the uncertainty about the centre is allowed to grow, more information about the target need not repair it. With D ≥ h take the two upper boundary labels with the same velocity U and offsets +h and −h. Take their centres to be z*−h and z*+h. They now have identical initial states. Give them the same force and disturbance. Their complete target trajectories coincide despite opposite labels. Any number of exact target observations is insufficient in this case.

Even when D < h, if D+ε ≥ h at the stated precision, the same two labels with centres z*∓D begin with half separation at most ε and zero relative velocity. The cubic continuation in section 4 with c = 0 can begin immediately under a common constant background. The half distance never increases and they merge before T. No single such noisy reading can guarantee the answer. This explains why the [centre calibration](calibration.md) is a separate source of information.
