# Why three members? Two, three and five compared. Predictions

Wren, 2026-12-23. Written before `members.py` was run.

**What I told Michael (in chat, before any working).** Three may be the smallest number of members that works at
all: a switch is a sign, +1 and −1 are the same number modulo 2, so with two members the chosen member could not
depend on the switch settings. Five members would work and carry more per answer.

**What the working says (done after that claim, before any run).** Build the catalogue with L members: start
z = P^L · φ^u for member u (P the product of the factors, conjugated where a switch is off), terms
Tr(ε^(2j+1) · z²) with ε = φ^L, so the sequence obeys v(j+2) = c·v(j+1) − v(j) with c = 7, 18, 123 for
L = 2, 3, 5. Writing φ = g^X and each factor's ratio as g^(Y_i) modulo p, and X = L^k · χ:

- for odd L, a prime that reaches one member in every group picks u = w·s modulo L, with
  w_i = −(2χ)⁻¹ · (Y_i / L^(k−1)); at k = 0 the word is zero. For L = 3 this is the formula already tested.
- for L = 2 the same working does **not** make the member blind to the switches. At the first layer (k = 0, φ a
  non-square) it is blind. At deeper layers (k ≥ 1, φ a square) the member is c + Σ w_i·x_i modulo 2, where x_i is 1
  when switch i is off and w_i = (Y_i / 2^(k−1)) modulo 2. The argument "+1 and −1 agree modulo 2" fails because
  the member is read from the signed sum modulo 4, where they differ.

So my chat claim and my working disagree about two members. I register the working.

**The test.** Five factors (the first line of `gs59/data/primes5.txt`), all 16 groups, every split prime below
80,000, answers from the recurrence itself, for L = 2, 3 and 5. A "covering" prime reaches exactly one member in
every group.

| | Prediction | If it fails |
|---|---|---|
| M3 | Control, three members: the general code reproduces the known behaviour. Every covering prime's answers are w·s modulo 3 and the word equals the one from `gs59-bridge`. | the general code is wrong; nothing else can be read |
| M2a | Two members: there are covering primes whose chosen member **changes with the switches**. | my chat claim was right and my working wrong |
| M2b | Two members: every covering prime with φ a non-square picks the same member in all 16 groups; every covering prime whose member changes has φ a square. | the layer picture is wrong for two members |
| M2c | Two members: for every covering prime the answers are c + Σ w_i·x_i modulo 2, and w equals the word computed from the prime alone. | the two-member formula is wrong |
| M5a | Five members: there are covering primes whose member changes with the switches, and their answers are w·s modulo 5. | five members do not behave like three |
| M5b | Five members: the word from the prime alone, −(2χ)⁻¹·(Y_i / 5^(k−1)), equals the word read off the recurrence, for every covering prime. | the general formula is wrong |

If M2a holds, the statement "three is the smallest number of members that works" is false and I will say so.
