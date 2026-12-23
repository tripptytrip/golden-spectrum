"""The registered test of predictions-kinds.md.   Run: python kinds.py"""
import os, sys, math, itertools, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for rel in ("../gs59-bridge", "../gs59-decoder", "../members"): sys.path.insert(0, os.path.join(HERE, rel))
import bridge
from decoder import reduce3
import best as B
say = lambda v: "held" if v else "FAILED"
mul = lambda a, b: (a[0] * b[0] + 5 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])
conj = lambda a: (a[0], -a[1]); neg = lambda a: (-a[0], -a[1])


def element(base, e):
    z = (1, 0)
    for el, k in zip(base, e):
        for _ in range(abs(k)): z = mul(z, el if k > 0 else conj(el))
    return z


def groups_of(d): return [[-1 if (x >> i) & 1 else 1 for i in range(d - 1)] + [1] for x in range(2 ** (d - 1))]


def truth_pairs(els, G):
    Z = []
    for s in G:
        z = (1, 0)
        for el, si in zip(els, s): z = mul(z, el if si == 1 else conj(el))
        Z.append(z)
    by = collections.defaultdict(list)
    for g, z in enumerate(Z): by[min(z, neg(z), conj(z), neg(conj(z)))].append(g)
    out = {}
    for v in by.values():
        for g, h in itertools.combinations(v, 2): out[(g, h)] = "plain" if Z[g] in (Z[h], neg(Z[h])) else "twisted"
    return out, len(by)


def responses(p, lg, E, S, L=3):
    """for every group the sorted list of members reached, by the criterion; lg = [X, Y_base...]"""
    Ysw = E @ np.array(lg[1:1 + E.shape[1]], dtype=object); sums = np.array([int(sum(int(si) * int(y) for si, y in zip(s, Ysw))) for s in S], dtype=object)
    N = (p - 1) // 2; G = math.gcd(N, 2 * L * lg[0]); out = []
    for sm in sums: out.append([u for u in range(L) if ((L + 2 * u) * lg[0] + L * sm) % G == 0])
    return out


def layer(p, X):
    if (p - 1) % 3: return None
    q = 3
    while (p - 1) % (3 * q) == 0: q *= 3
    x = X % q; k = 0
    if x == 0: return 99
    while x % 3 == 0: x //= 3; k += 1
    return k


