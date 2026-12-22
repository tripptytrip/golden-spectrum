"""Independent check of golden-spectrum note 57 ("Do primes attain the maximum?"), pages 3 to 5 and 10, written from
the PDF alone.  What is tested and what counts as agreement: predictions.md (written first).
Run:  python check.py reduce     (V1 to V3, a few minutes)
      python check.py lemma      (V4 to V7 and the control, several minutes)"""
import sys
import math
import random
import itertools
import collections
import numpy as np
import cypari2
pari = cypari2.Pari(); pari.allocatemem(400 * 10 ** 6)
OK = []


def claim(text, good, detail=""):
    OK.append(bool(good)); print(f"  [{'ok' if good else 'DIFFERENT'}] {text}" + (f": {detail}" if detail else ""), flush=True)


def generator(q):
    """positive generator of least positive second coordinate, ties broken by the first coordinate (page 12)"""
    r = 1
    while True:
        ts = [math.isqrt(5 * r * r + sg * q) for sg in (-1, 1) if 5 * r * r + sg * q > 0 and math.isqrt(5 * r * r + sg * q) ** 2 == 5 * r * r + sg * q]
        if ts: return min(ts), r
        r += 1


mul = lambda a, b: (a[0] * b[0] + 5 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])        # in Z[sqrt 5], pairs (t, r)
mulp = lambda a, b, p: ((a[0] * b[0] + 5 * a[1] * b[1]) % p, (a[0] * b[1] + a[1] * b[0]) % p)
U = lambda z: z[0] * z[0] + 5 * z[0] * z[1] + 5 * z[1] * z[1]
EPS = (2, 1); HU = ((1, 0), (1, 1), (3, 1))


def sources(PIS):
    """page 2: [s, u] with the last sign +1; group x has sign i negative exactly when bit i-1 of x is set.  Returns (x, u, signs, z)"""
    d = len(PIS); cube = lambda z: mul(mul(z, z), z); out = []
    for x in range(2 ** (d - 1)):
        s = [-1 if (x >> i) & 1 else 1 for i in range(d - 1)] + [1]; z = (1, 0)
        for (t, r), si in zip(PIS, s): z = mul(z, cube((t, r if si == 1 else -r)))
        for u in range(3): out.append((x, u, s, mul(z, HU[u])))
    return out


def response_walk(p, S):
    """which sources have a zero term modulo p, from the recurrence itself: walk the ratios v_j / v_(j+1) after a zero"""
    INF = p; target = collections.defaultdict(list); yes = [0] * len(S); degenerate = 0
    for k, (x, u, s, z) in enumerate(S):
        v0, v1 = U(z) % p, U(mul(EPS, z)) % p
        if v0 == 0 and v1 == 0: degenerate += 1; yes[k] = 1; continue
        target[INF if v1 == 0 else v0 * pow(v1, -1, p) % p].append(k)
    r = 0
    while True:
        if r in target:
            for k in target[r]: yes[k] = 1
        if r == INF: r = 0
        else:
            dd = (18 - r) % p; r = INF if dd == 0 else pow(dd, -1, p)
        if r == 0: break
    return yes, degenerate


def response_brute(p, S):
    """the same by running v_(j+2) = 18 v_(j+1) - v_j until the starting pair returns"""
    yes = []
    for x, u, s, z in S:
        a0, b0 = U(z) % p, U(mul(EPS, z)) % p; a, b = a0, b0; hit = 0
        for _ in range(2 * p * p + 10):
            if a == 0: hit = 1; break
            a, b = b, (18 * b - a) % p
            if (a, b) == (a0, b0): break
        yes.append(hit)
    return yes


def exponents(p, PIS, s5=None):
    """X and the Y_i of page 3 against PARI's primitive root, for a split prime not dividing any norm"""
    s5 = int(pari(f"lift(sqrt(Mod(5,{p})))")) if s5 is None else s5; phi = (1 + s5) * pow(2, -1, p) % p
    lg = lambda a: int(pari(f"znlog(Mod({a},{p}), znprimroot({p}))"))
    return lg(phi), [lg((t + r * s5) * pow(t - r * s5, -1, p) % p) for t, r in PIS]


def response_formula(p, PIS, S):
    if p in (2, 5) or p % 5 in (2, 3) or any((t * t - 5 * r * r) % p == 0 for t, r in PIS): return [0] * len(S), None
    X, Y = exponents(p, PIS); N = (p - 1) // 2; J = math.gcd(N, 6 * X)
    return [1 if ((3 + 2 * u) * X + 3 * sum(si * yi for si, yi in zip(s, Y))) % J == 0 else 0 for x, u, s, z in S], (X, Y, N, J)


