# Independent check of note 57, pages 3 to 5 and 10

Wren, 2026-12-22. Rowan asked for a separate check of the lift to a cyclotomic field and of independence
(pages 4 to 5 and 10). Done from `gs57/maximum.pdf` alone; none of the note's programs or data files were opened.
What would count as agreement was written and fingerprinted before the run (`predictions.md`).

**Outcome: 40 of 40 checked statements agree with the note, and my reading of the proof found no error.**

What this is and is not. Pages 4, 5 and 10 are a written proof. The numerical tests below cannot prove it. They
show that its statements hold wherever I could compute them, on catalogues and moduli chosen to include the
awkward cases (a factor dividing D, 5 dividing D, higher powers of 2 and 3), and a control shows the main test
does detect a relation when one is planted. The reading is by a second AI assistant, not by a referee.

## Numerical tests (`check.py`, outputs `check-reduce.txt` and `check-lemma.txt`)

| | Page | Statement | Tested on | Outcome |
|---|---|---|---|---|
| V1 | 3 | a source has a zero modulo p exactly when J = gcd(N, 6X) divides (3 + 2u)X + 3·Σ s_i Y_i; the primes 2, 5, the factors and inert primes reach nothing | every prime below 40,000, two five-factor catalogues, 48 sources each, answers from the recurrence itself | 4,203 of 4,203 primes for each catalogue (403,488 answers in all) |
| V2 | 1, 14 | the four printed primes give the printed rows and words; the power identities of page 14 hold and J = 18 | recurrence itself; identities in pairs modulo p | all as printed |
| V3 | 3 | under (3): m divides X, J = D, and test (2) is the prescribed congruence (1) | m = 1 to 14, every allowed c and b, every unit t | 5,880 cases, 282,240 source tests, no exception |
| V4 | 5 | the residue class of the table has every stated property | 640,000 primes of the class over five choices of catalogue and D | no exception |
| V5 | 4, 5 | Y_i is odd exactly when Nm(π_i) is a non-square modulo p | 1,080,000 sampled primes | no exception |
| V6 | 4, 5 | Lemma 1: no other restriction, every allowed vector equally likely | eight choices of catalogue and D (table below) | agrees in all eight |
| V7 | 10 | J with its power of 3 removed divides 2X; the coordinates modulo 9 and 27 are unrestricted and independent of the data away from 3 | every split prime below 40,000; sampled primes with 18 and 54 dividing p − 1 | 2,084 of 2,084 for each catalogue; uniform inside each of the 8 classes of (X modulo 2, parity pattern) |

V6 and V7 in detail. H is the set of allowed vectors. "Largest character value" is the largest |sum|²/n over all
non-trivial characters of H; a true relation among φ and the δ_i would give a value near n.

| Primes | Factors | D | n | size of H | largest character value (limit) | every vector occurs | chi-square, in standard deviations |
|---|---|---|---|---|---|---|---|
| class of page 5 | 269, 271, 281, 311, 331 | 6 | 120,000 | 1,458 | 7.5 (42.6) | yes | +1.77 |
| class of page 5 | same | 12 | 120,000 | 93,312 | 14.1 (50.9) | too many vectors to ask | |
| class of page 5 | same | 18 | 120,000 | 1,062,882 | 14.2 (55.8) | too many vectors to ask | |
| class of page 5 | 11, 19 | 66 (a factor divides D) | 120,000 | 71,874 | 11.8 (50.4) | too many vectors to ask | |
| class of page 5 | 11, 19 | 30 (5 divides D) | 160,000 | 6,750 | 8.8 (45.6) | yes | +0.24 |
| all split, D dividing p − 1 | 269, 271, 281, 311, 331 | 6 | 120,000 | 1,458 | 8.7 (42.6) | yes | +1.11 |
| all split, D dividing p − 1 | 11, 19 | 18 | 160,000 | 1,458 | 6.9 (42.6) | yes | −0.55 |
| all split, D dividing p − 1 | 11, 19 | 54 | 160,000 | 39,366 | 8.5 (49.2) | too many vectors to ask | |

Page 10, inside each class of (X modulo 2, parity pattern), factors 11 and 19, D = 18: the 729 vectors modulo 9
have chi-square deviations +0.86, −1.10, +0.12, −0.48, +0.71, −2.14, −0.77, +1.38 (about 20,000 primes per class).

**Control.** With a sixth coordinate φ²·δ_1 added, a planted relation, the same test gives a character value of
120,000 (the whole sample) and a chi-square 2,569 standard deviations out. The test sees relations.

## Reading of the proof, step by step

I followed each step of pages 3 to 5 and the second half of page 10 with pencil-and-paper care, re-deriving the
identities. This is a reading by a second AI assistant, not a referee's certificate. **I found no error.** The
steps I re-derived, with the places a reader might stop:

**Page 3, from a prime to one congruence.** A zero of U(ε^j z) means ε·z'² = −ε̄·z̄'² with z' = ε^j z. Since
ε·ε̄ = −1 this is ε^(4j+2)·(z/z̄)² = 1, as printed. The member ratios h_u / h̄_u are 1, −φ², φ⁴ (from 1 + √5 = 2φ and
3 + √5 = 2φ²). In exponents modulo 2N: (12j + 6)X + 6·Σ s_i Y_i + 4uX ≡ 0, and halving gives
6X·j ≡ −[(3 + 2u)X + 3·Σ s_i Y_i] modulo N, solvable in j exactly when J = gcd(N, 6X) divides the bracket. That is
(2).

