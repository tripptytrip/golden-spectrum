# Matching the exact final state

[Three-body result](binary.md) · [Verification code](landing.py) · [Reproduce](reproduce.md)

The early measurement can be identical for two opposite initial labels. With zero subsequent disturbance the two targets in our example end roughly 0.00655 apart. To prove the loss survives an *exact* final observation we need a continuation making that distance **zero**.

This is a computer-assisted existence argument. Its analytic steps are given below. The numerical inequalities are checked with Arb real ball arithmetic. It requires review of both the argument and the code. It makes no assumption that a nonlinear solver has returned an exact root.

## 1. A rectangle of allowed controls

Keep the two phases 1.212 + ξ and 5.086 + ξ and e = 0.0214 from [the early construction](binary.md). Treat every ξ between −0.004 and 0.010 and every early reading time from 0.0094 to 0.011491. Only the two difficult starts and their specified early disturbances are needed. The centre report is the same in both worlds.

Use the increase in eccentric anomaly α = E−φ as the independent variable. Write s = 1−e cos(φ+α), so elapsed time is α−e[sin(φ+α)−sin φ]. At α = 2π both experiments have elapsed time 2π. With v still the **physical time derivative** of z, the equations in α are

    dz/dα = s v,      dv/dα = (1+η) F(s,z),
    F(s,z) = −s z (s²/4+z²)^(−3/2).

At α = 0.012 the elapsed time is at least 0.012(1−e) > 0.011491. Between the reading and this point set η = 0. Then divide [0.012, 2π] into twelve equal intervals of α. Let X = ξ−0.003. On each interval set

    η = q + a X + b p₁ + c p₂,       |X| ≤ 0.007,     |pᵢ| ≤ ρ = 0.00022.

The rows of [fit.csv](data/fit.csv), divided by 1,000, give q,a,b,c. The first twelve rows are for the positive world, the others for the negative world. All constants in the tables are used as exact decimals. The whole rectangle gives |η| < 0.00073. The functions can be written as functions of time since α increases strictly. Each world has its own disturbances and clock conversion. The same two parameters p specify both schedules.

For fixed ξ and early reading time, write G(p) for the difference of the two states at 2π, in positive-minus-negative order. We check

    |G₁(p)−p₁| < 0.000100,         |G₂(p)−p₂| < 0.000026.

Both bounds are below ρ. Hence p ↦ p−G(p) maps the closed square into itself. It is continuous by continuous dependence of these smooth flows on each of the twelve intervals. The Brouwer fixed-point theorem gives a fixed point. There G(p) = 0 exactly, which proves the required continuation for each of the early pairs. No continuity of the chosen root as a function of reading time or phase is needed.

## 2. The entry state and the central calculation

[fit.py](fit.py) chose the decimals by fitting an initial path, linearising its endpoint and varying the interval coefficients. That search can be discarded once the numbers are fixed. The proof uses the numbers only as a proposed centre and coefficients. It independently verifies their errors.

The two rows of [start.csv](data/start.csv) define the nominal states at α = 0.012. To bound the difference from the true starting states there, use the tube argument from [the early proof](binary.md) through time 0.012(1+e). For the sign σ let zᵢ = z*+0.95σh, vᵢ = −σU. Enclose the elapsed time u by multiplying 0.012 by the range of s on the initial segment. The height stays between the interval endpoints obtained from

    zᵢ + vᵢ [0,u] − 1.001 [0,u²].

On this tube bound the magnitude of the original physical acceleration by [m,M] ⊂ [1,2]. For the entry height use zᵢ+vᵢu−[m,M][0.999,1.001]u²/2. For velocity use vᵢ−[m,M]u with an extra symmetric error 0.001(M−m)u/2. The two nonzero corrections act on equal durations with opposite signs, so only the range of force magnitudes enters this last error. This bounds the entry differences by 2.82 × 10⁻⁷ in height and 2.23 × 10⁻⁵ in velocity.

Integrate the nominal system with X = p₁ = p₂ = 0 from the table states. Along with it integrate the two columns of its fundamental matrix Y and the three first derivatives L with respect to X,p₁,p₂ holding the table states fixed. Write

    A = [[0, s], [(1+q) F_z, 0]].
    Y′ = A Y,     Y(0.012) = I,     L′ = A L + C,     L(0.012) = 0.

