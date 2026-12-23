# Testing linear solvers with four known outputs

**GS62 technical supplement · 23 December 2026** · [Original paper, pages 4–5](https://github.com/tripptytrip/golden-spectrum/blob/v0.7.0/gs62/through.pdf#page=4) · [Quick check](verify.py) · [Numerical results](checks.txt)

Change only four columns of a 400 × 400 binary matrix and keep the right-hand side fixed. Four exact solution entries divide by three at each step through 834 systems. This gives a controlled check of solver accuracy, precision changes and fallback behaviour. It runs without the original prime observations.

## Try it

From this directory, run the following with Python 3.10 or newer and assertions enabled. The first two commands use the standard library. The demo needs NumPy.

~~~sh
python3 verify.py
python3 probe.py 800 case-800
python3 demo.py 833 810 800
~~~

The exporter writes A.mtx and b.mtx in [Matrix Market array format](https://math.nist.gov/MatrixMarket/formats.html) and four exact fractions to last-four.txt. Use a fresh directory for each case. Solve Ax = b. Compare solution positions 397–400 (counting from one) to those fractions. The 834 choices of depth are 0 through 833. For depths 0–183 some answer magnitudes exceed the finite range of binary64. Use 780–833 to see sensitivity without that range issue.

## Why the exact answers are known

Let F be the binary matrix from GS62. Here A is its transpose. The 396 common rows of F start with the block B and end in three columns formed from B. The supplied vector k satisfies Bk = 0. The first 396 columns of B are independent modulo two, hence also over the rationals.

Use zero-based indices in this proof. Let the last four rows of F begin with Y. Subtract the three column combinations of [page 4](https://github.com/tripptytrip/golden-spectrum/blob/v0.7.0/gs62/through.pdf#page=4) from the last three columns. This leaves zero above a 4 × 3 matrix Z. Its four signed minors are ±(1, 2, 4, 8) with a common sign. Write w = (1, 2, 4, 8) as a column. The digit equation says **wᵀ Yk = 3ᵉ**. This is nonzero, so the last four columns after reduction to (Yk, Z) are independent. Thus F is invertible.

Solve Fᵀ x = b with a single 1 at index j = 7. The same three subtractions leave those last three right-hand sides zero because j avoids the special positions 104, 377, 305 and 396. If t denotes the last four unknowns, then Zᵀ t = 0, so t is a multiple of w. Multiplying the original first 397 equations by the coordinates of k and summing gives tᵀ Yk = kⱼ. Therefore

**t = (kⱼ / 3ᵉ) × (1, 2, 4, 8).**

The chosen kⱼ is coprime to three. All four reduced denominators are exactly 3ᵉ. Other j among 0–395 outside the three named positions also give the formula, possibly with cancellation. This is a statement about solution entries. Solver difficulty need not vary monotonically.

[verify.py](verify.py) checks the identities with integers. [exact.py](exact.py) solved every system over the rationals with [FLINT](https://flintlib.org/doc/fmpz_mat/linear-algebra.html), multiplied back using integers and checked all 3,336 predicted coordinates. [The record](exact.csv) includes a digest of each full solution scaled by 3ᵉ. Each digest covers 400 decimal integers, one per line including the final newline.

## What happened on one CPU

The first comparisons are exploratory. We concentrated on the 54 depths from 780 to 833 after seeing examples of the change in accuracy. The target here is relative error in solution entry 397. One part per million means an error at most 0.000001. This tolerance is illustrative. The numbers describe this collection and these builds.

| Input and method | Within 1 ppm out of 54 | Error over 1% | Opposite sign |
|---|---:|---:|---:|
| [NumPy 2.5.5](residual.csv) | 20 | 25 | 9 |
| [NumPy 1.26.4 with a different BLAS](comparison.csv) | 21 | 26 | 8 |
| [Matched controls, NumPy 2.5.5](paired.csv) | 54 | 0 | 0 |

The [paired control](paired.py) takes a common random permutation of 392 positions within the final four columns of A. It preserves their bit counts and all pairwise overlaps, as well as the 396 fixed columns, the seven special positions and the position of the unit input. Each depth has one control. Each control has its own answer, checked by a rational solve. The two NumPy installations differ in more than version.

At depth 800 the reference entry was approximately −1.38522 × 10¹³. NumPy 2.5.5 returned +1.11172 × 10¹³. The normwise scaled residual was just 4.46 × 10⁻¹⁷. [residual.py](residual.py) uses exact integer arithmetic on the returned floats to evaluate the ratio ‖Ax − b‖∞ / (‖A‖∞ ‖x‖∞ + ‖b‖∞). The other build returned the correct sign with 67.5% relative error. These results are consistent with severe ill-conditioning. A small backward error can accompany a large forward error. See [Higham on testing stability and accuracy](https://nhigham.com/wp-content/uploads/2023/10/high97t.pdf).

[The larger sweep](solves.csv) also includes LAPACK SGESV, DGESV and [DGESVX](https://www.netlib.org/lapack/explore-html/d5/dbe/group__gesvx_ga82173a93234afc15d70b64233b3e5bc8.html). DGESVX returned a condition warning at depth 800. [NumPy solve](https://numpy.org/doc/stable/reference/generated/numpy.linalg.solve.html) uses the GESV family.

On a repeat run the solver outputs, errors and warning codes matched. Of 834 DGESVX reciprocal condition estimates, 293 changed in their last digits. The largest relative change was below 6 × 10⁻¹⁶.

## A mixed-precision check

[LAPACK DSGESV](https://www.netlib.org/lapack/explore-html/d8/dc6/group__gesv__mixed_ga2dd852850de165b9150bb7ee4f4ca3e9.html) tries single-precision factorisation and iterative refinement. On the 54 targets it switched to a double-precision factorisation 39 times. All 54 controls finished in two refinement steps. See the [paired run](mixed.csv).

We then [recorded a rule](plan.md) before a sensitivity test on four variants of each target. Use the ordinary result unless ITER is negative, INFO is nonzero or an entry is nonfinite. On any of these signals, use an exact rational solve. Each variant changes the unit input and permutes equations and variables. The tracked unknown is mapped back to its original position. The 216 variants share the same 54 underlying matrices.

| Outcome on the [216 variants](variants.csv) | Count |
|---|---:|
| Standard routine returned an answer outside 1 ppm | 134 |
| Standard routine failed to return a solution | 2 |
| Accepted without an exact retry | 57 |
| Selected for exact solution | 159 |
| Outside 1 ppm after the rule | 0 |

**Correction after Wren’s review.** [Depth 819, trial 1](variants.csv) returned INFO 0 and ITER 27 with a nonfinite solution. In [the recording code](variants.py), a blank relative error with INFO 0 identifies this case. The explicit finiteness test sent it to an exact retry, so the reported counts stand. This is a separate issue from sensitivity to rounding. The [LAPACK 3.12.0 source](https://github.com/Reference-LAPACK/lapack/blob/v3.12.0/SRC/dsgesv.f#L328-L350) can pass the stopping test with a nonfinite value. The [development source](https://github.com/Reference-LAPACK/lapack/blob/master/SRC/dsgesv.f#L330-L347) checks finiteness and documents fallback with ITER −2.

For verification, every variant was also solved over the rationals and multiplied back. The retry counts describe which answers the rule would use. The largest accepted error without retry was 2.77 × 10⁻⁸. This is a test of decision logic, with no throughput claim or guarantee on other systems. The plan is a local record without an independent timestamp.

## Two checks on the original sign matrices

[Sensing model](sensing.py) · [Results](sensing.csv). For a 401 × 401 sign matrix M and measurements Mx plus independent zero-mean unit-variance noise, the root mean squared Euclidean reconstruction error under direct inversion is the Frobenius norm of the inverse. The ideal orthogonal lower bound is 1. A separate measure treats the rows as binary labels, allowing reversal. Minimum folded distance d guarantees nearest-label correction of up to floor((d − 1)/2) bit errors. This concerns sign labels only. The columns represent a different code.

| Design | Reconstruction error | Row distance | Column distance |
|---|---:|---:|---:|
| GS60, depth 831 | 1.871 | 1 | 4 |
| GS62, depth 833 | 1.468 | 165 | 100 |
| Cyclic reference | 1.416 | 199 | 199 |
| Bordered reference | 1.002 | 191 | 191 |

The cyclic reference uses the quadratic character of row minus column modulo 401, with a positive diagonal. The bordered reference starts with the Kronecker square of a Paley Hadamard matrix of order 20. Flatten that order-20 matrix for the new row and column and set the corner to −1. Both comparisons have the same dimensions and sign alphabet. Neither reference is required to realise a specified power of three. These are model calculations, with no hardware tests.

## Reproduce

* `bash replay.sh` checks hashes and identities and summarises saved results. Alongside the original folders it verifies that the packed inputs match GS60 and GS62. Hexadecimal rows use the low bit first.
* `bash replay.sh --full` adds all exact solves, the four numerical calls, paired controls, residuals and sensing comparison. Set PYTHON to a Python executable if needed. Results go to a temporary directory unless OUTPUT_DIR names a separate output directory. Only the exact results must match byte for byte.
* `bash replay.sh --lapack` adds [the mixed solver](mixed.py) and [the variants](variants.py). This optional Linux run needs the standard LP64 liblapack.so.3 Fortran ABI with 32-bit integers. Use the portable modes on other platforms.
* Recorded on Linux x86-64, Python 3.12.3, python-flint 0.9.0, NumPy 2.5.5 with OpenBLAS 0.3.34.237.2, SciPy 1.18.1 with OpenBLAS 0.3.31.dev and system LAPACK 3.12.0. One BLAS thread. For the second NumPy comparison use `python3 residual.py comparison-new.csv` in an environment with NumPy 1.26.4 and a system BLAS.

For prior work see [Higham’s test matrix collection](https://nhigham.com/wp-content/uploads/2023/10/high91m.pdf), [Graham and Sloane on binary matrices](https://mathweb.ucsd.edu/~ronspubs/84_03_anti_hadamard.pdf) and [Nishi and colleagues on generating ill-conditioned systems](https://www.tuhh.de/ti3/paper/rump/NiOgOiRu08.pdf). The feature under test here is the combination of a binary matrix, a common right-hand side, four changing columns and four exactly specified outputs. Priority and independent review remain open.