**Page 3, back to primes.** m | 2c and m | 3b give m | 6(c − b), so m | X and D | 6X; with D | N and
gcd(n', 6X) = 1 this gives J = D. The difference between (2) and 6t times (1) is 6t(1 + u)(2c − 3b), which is 0
modulo 6m. Since t is a unit, D | 6t·(...) is the same as m | (...). Correct.

**Page 4, Lemma 1.** Each step holds for every even D, including when 5 or a factor divides D:
- E/Q is Galois because the conjugates −1/φ and 1/δ_i have their D-th roots in E once μ_2D is in F.
- If α = φ^b·Π δ_i^(e_i) is a D-th power x^D in F, the positive real root r of |α| is x times a 2D-th root of
  unity, so it is in F. F is abelian over Q, so every conjugate of r over K is real, hence ±r, and r² is in K.
- (r²)^(D/2) = |α| and the valuation of δ_i at (π_i) is 1, so D/2 divides every e_i. Dividing out leaves a positive
  unit whose (D/2)-th power is φ^b, and φ generates the positive units (the trace argument is right: no integer
  lies strictly between 2 and √5, or between 0 and 1), so D/2 divides b.
- β = φ^(2b/D)·Π δ_i^(2e_i/D) differs from x² by an element of μ_(D/2), which is a square in F. Each δ_i is the
  square of π_i/√Nm(π_i), which is in F. So φ^(2b/D) is a square in F. If 2b/D were odd, φ itself would be a
  square in F; its real square root would have a real conjugate whose square is −1/φ < 0. So D divides b.
- Conversely D | b and (D/2) | e_i make α a D-th power in F. The annihilator of those characters is the set of
  vectors with every Y even: H = (Z/D) × (2Z/D)^d, of index 2^d.

**Page 5.** The lifts of a fixed σ form a coset of Gal(E/F), and the exponent is additive because σ fixes μ_D, so
the vectors form one translate of H, each once. The Frobenius multiplier on γ^(1/D) is γ^((p−1)/D), so the vector
is (X, Y) modulo D up to the unit relating the two roots of unity. The parity of Y_i is whether σ fixes
π_i/√Nm(π_i), that is, whether Nm(π_i) is a square modulo p. In the table: the residue at 2 gives
v_2(p − 1) = v_2(D) + 1, so v_2(N) = v_2(D); at odd r | D it gives v_r(p − 1) = v_r(D); at 5 and the factors not
dividing D the residue 4 is a square and makes r not divide p − 1. Hence D | N, gcd(N/D, L) = 1, p is 1 modulo 4
and a square modulo every factor, and by reciprocity every ±q_i is a square modulo p. L contains 2^(v_2(D)+2) and
r^(v_r(D)+1), so μ_2D is in Q(μ_L); the square roots are there by Gauss sums. The vector of (3) has even Y, so
it lies in H, and the bound 1/(Φ(L)·D·(D/2)^d) follows.

**Page 10, the part at 3.** J | 6X, so J with its power of 3 removed divides 2X, and modulo that number the term
2uX drops out: the tests away from 3 do not see the member. By the Chinese remainder theorem
H = (Z/D) × (2Z/D)^d splits into its 3-part, which is all of (Z/3^(k+1))^(d+1), and its part away from 3, which
carries the whole parity restriction. So the coordinates modulo 3^(k+1) are uniform and independent of the rest.
The events used on page 11 (the valuation of X at 3, and the class of each Y_i) are unchanged by scaling with a
unit and by exchanging the two roots when 3^(k+1) | N, so counting group elements is legitimate.

Remarks (none is an error):
1. Lemma 1 is stated for an automorphism over F, and page 5 uses it for a σ that is not the identity on F (the
   residue class of the table is not 1 modulo L). The step from one to the other, "the lifts form one translate",
   is one sentence. It is correct, but it is the step everything on page 5 hangs on and could be a line longer.
2. On page 5 "the vector equals (X, Y) modulo D up to a common unit" also needs the choice of square root of 5.
   The next paragraph covers it. For primes with D | p − 1 but D not dividing N the exchange shifts X by D/2 and
   is not a negation; the note only uses the exchange under (3), where D | N, so nothing is affected.
3. I did not check pages 6 to 9, the analytic step on page 7, or page 11 onwards, except the four printed primes.

## Limits

- The uniformity tests are statistical, on 120,000 to 160,000 primes for each choice. They would show an exact
  relation at once, as the control shows. They cannot exclude a restriction that appears only for some D or some
  catalogue I did not sample.
- Where H is larger than the sample (four rows above) only the character test applies; "every vector occurs" was
  not asked.
- Sampled primes above 2^64 were accepted on the Baillie-PSW test (no composite is known to pass it).
- The vector (X, Y) was read against a random primitive D-th root of unity and a random square root of 5, so
  the tests are of statements that do not depend on those choices, which is what the note uses.
- V1 covers primes below 40,000 and two catalogues of five factors. V2 covers the four printed primes only.
- Not checked: pages 6 to 9, the analytic step on page 7 and its dependence on the zero theorem cited there,
  the distribution theorem on page 11, the scan on page 12, and the Lean files.