The first column of C is (sₓ v, (1+q) F_s sₓ + a F), with sₓ = e sin(φ+α) at the nominal phase. The other two are (0,bF) and (0,cF). The derivative of the determinant of Y vanishes because the trace of A is zero. Thus det Y = 1 throughout, including at changes of control.

### Verification of the nominal integration

Each control interval uses 32 steps. For the twelve component system above, [landing.py](landing.py) first finds a box containing the entry enclosure plus [0,step] times the range of its right hand side strictly in its interior. The first-exit argument encloses the solution throughout that step. The code then generates Taylor coefficients recursively from the differential equations, taking the coefficient of degree k−1 on the right and dividing by k to obtain degree k. Degrees 0 to 17 use the left endpoint enclosure. Degree 18 uses the box and the full interval of angles to enclose the Lagrange remainder coefficient. Horner evaluation at the right endpoint and over the step supplies separate enclosures for the next step and for all intermediate points. At a switch the two one-sided equations are used on separate intervals.

## 3. Bounding the nonlinear change

Write the true two-dimensional state as

    nominal + L (X,p₁,p₂)ᵀ + Y w.

At entry w is the initial discrepancy. The linear terms cancel on differentiation, leaving w′ = Y⁻¹ r where r is the remainder after linearisation in both state and parameters. It is important to include changes in the force law, the correction and the orbit together.

Let Z,V bound the absolute height and velocity differences from nominal over a step. Put d = e × 0.007, d₂ = d × 0.007/2 and Cη = |a| × 0.007 + (|b|+|c|)ρ. Then |Δs| ≤ d and |Δs−sₓX| ≤ d₂. On the nominal enclosure enlarged by Z in height and d in s, take upper bounds on absolute partial derivatives of F. Taylor's inequality gives

    |r₁| ≤ |v| d₂ + d V,
    |r₂| ≤ (1+q)[ |F_s| d₂ + (|F_zz| Z² + 2 |F_zs| Z d + |F_ss| d²)/2 ]
             + Cη (|F_z| Z + |F_s| d).

Here v is the nominal velocity. The last term includes the product of the correction change with the force change. The code evaluates the elementary derivatives using D = s²/4+z²,

    F_z  = s(2z²−s²/4) D^(−5/2),
    F_s  = z(s²/2−z²) D^(−5/2),
    F_zz = sz(9s²/4−6z²) D^(−7/2),
    F_ss = zs(9z²/4−3s²/8) D^(−7/2),
    F_zs = [s²/2−3z²−5z²(s²/2−z²)/D] D^(−5/2).

For a proposed componentwise bound W on |w| throughout a step, compute (Z,V) from the absolute bounds on L times the parameter radii plus |Y| W. From the inequalities above form a bound R on |r|. With W₀ bounding |w| at entry, require

    W₀ + step × |Y⁻¹| R < W

componentwise. The inverse uses the exact determinant identity. This strict inequality excludes a first exit. The left side can then be used as the next entry bound. Trial enlargements until this inequality passes are just a way to find W. The inequality itself is checked at every step.

## 4. The final inequality

Subtract the nominal endpoints and the three response columns of the two worlds. Subtract the identity from the two control columns of the difference. Sum their absolute contributions over the parameter rectangle and add the final |Y| W bounds for the two systems. This encloses |G(p)−p| directly. Rounded upper bounds for the default verification are

| Contribution | Height | Velocity |
|---|---:|---:|
| Nominal gap | 2.1 × 10⁻¹⁵ | 5.4 × 10⁻¹⁶ |
| Phase | 0.000002463 | 0.000001072 |
| Control columns after subtracting the identity | 4.3 × 10⁻¹⁷ | 2.0 × 10⁻¹⁷ |
| Positive world error | 0.000046257 | 0.000012759 |
| Negative world error | 0.000050889 | 0.000012005 |
| Total from unrounded enclosures | **0.000099608** | **0.000025835** |

A second check with 48 steps per interval and order 16 gave bounds below 0.00009774 and 0.00002545. Either calculation suffices for the fixed-point test. A separate [numerical replay](binary_check.py) supplies individual continuations and their nonzero residuals at finite precision. The existence argument is what establishes exact equality.
