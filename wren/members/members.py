"""The registered test of predictions.md: catalogues with L = 2, 3, 5 members, answers from the recurrence itself.
Arithmetic in Z[phi] modulo p with basis (1, phi), phi^2 = phi + 1.   Run: python members.py"""
import os, sys, itertools, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../gs59-bridge"))
import bridge
import cypari2
pari = cypari2.Pari()
say = lambda v: "held" if v else "FAILED"
isprime = lambda n: n > 1 and all(n % q for q in range(2, int(n ** .5) + 1))


def mulm(a, b, p): return ((a[0] * b[0] + a[1] * b[1]) % p, (a[0] * b[1] + a[1] * b[0] + a[1] * b[1]) % p)
def powm(a, e, p):
    r = (1, 0)
    while e:
        if e & 1: r = mulm(r, a, p)
        a = mulm(a, a, p); e >>= 1
    return r
conj = lambda a, p: ((a[0] + a[1]) % p, (-a[1]) % p)
tr = lambda a, p: (2 * a[0] + a[1]) % p
PHI = (0, 1)


def answers(p, PIS, L, groups):
    """for each group, the members u (0..L-1) whose sequence Tr(eps^(2j+1) z^2), z = P^L phi^u, eps = phi^L, has a term divisible by p"""
    els = [((t - r) % p, (2 * r) % p) for t, r in PIS]; c = tr(powm(PHI, 2 * L, p), p); e1 = powm(PHI, L, p); e3 = powm(PHI, 3 * L, p); INF = p
    target = collections.defaultdict(list); out = [[] for _ in groups]
    for gi, s in enumerate(groups):
        P = (1, 0)
        for el, si in zip(els, s): P = mulm(P, el if si == 1 else conj(el, p), p)
        z0 = powm(P, L, p)
        for u in range(L):
            z = mulm(z0, powm(PHI, u, p), p); z2 = mulm(z, z, p); v0, v1 = tr(mulm(e1, z2, p), p), tr(mulm(e3, z2, p), p)
            if v0 == 0 and v1 == 0: out[gi].append(u); continue
            target[INF if v1 == 0 else v0 * pow(v1, -1, p) % p].append((gi, u))
    r = 0
    while True:
        if r in target:
            for gi, u in target[r]: out[gi].append(u)
        if r == INF: r = 0
        else:
            dd = (c - r) % p; r = INF if dd == 0 else pow(dd, -1, p)
        if r == 0: break
    return out


def brute(p, PIS, L, groups):
    els = [((t - r) % p, (2 * r) % p) for t, r in PIS]; c = tr(powm(PHI, 2 * L, p), p); e1 = powm(PHI, L, p); e3 = powm(PHI, 3 * L, p); out = []
    for s in groups:
        P = (1, 0)
        for el, si in zip(els, s): P = mulm(P, el if si == 1 else conj(el, p), p)
        z0 = powm(P, L, p); hit = []
        for u in range(L):
            z = mulm(z0, powm(PHI, u, p), p); z2 = mulm(z, z, p); a0, b0 = tr(mulm(e1, z2, p), p), tr(mulm(e3, z2, p), p); a, b = a0, b0
            for _ in range(2 * p * p + 5):
                if a == 0: hit.append(u); break
                a, b = b, (c * b - a) % p
                if (a, b) == (a0, b0): break
        out.append(hit)
    return out


