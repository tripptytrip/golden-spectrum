# What can we predict before measuring the gaps?

[Study 240](README.md) · 30 December 2026 · Derivation before scoring new profiles

Call the central prime p. Write g for the **positive** distance to a neighbour. In one experiment the neighbour is p−g. In the other it is p+g. All primes in the scoring ranges exceed 31.

For an odd prime q up to 31, a central prime in our ranges cannot have residue 0 modulo q. A preceding prime excludes p ≡ g mod q. A following prime excludes p ≡ −g mod q. In particular, among primes satisfying p ≡ 1 mod q,

* g ≡ +1 mod q cannot occur on the incoming side.
* g ≡ −1 mod q cannot occur on the outgoing side.

For q = 7 this excludes **8 before** and **6 after**. This exact exclusion says nothing by itself about how often a ring will occur. The exclusion applies only to primes with p ≡ 1 mod q.

## Two comparisons survive the earlier filters

Size 3 eligibility requires p ≡ 1 mod 18 and p ≡ ±1 mod 5. Therefore p + 8 would be divisible by 3. Only gap 6 of our two examples has both sides available. For size 5, p ≡ 1 mod 10, so p − 6 would be divisible by 5. Only gap 8 has both sides. Avoid comparing with an empty category. Among even gaps up to 30, common support after the fixed filters requires a multiple of six for size 3 and g ≢ ±1 mod 5 for size 5. The two sides can still have different compositions modulo 360.

The two primary signed predictions are therefore **a deficit for 3 at 6** and **an excess for 5 at 8** in the incoming-minus-outgoing comparison, after removing the early base rate at each residue. These claims concern the filtered candidates with that gap. They are statistical predictions.

## Turning an exclusion into a numerical prediction

Take the old ridge logistic fit using the residue and eleven indicators, withholding the gap. For each of the eight supplied primes q (7, 11, 13, 17, 19, 23, 29 and 31), toggle the indicator for q dividing p−1 while retaining all other inputs. Average the change in estimated ring probability over the early candidates. Write this contrast as a(q), on minus off. The negative fitted effects in GS38 suggest that excluding the q class raises the ring rate.

If the residues allowed by **both prime endpoints** are given equal weight and g is nonzero modulo q, the predicted probability of residue 1 is 1/(q−2) when permitted and zero when excluded. If q divides g both sides have the same permitted residues. This gives the first forecast for the signed gap contrast

    sum over q of a(q) × (1[g ≡ −1 mod q] − 1[g ≡ +1 mod q]) / (q−2).

In particular, gap 6 gives a(7)/5 and gap 8 gives −a(7)/5. Other gaps can have competing contributions. At gap 12, an incoming gap excludes p ≡ 1 mod 11 and an outgoing gap excludes p ≡ 1 mod 13. This approximation ignores higher interactions and the requirement that no other prime occurs in between. The simple sum is a forecast, not a density theorem.

The **composition forecast** instead uses the observed input distribution in the new range. For each side take the mean difference between the old full and residue-only probabilities, then subtract outgoing from incoming. Ring labels from the new range enter only the eventual score. This method can use the actual mix of allowed residues, the three extra prime powers and the changing frequency of gaps. It is a stricter test to predict a contrast without seeing that mix.

Observed contrast uses the same calculation with the actual binary label in place of the full probability. Pool counts across windows before computing means. Compare the two forecasts to zero and their own sign reversals with equal weight per supported ring-gap pair. Reuse of primes between bins and sides matters. We give dispersion across the four windows and a descriptive standard error pairing the two sides for the same central prime. Consecutive gaps can remain dependent. Neither measure gives a probability law for all primes.
