"""The registered test of predictions-best.md.   Run: python best.py"""
import os, sys, math, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "../gs59-bridge")); sys.path.insert(0, os.path.join(HERE, "../gs59-decoder"))
import bridge
import members as M
from decoder import reduce3
import cypari2
pari = cypari2.Pari()
say = lambda v: "held" if v else "FAILED"
LS = (2, 3, 4, 5, 6, 7); BOUND = 600000


def sieve(n):
    s = bytearray([1]) * (n + 1); s[0:2] = b"\0\0"
    for i in range(2, int(n ** .5) + 1):
        if s[i]: s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


def logs_full(p, PIS):
    """X and the Y_i modulo p - 1 against PARI's primitive root; None if p divides a norm"""
    s5 = int(pari(f"lift(sqrt(Mod(5,{p})))")); g = pari(f"znprimroot({p})"); phi = (1 + s5) * pow(2, -1, p) % p; out = [int(pari.znlog(pari.Mod(phi, p), g))]
    for t, r in PIS:
        num, den = (t + r * s5) % p, (t - r * s5) % p
        if num == 0 or den == 0: return None
        out.append(int(pari.znlog(pari.Mod(num * pow(den, -1, p) % p, p), g)))
    return out


def hits(p, X, sums, L):
    """boolean array (groups x members): does member u of the group have a term divisible by p, by the criterion"""
    N = (p - 1) // 2; G = math.gcd(N, 2 * L * X); u = np.arange(L, dtype=np.int64)[None, :]; base = (L + 2 * u) * X + L * sums[:, None]
    if L % 2: return base % G == 0
    if N % 2: return np.zeros((len(sums), L), dtype=bool)
    return (N // 2 - base) % G == 0


def rank_mod(rows, L):
    if not rows: return 0
    A = np.array(rows, dtype=np.int64) % L; rk = 0; A = A.copy(); r, c = A.shape
    for col in range(c):
        piv = next((i for i in range(rk, r) if A[i, col]), None)
        if piv is None: continue
        A[[rk, piv]] = A[[piv, rk]]; A[rk] = (A[rk] * pow(int(A[rk, col]), -1, L)) % L
        f = A[:, col].copy(); f[rk] = 0; A = (A - np.outer(f, A[rk])) % L; rk += 1
        if rk == r: break
    return rk


if __name__ == "__main__":
    Q9, _ = bridge.read("primes9.txt"); Q41, _ = bridge.read("primes41.txt"); cats = {"A": Q9, "B": Q41[:9], "C": [11, 19, 29, 31, 41, 59, 61, 71, 79]}
    primes = [p for p in sieve(BOUND) if p > 5 and p % 5 in (1, 4)]; print(f"split primes below {BOUND:,}: {len(primes):,}", flush=True)
    # V0
    PIS5 = [bridge.generator(q) for q in cats["A"][:5]]; groups5 = [[-1 if (x >> i) & 1 else 1 for i in range(4)] + [1] for x in range(16)]; S5 = np.array(groups5, dtype=np.int64); agree = tot = 0; bad = []
    for p in [p for p in primes if p < 15000 and p not in cats["A"]]:
        lg = logs_full(p, PIS5)
        if lg is None: continue
        sums = S5 @ np.array(lg[1:], dtype=np.int64)
        for L in LS:
            crit = [sorted(np.nonzero(row)[0].tolist()) for row in hits(p, lg[0], sums, L)]; raw = [sorted(a) for a in M.answers(p, PIS5, L, groups5)]; tot += 1; agree += crit == raw
            if crit != raw and len(bad) < 5: bad.append((p, L))
    v0 = agree == tot; print(f"V0 criterion against the recurrence itself: {agree} of {tot} (prime, member count) cases agree on all 16 groups {bad}: {say(v0)}", flush=True)
    results = {}
    for cname, Q in cats.items():
        PIS9 = [bridge.generator(q) for q in Q]; data = []
        for p in primes:
            if p in Q: continue
            lg = logs_full(p, PIS9)
            if lg is not None: data.append((p, lg))
        for d in (5, 9):
            groups = [[-1 if (x >> i) & 1 else 1 for i in range(d - 1)] + [1] for x in range(2 ** (d - 1))]; S = np.array(groups, dtype=np.int64); anchor = 0; flips = [1 << i for i in range(d - 1)]; rep = 2 ** (d - 1) - 1
            stat = {L: dict(cover=0, inform=0, words=[], reach=None) for L in LS}
            for p, lg in data:
                sums = S @ np.array(lg[1:1 + d], dtype=np.int64)
                for L in LS:
                    H = hits(p, lg[0], sums, L)
                    if not (H.sum(axis=1) == 1).all(): continue
                    st = stat[L]; st["cover"] += 1; u = H.argmax(axis=1); st["inform"] += int(len(set(u.tolist())) > 1)
                    if L in (2, 3, 5, 7) and st["reach"] is None:
                        if L == 2: w = [int(u[f] - u[anchor]) % 2 for f in flips]; need = d - 1
                        else: h = pow(2, -1, L); w = [int((u[anchor] - u[f]) * h) % L for f in flips] + [int((u[anchor] + u[rep]) * h) % L]; need = d
                        st["words"].append(w)
                        if len(st["words"]) > need and rank_mod([[(a - b) % L for a, b in zip(x, st["words"][0])] for x in st["words"][1:]], L) == need: st["reach"] = p
            results[(cname, d)] = (len(data), stat)
            print(f"== catalogue {cname}, {d} switches ({len(data):,} split primes)", flush=True)
            for L in LS:
                st = stat[L]; print(f"   {L} members: covering {st['cover']:5d}; informative {st['inform']:5d}; yield {st['inform'] / len(data):.5f}; yield per member tested {st['inform'] / len(data) / L:.5f}" + (f"; scan length to decode: {st['reach'] if st['reach'] else 'not reached'}" if L in (2, 3, 5, 7) else ""), flush=True)
    t1 = sum(max(LS, key=lambda L: st[L]["inform"]) == 3 and sum(st[L]["inform"] == st[3]["inform"] for L in LS) == 1 for n, st in results.values())
    pooled = {L: sum(st[L]["inform"] for n, st in results.values()) for L in LS}; r5, r7, r2 = pooled[5] / pooled[3], pooled[7] / pooled[3], pooled[2] / pooled[3]
    t3 = 0; detail = []
    for key, (n, st) in results.items():
        reach = {L: (st[L]["reach"] or 10 ** 12) for L in (2, 3, 5, 7)}; best = min(reach, key=reach.get); t3 += best == 3 and sum(v == reach[3] for v in reach.values()) == 1; detail.append((key, best))
    print(f"\nT1 three has the highest yield in {t1} of 6 settings: {say(t1 == 6)}")
    print(f"T2 pooled informative primes {pooled}; ratios to three: five {r5:.3f} (0.35 to 0.51), seven {r7:.3f} (0.055 to 0.105), two {r2:.3f} (0.3 to 0.7): {say(0.35 <= r5 <= 0.51 and 0.055 <= r7 <= 0.105 and 0.3 <= r2 <= 0.7)}")
    print(f"T3 three has the shortest scan length in {t3} of 6 settings; shortest by setting: {detail}: {say(t3 == 6)}")
