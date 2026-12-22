"""The cube layer, first part: which member can say yes (tests C1, C2 of predictions-cubes.md).
C1  p = 1 mod 3, +-1 mod 5, phi NOT a cube mod p: every yes-source has member 0.
C2  p = 1 mod 9, +-1 mod 5, phi a cube mod p: with W a cube root of unity mod p, E the index of phi^((p-1)/9),
    k_i the index of gamma_i^((p-1)/3) and K0 the index of (gamma_1...gamma_10)^((p-1)/3), every yes-source with
    switches S and member u satisfies  2*E*u + K0 + sum of k_i over S = 0 modulo 3.
Answers come from my sequence computation, not from the formula.   Run: python cubes.py"""
import cypari2
import rebuild as R
import look_parity as L
import criterion as C
pari = cypari2.Pari(); isprime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1)); say = lambda v: "held" if v else "FAILED"
n1 = ok1 = 0; ex1 = []
for p in [p for p in range(30001, 90001) if isprime(p) and p % 3 == 1 and p % 5 in (1, 4)]:
    s, e, gam = C.setup(p)
    if pow(e, (p - 1) // 3, p) == 1: continue
    ans = R.answers(p, L.st); yes = [L.S[i]["unit"] for i, a in enumerate(ans) if a]
    if not yes: continue
    n1 += 1; fine = all(u == 0 for u in yes); ok1 += fine
    if not fine: ex1.append((p, sorted(set(yes))))
print(f"C1 phi not a cube: every yes-source has member 0: {ok1} of {n1} primes with a yes (30,000 to 90,000): {say(ok1 == n1 and n1 > 0)}  {ex1[:6]}", flush=True)
n2 = ok2 = sel = dial = 0; ex2 = []
for p in [p for p in range(30001, 300001) if isprime(p) and p % 9 == 1 and p % 5 in (1, 4)]:
    s, e, gam = C.setup(p)
    if pow(e, (p - 1) // 3, p) != 1: continue
    W = int(pari(f"lift(znprimroot({p})^(({p}-1)/3))")); idx = {1: 0, W: 1, W * W % p: 2}
    E = idx[pow(e, (p - 1) // 9, p)]; k = [idx[pow(g, (p - 1) // 3, p)] for g in gam]; K0 = sum(k) % 3
    ans = R.answers(p, L.st); yes = [(L.S[i]["mask"], L.S[i]["unit"]) for i, a in enumerate(ans) if a]
    if not yes: continue
    n2 += 1; fine = all((2 * E * u + K0 + sum(k[j] for j in range(9) if m >> j & 1)) % 3 == 0 for m, u in yes); ok2 += fine; sel += E != 0; dial += E == 0
    if not fine: ex2.append((p, E, K0, k))
print(f"C2 phi a cube: every yes-source satisfies the relation modulo 3: {ok2} of {n2} primes with a yes (30,000 to 300,000): {say(ok2 == n2 and n2 > 0)}  {ex2[:4]}")
print(f"   of these, phi not a ninth power (the relation picks the member): {sel}; phi a ninth power (a dial of three on the switches): {dial}")
