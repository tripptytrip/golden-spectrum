"""The fourth-power layer of a prime's rule, read from how p is written as x^2 - 5y^2 (tests R1-R3 of
predictions-quartic.md).

base(p): the pair (x, y) with x^2 - 5y^2 = p and x > 0 (so x + y*sqrt(5) is positive in both embeddings).
The matching square root of 5 modulo p is s = -x/y.
R1  for each generator g_i = x_i + y_i*sqrt(5): is g_i a square modulo p?  Claimed equal to
        [ (x*y_i - y*x_i) * y_i is a square modulo q_i ]  times  (-1)^(a0*y_i + b0_i*y + y*y_i),
    with a0 = (x - y - 1)/2 and b0_i = (x_i - y_i - 1)/2 (quadratic reciprocity in Q(sqrt 5); the sign is the
    symbol at 2).
R2  weights modulo 4 of the fourth-power layer from R1's right-hand side and the fourth-power symbol of the
    norm of g_i; every yes-source must satisfy sum of weights over its switches = target modulo 4.
R3  primes with an empty non-square pattern: the switches of weight 2 are the parity relation actually seen.
Run: python quartic.py r1 | r23"""
import sys
import math
import cypari2
import rebuild as R
import look_parity as L
pari = cypari2.Pari(); B = math.prod(R.Q); NORM = [x * x - 5 * y * y for x, y in R.G]
isprime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1)); say = lambda v: "held" if v else "FAILED"
leg = lambda a, p: 1 if pow(a % p, (p - 1) // 2, p) == 1 else -1


def base(p):
    x, y = (int(v) for v in pari(f"qfbsolve(Qfb(1,0,-5),{p})"))
    if x < 0: x, y = -x, -y
    assert x * x - 5 * y * y == p and x > 0 and (x - y) % 2 == 1
    return x, y


def square_symbols_from_base(p, x, y):
    """the right-hand side of R1 for the ten generators: +1 or -1"""
    a0 = ((x - y - 1) // 2) % 2; out = []
    for (xi, yi), q in zip(R.G, R.Q):
        b0 = ((xi - yi - 1) // 2) % 2
        out.append(leg((x * yi - y * xi) * yi, q) * (-1) ** ((a0 * yi + b0 * y + y * yi) % 2))
    return out


if __name__ == "__main__" and sys.argv[1] == "r1":
    primes = [p for p in range(30001, 200001) if isprime(p) and p % 5 in (1, 4)]; agree = [0] * 10; tot = 0; per_class = {}
    for p in primes:
        x, y = base(p); s = (-x * pow(y, -1, p)) % p; assert (s * s - 5) % p == 0
        lhs = [leg(xi + yi * s, p) for xi, yi in R.G]; rhs = square_symbols_from_base(p, x, y); tot += 1
        for i in range(10): agree[i] += lhs[i] == rhs[i]
        key = (x % 4, y % 4); c = per_class.setdefault(key, [0, 0]); c[0] += 10; c[1] += sum(a == b for a, b in zip(lhs, rhs))
    print(f"R1 on {tot} primes +-1 mod 5 between 30,000 and 200,000; agreements per generator (factor: count):")
    print("   " + ", ".join(f"{q}: {a}" for q, a in zip(R.Q, agree)))
    print(f"R1 the generator's square symbol equals the base formula for every prime and generator: {sum(agree)} of {10 * tot}: {say(sum(agree) == 10 * tot)}")
    print("   by (x mod 4, y mod 4): " + ", ".join(f"{k}: {v[1]} of {v[0]}" for k, v in sorted(per_class.items())))

if __name__ == "__main__" and sys.argv[1] == "r23":
    cand = [p for p in range(30001, 450001) if isprime(p) and p % 16 == 1 and p % 5 in (1, 4)]; n_layer = n_yes = ok = n_never_pred = never_ok = 0; exc = []; r3 = []
    for n, p in enumerate(cand):
        x, y = base(p); s = (-x * pow(y, -1, p)) % p; e = (1 + s) * pow(2, -1, p) % p
        if pow(e, (p - 1) // 4, p) != 1: continue                                    # phi must be a fourth power
        n_layer += 1; I = int(pari(f"lift(sqrt(Mod(-1,{p})))")); I = min(I, p - I); root = {1: 0, I: 1, p - 1: 2, p - I: 3}
        sq = square_symbols_from_base(p, x, y); w = []
        for i in range(10):
            v = (sq[i] % p) * pow(NORM[i] % p, -(p - 1) // 4 % (p - 1), p) % p; w.append(root[v])
        img = lambda g: (g[0] + g[1] * s) % p; b0 = pow(e, 3, p)
        for g in R.G: b0 = b0 * pow(img(g) * pow(img((g[0], -g[1])), -1, p) % p, 3, p) % p
        t = pow(b0, -(p - 1) // 8 % (p - 1), p); ans = R.answers(p, L.st); yes = [L.S[i]["mask"] for i, a in enumerate(ans) if a]
        if t not in root:
            n_never_pred += 1; never_ok += not yes; continue
        if not yes: continue
        n_yes += 1; c4 = root[t]; fine = all(sum(w[j] for j in range(9) if m >> j & 1) % 4 == c4 for m in yes); ok += fine
        if not fine: exc.append((p, c4, w, len(yes)))
        non9 = sum((1 << j) for j, q in enumerate(R.Q[:9]) if leg(p, q) == -1)
        if non9 == 0:
            masks = L.parity_masks(ans)[0]; pred = sum((1 << j) for j in range(9) if w[j] == 2); r3.append((p, format(pred, "09b")[::-1], [format(m, "09b")[::-1] for m in masks], pred in masks or pred == 0))
        if n % 200 == 199: print(f"   {n + 1} candidates done", flush=True)
    print(f"candidates 1 mod 16, +-1 mod 5, 30,000 to 450,000: {len(cand)}; with phi a fourth power: {n_layer}")
    print(f"R2 every yes-source satisfies the weight sum modulo 4: {ok} of {n_yes} primes with at least one yes: {say(ok == n_yes and n_yes > 0)}")
    print(f"   primes where the target is not a fourth root of unity (predicted never): {n_never_pred}; never in fact: {never_ok}")
    if exc: print("   exceptions:", exc[:6])
    print(f"R3 primes with an empty non-square pattern: {len(r3)}; switches of weight 2 form a parity relation actually seen: {sum(r[3] for r in r3)}: {say(all(r[3] for r in r3) and len(r3) > 0)}")
    for r in r3: print("   ", r)