def logs(p, PIS, L):
    """X and the Y_i in the L-part of the multiplicative group: returns (q, X, [Y_i]) with q the full power of L in p - 1, or None"""
    if (p - 1) % L: return None
    q = L
    while (p - 1) % (q * L) == 0: q *= L
    e = (p - 1) // q; s5 = int(pari(f"lift(sqrt(Mod(5,{p})))")); phi = (1 + s5) * pow(2, -1, p) % p; a = 2
    while pow(a, (p - 1) // L, p) == 1: a += 1
    z = pow(a, e, p); table = {}; w = 1
    for j in range(q): table[w] = j; w = w * z % p
    Y = []
    for t, r in PIS:
        num, den = (t + r * s5) % p, (t - r * s5) % p
        if num == 0 or den == 0: return None
        Y.append(table[pow(num * pow(den, -1, p) % p, e, p)])
    return q, table[pow(phi, e, p)], Y


def word_from_prime(p, PIS, L):
    """odd L: w with u = w.s mod L.  L = 2: w with u = c + sum w_i x_i mod 2.  None if the formula gives no word."""
    lg = logs(p, PIS, L)
    if lg is None: return None, None
    q, X, Y = lg
    if X == 0: return None, None
    k = 0
    while X % L == 0: X //= L; k += 1
    if k == 0: return [0] * len(PIS), 0
    step = L ** (k - 1)
    if any(y % step for y in Y): return None, k
    if L == 2: return [(y // step) % 2 for y in Y], k
    f = (-pow(2 * X, -1, L)) % L; return [f * (y // step) % L for y in Y], k


if __name__ == "__main__":
    Q, _ = bridge.read("primes5.txt"); PIS = [bridge.generator(q) for q in Q]; d = len(Q); print("factors", Q)
    groups = [[-1 if (x >> i) & 1 else 1 for i in range(d - 1)] + [1] for x in range(2 ** (d - 1))]; anchor = 0; flips = [1 << i for i in range(d - 1)]; rep = 2 ** (d - 1) - 1
    primes = [p for p in range(7, 80000) if p % 5 in (1, 4) and isprime(p) and p not in Q]; res = {}
    chk = sum(answers(p, PIS, L, groups) == brute(p, PIS, L, groups) for p in primes[:25] for L in (2, 3, 5)); print(f"walk against term-by-term recurrence on the 25 smallest primes, three member counts: {chk} of 75 agree")
    for L in (2, 3, 5):
        cover = vary = lin = fw = fw_n = 0; const_nonres = const_nonres_ok = vary_res = 0; bridge_ok = bridge_n = 0; layers = collections.Counter(); ex = []
        for p in primes:
            ans = answers(p, PIS, L, groups)
            if any(len(a) != 1 for a in ans): continue
            cover += 1; u = [a[0] for a in ans]; varies = len(set(u)) > 1; vary += varies; lg = logs(p, PIS, L); k = None
            if lg is not None and lg[1] != 0:
                X = lg[1]; k = 0
                while X % L == 0: X //= L; k += 1
            layers[(k, "changes" if varies else "same member everywhere")] += 1
            if L == 2:
                w = [(u[f] - u[anchor]) % 2 for f in flips]; w.append(sum(w) % 2); ok = all(u[gi] == (u[anchor] + sum(wi for wi, si in zip(w, s) if si == -1)) % 2 for gi, s in enumerate(groups))
                nonres = k == 0
                if nonres: const_nonres += 1; const_nonres_ok += not varies
                if varies: vary_res += k is not None and k >= 1
            else:
                h = pow(2, -1, L); w = [((u[anchor] - u[f]) * h) % L for f in flips]; w.append(((u[anchor] + u[rep]) * h) % L); ok = all(u[gi] == sum(wi * si for wi, si in zip(w, s)) % L for gi, s in enumerate(groups))
            lin += ok; wf, kf = word_from_prime(p, PIS, L); fw_n += 1; fw += wf == w
            if varies and len(ex) < 4: ex.append((p, k, u))
            if L == 3:
                wb, kb = bridge.word_from_prime(p, PIS); bridge_n += 1; bridge_ok += wb == w
        res[L] = dict(cover=cover, vary=vary, lin=lin, fw=fw, fw_n=fw_n, cn=const_nonres, cn_ok=const_nonres_ok, vr=vary_res, b=bridge_ok, bn=bridge_n)
        print(f"== {L} members: split primes below 80,000: {len(primes)}; covering (one member in each of the 16 groups): {cover}; of those, member changes with the switches: {vary}")
        print(f"   answers follow the predicted form for {lin} of {cover} covering primes; word from the prime alone equals the word read off the recurrence for {fw} of {fw_n}")
        print(f"   by layer k: {dict(sorted(layers.items(), key=str))}")
        for p, k, u in ex: print(f"   example: prime {p}, layer {k}, members chosen in groups 0..15: {u}")
    r = res
    print(f"\nM3  three members, control: {r[3]['lin']} of {r[3]['cover']} of the predicted form; word equals gs59-bridge for {r[3]['b']} of {r[3]['bn']}: {say(r[3]['cover'] > 0 and r[3]['lin'] == r[3]['cover'] and r[3]['b'] == r[3]['bn'])}")
    print(f"M2a two members: covering primes whose member changes with the switches: {r[2]['vary']}: {say(r[2]['vary'] > 0)}")
    print(f"M2b two members: phi a non-square, same member everywhere: {r[2]['cn_ok']} of {r[2]['cn']}; member changes and phi a square: {r[2]['vr']} of {r[2]['vary']}: {say(r[2]['cn'] > 0 and r[2]['cn_ok'] == r[2]['cn'] and r[2]['vr'] == r[2]['vary'])}")
    print(f"M2c two members: predicted form {r[2]['lin']} of {r[2]['cover']}; word from the prime alone {r[2]['fw']} of {r[2]['fw_n']}: {say(r[2]['cover'] > 0 and r[2]['lin'] == r[2]['cover'] and r[2]['fw'] == r[2]['fw_n'])}")
    print(f"M5a five members: member changes for {r[5]['vary']} covering primes; predicted form {r[5]['lin']} of {r[5]['cover']}: {say(r[5]['vary'] > 0 and r[5]['lin'] == r[5]['cover'])}")
    print(f"M5b five members: word from the prime alone equals the recurrence's for {r[5]['fw']} of {r[5]['fw_n']}: {say(r[5]['fw_n'] > 0 and r[5]['fw'] == r[5]['fw_n'])}")