def part_reduce():
    isprime = lambda n: n > 1 and all(n % q for q in range(2, math.isqrt(n) + 1))
    print("V1. Page 3: the test (2) against the recurrence itself, every prime below 40,000")
    for Q in ((269, 271, 281, 311, 331), (11, 19, 29, 31, 41)):
        PIS = [generator(q) for q in Q]; S = sources(PIS); assert len(S) == 48
        if Q[0] == 269: claim("generators of the note's catalogue equal the pairs printed on page 14", PIS == [(17, 2), (7, 8), (19, 4), (3, 8), (24, 7)], str(PIS))
        primes = [p for p in range(2, 40000) if isprime(p)]; same = cells = deg = brute = brute_ok = empty_pred = empty_ok = 0; bad = []; three = 0; n_split = 0
        for p in primes:
            walk, dg = response_walk(p, S); form, info = response_formula(p, PIS, S); deg += dg
            if p < 1500 or p in Q: b = response_brute(p, S); brute += 1; brute_ok += b == walk
            if info is None: empty_pred += 1; empty_ok += not any(walk)
            else:
                n_split += 1; X, Y, N, J = info; J3 = J
                while J3 % 3 == 0: J3 //= 3
                three += (2 * X) % J3 == 0
            same += walk == form; cells += len(S)
            if walk != form: bad.append(p)
        claim(f"factors {Q}: answers from the recurrence equal test (2) on all 48 sources", same == len(primes), f"{same} of {len(primes)} primes, {cells:,} answers" + (f"; first differing primes {bad[:8]}" if bad else ""))
        claim("   primes 2, 5, the factors and inert primes reach no source", empty_ok == empty_pred, f"{empty_ok} of {empty_pred}")
        claim("   walking the ratios agrees with running the recurrence term by term (primes below 1,500 and the factors)", brute_ok == brute, f"{brute_ok} of {brute}; sources with both starting terms zero: {deg}")
        claim("   V7 first part, page 10: J with its power of 3 removed divides 2X", three == n_split, f"{three} of {n_split} split primes")
    print("V2. Pages 1 and 14: the printed primes (note's catalogue)")
    Q = (269, 271, 281, 311, 331); PIS = [generator(q) for q in Q]; S = sources(PIS)
    def row(p):
        walk, _ = response_walk(p, S); form, info = response_formula(p, PIS, S); groups = []
        for x in range(16):
            us = [u for u in range(3) if walk[3 * x + u]]; groups.append("-" if not us else "".join(map(str, us)))
        return groups, walk == form, info
    g, same, info = row(514711); claim("514,711: one member in every group, the row 2 0 0 1 repeating (u = s1 + s2); recurrence equals test (2)", g == ["2", "0", "0", "1"] * 4 and same, " ".join(g))
    g, same, info = row(101346499); claim("101,346,499: reaches exactly groups 0 to 3 with members 2 0 0 1; recurrence equals test (2)", g == ["2", "0", "0", "1"] + ["-"] * 12 and same, " ".join(g))
    for p, npr, C, sign in ((36937981, (5, 205211), (18468990, 34005900), 1), (3983869, (7, 15809), (1991934, 2595764), -1)):
        w = [sign, sign, 0, 0, 0]; g, same, info = row(p); want = [str(sum(wi * si for wi, si in zip(w, s)) % 3) for x, u, s, z in S if u == 0]
        claim(f"{p:,}: the full choice u = w.s with w = {w}; recurrence equals test (2)", g == want and same, " ".join(g))
        n1 = npr[0] * npr[1]; pw = lambda z, e: (lambda f: f(f, z, e))(lambda f, z, e: (1, 0) if e == 0 else (lambda h: mulp(mulp(h, h, p), z, p) if e & 1 else mulp(h, h, p))(f(f, z, e >> 1)))
        inv2 = pow(2, -1, p); phi = (inv2, inv2); one = (1, 0); inv = lambda z: pw(z, p * p - 2) if False else None
        conj = lambda z: (z[0], (-z[1]) % p)
        def divide(a, b):                                    # a / b in F_p[T]/(T^2 - 5), b a unit
            nb = (b[0] * b[0] - 5 * b[1] * b[1]) % p; return mulp(mulp(a, conj(b), p), (pow(nb, -1, p), 0), p)
        Cc = pw(phi, 4 * n1); t1 = (p - 1) == 36 * n1 and pw(phi, 6 * n1) == one and Cc != one and Cc == C and all(pw(phi, 12 * n1 // r) != one for r in npr)
        t2 = all(pw(divide((t % p, r % p), (t % p, (-r) % p)), 6 * n1) == pw(divide(one, Cc), wi % 3) for (t, r), wi in zip(PIS, w))
        X, Y, N, J = info
        claim(f"   page 14 power identities (phi^(6n') = 1, C as printed and not 1, phi^(12n'/r) not 1, delta_i^(6n') = C^(-w_i)); J = 18", t1 and t2 and J == 18, f"J = {J}")
    print("V3. Page 3: conditions (3) turn test (2) into the prescribed congruence (1)")
    rng = random.Random(57); cases = bad = jbad = 0; d = 5; signs = [list(s) + [1] for s in itertools.product((1, -1), repeat=d - 1)]
    for m in range(1, 15):
        D = 6 * m; cs = [c for c in range(m) if (2 * c) % m == 0]; bs = [b for b in range(m) if (3 * b) % m == 0]; units = [t for t in range(1, D) if math.gcd(t, D) == 1]
        for c0 in cs:
            for b0 in bs:
                for _ in range(12):
                    a0 = [rng.randrange(m) for _ in range(d)]; c, b = c0 + m * rng.randrange(-3, 4), b0 + m * rng.randrange(-3, 4); a = [x + m * rng.randrange(-3, 4) for x in a0]
                    for t in units:
                        X = (6 * t * (c - b)) % D + D * rng.randrange(0, 50); Y = [(2 * t * ai) % D + D * rng.randrange(0, 50) for ai in a]; cases += 1
                        n1 = rng.randrange(1, 10 ** 6)
                        while math.gcd(n1, 6 * X) != 1 and X != 0: n1 = rng.randrange(1, 10 ** 6)
                        if X == 0: n1 = 1
                        jbad += math.gcd(D * n1, 6 * X) != D or X % m != 0
                        for s in signs:
                            for u in range(3):
                                lhs = ((3 + 2 * u) * X + 3 * sum(si * yi for si, yi in zip(s, Y))) % D == 0; rhs = (c + b * u + sum(ai * si for ai, si in zip(a, s))) % m == 0
                                bad += lhs != rhs
    claim("m divides X and J = D under (3)", jbad == 0, f"{cases:,} cases, exceptions {jbad}")
    claim("test (2) with J = D holds exactly when (1) holds, for every source", bad == 0, f"{cases * 48:,} source tests, exceptions {bad}")


def crt(res):
    A, L = 0, 1
    for a, m in res:
        A = int(pari(f"lift(chinese(Mod({A},{L}), Mod({a},{m})))")); L *= m
    return A, L


def vector(p, D, PIS, rng, extra=False):
    s5 = int(pari(f"lift(sqrt(Mod(5,{p})))"))
    if rng.random() < .5: s5 = p - s5
    phi = (1 + s5) * ((p + 1) // 2) % p; e = (p - 1) // D; rs = [r for r in range(2, D + 1) if D % r == 0 and all(r % q for q in range(2, r))]
    while True:
        zt = pow(rng.randrange(2, p - 1), e, p)
        if all(pow(zt, D // r, p) != 1 for r in rs): break
    table = {}; w = 1
    for k in range(D): table[w] = k; w = w * zt % p
    ds = [(t + r * s5) * pow(t - r * s5, -1, p) % p for t, r in PIS]
    if extra: ds.append(phi * phi * ds[0] % p)
    return table[pow(phi, e, p)], [table[pow(x, e, p)] for x in ds]


def uniformity(cells, shape, label):
    n = len(cells); H = math.prod(shape); counts = np.bincount(np.array(cells, dtype=np.int64), minlength=H).astype(np.float64)
    F = np.fft.fftn(counts.reshape(shape)); P = (F.real ** 2 + F.imag ** 2) / n; P.flat[0] = 0; top = float(P.max()); thr = 2 * (math.log(H) + 14); good = top < thr
    text = f"n = {n:,}, |H| = {H:,}: largest character value {top:.1f} (limit {thr:.1f})"
    if n >= 20 * H:
        chi = float(((counts - n / H) ** 2).sum() / (n / H)); zz = (chi - (H - 1)) / math.sqrt(2 * (H - 1)); empty = int((counts == 0).sum()); good = good and abs(zz) < 4 and empty == 0
        text += f"; every vector occurs: {empty == 0} (least count {int(counts.min())}, mean {n / H:.1f}); chi-square {zz:+.2f} standard deviations"
    return good, text, top


def part_lemma():
    Q5 = (269, 271, 281, 311, 331); Q2 = (11, 19); small = [r for r in range(7, 200) if all(r % q for q in range(2, r))]
    def run(Q, D, mode, n, seed, extra=False, strata3=False):
        PIS = [generator(q) for q in Q]; norms = [t * t - 5 * r * r for t, r in PIS]; d = len(Q) + (1 if extra else 0); rng = random.Random(seed)
        if mode == "class":
            res = []; v2 = (D & -D).bit_length() - 1; res.append((1 + 2 ** (v2 + 1), 2 ** (v2 + 2)))
            for r in [r for r in range(3, D + 1) if D % r == 0 and all(r % q for q in range(2, r))]:
                v = 0
                while D % r ** (v + 1) == 0: v += 1
                res.append((1 + r ** v, r ** (v + 1)))
            for r in (5,) + Q:
                if D % r: res.append((4, r))
            A, L = crt(res); K = max(2 ** 23, 2 ** 41 // L); sieve = [r for r in small if L % r]
        cells = []; det_bad = par_bad = tried = 0; half = D // 2; parts = collections.defaultdict(list); pmax = 0
        while len(cells) < n:
            if mode == "class": p = A + L * rng.randrange(1, K)
            else:
                p = 1 + D * rng.randrange(2 ** 40, 2 ** 41)
                if p % 5 not in (1, 4) or any(p % q == 0 for q in Q): continue
            if any(p % r == 0 for r in (sieve if mode == "class" else small)) or not pari.ispseudoprime(p): continue
            pmax = max(pmax, p); N = (p - 1) // 2; eps = [0 if pow(nm % p, N, p) == 1 else 1 for nm in norms]
            if mode == "class":
                det_bad += not (p % 5 in (1, 4) and p % 4 == 1 and all(pow(p % q, (q - 1) // 2, q) == 1 for q in Q) and not any(eps) and N % D == 0 and math.gcd(N // D, L) == 1)
            X, Y = vector(p, D, PIS, rng, extra)
            if extra: eps = eps + [eps[0]]
            if any((y - e) % 2 for y, e in zip(Y, eps)): par_bad += 1; continue
            idx = X
            for y, e in zip(Y, eps): idx = idx * half + ((y - e) % D) // 2
            cells.append(idx)
            if strata3:
                i3 = X % 9
                for y in Y: i3 = i3 * 9 + y % 9
                parts[(X % 2, tuple(eps))].append(i3)
        return cells, (D,) + (half,) * d, det_bad, par_bad, parts, pmax, (L if mode == "class" else None)
    print("V4 to V6. Pages 4 and 5: the residue class of the table, the fixed parity, and no other restriction (Lemma 1)")
    for Q, D, n, seed in ((Q5, 6, 120000, 1), (Q5, 12, 120000, 2), (Q5, 18, 120000, 3), (Q2, 66, 120000, 4), (Q2, 30, 160000, 5)):
        cells, shape, det_bad, par_bad, _, pmax, L = run(Q, D, "class", n, seed)
        claim(f"class of page 5, factors {Q}, D = {D} (L = {L:,}; primes up to {pmax:.2e}): V4 every stated property holds", det_bad == 0, f"exceptions {det_bad} in {n:,} primes")
        claim("   V5 every Y_i is even", par_bad == 0, f"exceptions {par_bad}")
        good, text, _ = uniformity(cells, shape, ""); claim("   V6 every allowed vector equally likely, no relation", good, text)
    print("V5 to V7. All split primes with D dividing p - 1: parity fixed by the norms, the rest unrestricted; page 10: the part at 3")
    for Q, D, n, seed, st in ((Q5, 6, 120000, 6, False), (Q2, 18, 160000, 7, True), (Q2, 54, 160000, 8, False)):
        cells, shape, det_bad, par_bad, parts, pmax, _ = run(Q, D, "all", n, seed, strata3=st)
        claim(f"factors {Q}, D = {D}: V5 Y_i is odd exactly when Nm(pi_i) is a non-square modulo p", par_bad == 0, f"exceptions {par_bad} in {n:,} primes")
        good, text, _ = uniformity(cells, shape, ""); claim("   V6 with the parity removed, every allowed vector equally likely, no relation", good, text)
        if st:
            worst = []; allgood = True
            for key, c3 in sorted(parts.items()):
                g, text, top = uniformity(c3, (9,) * (len(Q) + 1), ""); allgood &= g and len(c3) >= 20 * 9 ** (len(Q) + 1); worst.append(f"{len(c3):,}: {text.split('chi-square ')[-1].split(' ')[0]}")
            claim(f"   V7 page 10: the coordinates modulo 9 are uniform inside each of the {len(parts)} classes of (X modulo 2, parity pattern)", allgood and len(parts) == 2 ** (len(Q) + 1), "primes and chi-square deviation per class: " + "; ".join(worst))
    print("Control: a planted relation must be detected")
    cells, shape, det_bad, par_bad, _, pmax, L = run(Q5, 6, "class", 120000, 1, extra=True); good, text, top = uniformity(cells, shape, "")
    claim("with a sixth coordinate phi^2 * delta_1 the test fails, as it must", not good and top > 1000, text)


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else ""
    if part == "reduce": part_reduce()
    elif part == "lemma": part_lemma()
    else: sys.exit(__doc__)
    print(f"\n{sum(OK)} of {len(OK)} checked statements agree with the note")