if __name__ == "__main__":
    Q9, _ = bridge.read("primes9.txt"); base6 = [bridge.generator(q) for q in Q9[:6]]; base3 = base6[:3]
    part1 = {"copy": (1, 0, 0, 0, 0, 0), "product of two": (1, 1, 0, 0, 0, 0), "quotient": (1, -1, 0, 0, 0, 0), "product of three": (1, 1, 1, 0, 0, 0), "product of four": (1, 1, 1, 1, 0, 0)}
    part2 = {"complete (inverse)": (-1, 1, 0), "squared": (2, 1, 0), "eighth power": (8, 1, 0)}
    primes = [p for p in B.sieve(2000000) if p > 5 and p % 5 in (1, 4) and p not in Q9]
    logs6 = {}; logs3 = {}
    for p in primes:
        if p < 300000:
            lg = B.logs_full(p, base6)
            if lg is not None: logs6[p] = lg; logs3[p] = lg[:4]
        else:
            lg = B.logs_full(p, base3)
            if lg is not None: logs3[p] = lg
    print(f"split primes with logarithms: {len(logs6):,} below 300,000 (six factors), {len(logs3):,} below 2,000,000 (three factors)", flush=True)
    # V0
    agree = tot = 0
    for name, e, base, logs in [(n, e, base6, logs6) for n, e in part1.items()] + [(n, e, base3, logs3) for n, e in part2.items()]:
        r = len(base); E = np.array([[int(i == j) for j in range(r)] for i in range(r)] + [list(e)], dtype=object); els = base + [element(base, e)]; G = groups_of(r + 1)
        for p in [p for p in logs if p < 10000]:
            crit = responses(p, logs[p], E, G); raw = [sorted(a) for a in bridge.answers_from_recurrence(p, els, G)[0]]; tot += 1; agree += crit == raw
    v0 = agree == tot; print(f"V0 criterion against the recurrence itself, all eight versions, primes below 10,000: {agree} of {tot}: {say(v0)}", flush=True)
    # Part 1
    k1 = k2 = k3 = True; print("Part 1: complete folds at different angles (six base factors, seven switches, 64 groups)")
    for name, e in part1.items():
        r = 6; E = np.array([[int(i == j) for j in range(r)] for i in range(r)] + [list(e)], dtype=object); els = base6 + [element(base6, e)]; G = groups_of(7); S = np.array(G, dtype=object)
        truth, distinct = truth_pairs(els, G); m = sum(1 for x in e if x); ang = math.degrees(math.acos(abs(e[0]) / math.sqrt(sum(x * x for x in e)))); want = 2 ** (7 - 2 - m); share = 2 * len(truth) / len(G)
        U = []; words = []
        for p, lg in logs6.items():
            resp = responses(p, lg, E, G)
            if all(len(a) == 1 for a in resp):
                u = [a[0] for a in resp]; U.append(u); words.append([(2 * (u[0] - u[1 << i])) % 3 for i in range(6)] + [(2 * (u[0] + u[63])) % 3])
        Ua = np.array(U); seen = {}
        for g, h in itertools.combinations(range(len(G)), 2):
            if (Ua[:, g] == Ua[:, h]).all(): seen[(g, h)] = "plain"
            elif ((Ua[:, g] + Ua[:, h]) % 3 == 0).all(): seen[(g, h)] = "twisted"
        rk = len(reduce3(np.array([[(a - b) % 3 for a, b in zip(w, words[0])] for w in words[1:]]))[1])
        # straight-line distance between corners of the folded picture (a look)
        Y = np.array([[int(v) for v in (S[g][:6] + S[g][6] * np.array(e, dtype=object))] for g in range(len(G))], dtype=float); dmin = min(min(np.linalg.norm(Y[g] - Y[h]), np.linalg.norm(Y[g] + Y[h])) for g, h in itertools.combinations(range(len(G)), 2))
        ok1 = len(truth) == want and abs(share - 2 ** (-1 / math.cos(math.radians(ang)) ** 2)) < 1e-9; ok2 = rk == 6; ok3 = seen == truth; k1 &= ok1; k2 &= ok2; k3 &= ok3
        print(f"   {name:17s} angle {ang:5.1f}: joined pairs {len(truth):2d} (predicted {want}), distinct groups {distinct}, share with a partner {share:.4f}; twists {dict(collections.Counter(truth.values()))}; covering primes {len(U)}, rank {rk}; pairs the primes cannot separate {len(seen)}, same as joined: {seen == truth}; least straight-line distance between two groups {dmin:.2f}", flush=True)
    print(f"K1 joined pairs follow the angle law: {say(k1)}\nK2 every version has rank 6: {say(k2)}\nK3 primes cannot separate exactly the joined pairs, twists included: {say(k3)}", flush=True)
    # Part 2
    print("Part 2: folds that are not complete (three base factors, four switches, 8 groups)"); G = groups_of(4); ga, gb = G.index([1, -1, 1, 1]), G.index([1, -1, -1, 1]); out = {}
    for name, e in part2.items():
        E = np.array([[int(i == j) for j in range(3)] for i in range(3)] + [list(e)], dtype=object); els = base3 + [element(base3, e)]; truth, distinct = truth_pairs(els, G)
        cov = cov_break = 0; breakers = collections.Counter(); ex = []
        for p, lg in logs3.items():
            resp = responses(p, lg, E, G); ra, rb = resp[ga], resp[gb]; consistent = sorted((-u) % 3 for u in ra) == rb; covering = all(len(a) == 1 for a in resp); cov += covering
            if not consistent:
                k = layer(p, lg[0]); breakers[k] += 1; cov_break += covering
                if len(ex) < 4: ex.append((p, k, ra, rb))
        out[name] = (truth, cov, cov_break, breakers); print(f"   {name:19s} joined by starting numbers: {dict(truth)}; covering primes {cov}, of which separate the pair {cov_break}; primes of any kind that separate the pair, by layer: {dict(sorted(breakers.items(), key=lambda kv: (kv[0] is None, kv[0] or 0)))}; examples (prime, layer, members reached in the two groups) {ex}", flush=True)
    s1 = out["complete (inverse)"][0] == {(min(ga, gb), max(ga, gb)): "twisted"} and not out["squared"][0] and not out["eighth power"][0]
    s2 = all(v[2] == 0 for v in out.values()); bs = out["squared"][3]; s3 = sum(bs.values()) >= 5 and all(k is not None and k >= 2 for k in bs) and sum(out["complete (inverse)"][3].values()) == 0
    be = out["eighth power"][3]; s4 = all(k is not None and k >= 3 for k in be)
    print(f"S1 only the complete version joins the pair by starting numbers: {say(s1)}\nS2 no covering prime separates the pair in any version: {say(s2)}\nS3 squared version: separated by {sum(bs.values())} primes, all at layer 2 or deeper; complete version by none: {say(s3)}\nS4 eighth-power version: separated by {sum(be.values())} primes, none at layer 2 or shallower: {say(s4)}")
