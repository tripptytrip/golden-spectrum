"""Bridge test at 401 factors: the full-word coefficients of each testing prime of golden-spectrum note 59, computed
from the prime alone, against the coefficients the note records (gs59/data/primes5.txt, primes9.txt, primes41.txt,
primes401.txt), and against the recurrence itself.  Predictions: predictions.md (written first).

The formula (the general form of the one used in gs56-check; it is the 3-part of test (2) of note 57, page 3):
for a split prime p with 3 | p - 1, let q be the full power of 3 in p - 1, zeta an element of exact order q, and take
logarithms to base zeta of phi^((p-1)/q) and of delta_i^((p-1)/q), delta_i = pi_i / conjugate: X and Y_i modulo q.
Write X = 3^k * chi with chi prime to 3 (if X = 0 the member does not matter).  Then
    k = 0:   the word is zero;
    k >= 1:  3^(k-1) must divide every Y_i, and  w_i = chi^(-1) * (Y_i / 3^(k-1))  modulo 3.
Run:  python bridge.py calib     (the three full-response primes printed in note 57; no note-59 data)
      python bridge.py run       (the registered test)"""
import os
import sys
import math
import random
import hashlib
import collections
import cypari2
pari = cypari2.Pari()
HERE = os.path.dirname(os.path.abspath(__file__))


def data_dir():
    for rel in ("../../gs59/data", "../../golden-spectrum/gs59/data"):
        d = os.path.normpath(os.path.join(HERE, rel))
        if os.path.isdir(d): return d
    sys.exit("gs59/data not found")


def generator(q):
    """positive generator of least positive second coordinate, then least first coordinate"""
    r = 1
    while True:
        ts = [math.isqrt(5 * r * r + sg * q) for sg in (-1, 1) if 5 * r * r + sg * q > 0 and math.isqrt(5 * r * r + sg * q) ** 2 == 5 * r * r + sg * q]
        if ts: return min(ts), r
        r += 1


def word_from_prime(p, PIS):
    """the full-word coefficients from the prime alone, or a string saying why there is none; also returns the layer k"""
    if p in (2, 3, 5) or p % 5 not in (1, 4): return "not split", None
    if (p - 1) % 3: return "3 does not divide p - 1", None
    q = 3
    while (p - 1) % (3 * q) == 0: q *= 3
    e = (p - 1) // q; s5 = int(pari(f"lift(sqrt(Mod(5,{p})))")); phi = (1 + s5) * pow(2, -1, p) % p; a = 2
    while pow(a, (p - 1) // 3, p) == 1: a += 1
    z = pow(a, e, p); table = {}; w = 1
    for j in range(q): table[w] = j; w = w * z % p
    X = table[pow(phi, e, p)]
    if X == 0: return "the member does not matter", None
    k = 0
    while X % 3 == 0: X //= 3; k += 1
    chi_inv = X % 3; out = []; step = 3 ** (k - 1) if k else 1
    for t, r in PIS:
        num, den = (t + r * s5) % p, (t - r * s5) % p
        if num == 0 or den == 0: return "divides a factor", k
        Y = table[pow(num * pow(den, -1, p) % p, e, p)]
        if k == 0: out.append(0); continue
        if Y % step: return "not a full response", k
        out.append(chi_inv * (Y // step) % 3)
    return out, k


mulp = lambda a, b, p: ((a[0] * b[0] + 5 * a[1] * b[1]) % p, (a[0] * b[1] + a[1] * b[0]) % p)
U = lambda z, p: (z[0] * z[0] + 5 * z[0] * z[1] + 5 * z[1] * z[1]) % p
HU = ((1, 0), (1, 1), (3, 1)); EPS = (2, 1)


def answers_from_recurrence(p, PIS, groups):
    """for each group (a sign vector with last sign +1): the list of members whose sequence has a term divisible by p,
    from the recurrence itself (walk of the ratios v_j / v_(j+1) after a zero)"""
    d = len(PIS); pos = [(t % p, r % p) for t, r in PIS]; neg = [(t % p, (-r) % p) for t, r in PIS]; INF = p
    target = collections.defaultdict(list); out = [[] for _ in groups]; degenerate = 0
    for gi, s in enumerate(groups):
        z = (1, 0)
        for i in range(d): z = mulp(z, pos[i] if s[i] == 1 else neg[i], p)
        z = mulp(mulp(z, z, p), z, p)
        for u in range(3):
            zu = mulp(z, HU[u], p); v0, v1 = U(zu, p), U(mulp(EPS, zu, p), p)
            if v0 == 0 and v1 == 0: degenerate += 1; out[gi].append(u); continue
            target[INF if v1 == 0 else v0 * pow(v1, -1, p) % p].append((gi, u))
    r = 0
    while True:
        if r in target:
            for gi, u in target[r]: out[gi].append(u)
        if r == INF: r = 0
        else:
            dd = (18 - r) % p; r = INF if dd == 0 else pow(dd, -1, p)
        if r == 0: break
    return out, degenerate


def read(name):
    lines = open(os.path.join(data_dir(), name)).read().split("\n"); Q = [int(x) for x in lines[0].split()]; rows = []
    for l in lines[1:]:
        if l.strip(): p, idx, word = l.split(); rows.append((int(p), [int(c) for c in word])); assert len(word) == len(Q)
    return Q, rows


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""; say = lambda v: "held" if v else "FAILED"
    if mode == "calib":
        PIS = [generator(q) for q in (269, 271, 281, 311, 331)]; print("generators", PIS)
        for p, want in ((514711, [1, 1, 0, 0, 0]), (36937981, [1, 1, 0, 0, 0]), (3983869, [2, 2, 0, 0, 0])):
            w, k = word_from_prime(p, PIS); print(f"{p:,}: word from the prime alone {w}, layer k = {k}; note 57 prints {want}: {'same' if w == want else 'DIFFERENT'}")
        sys.exit()
    if mode != "run": sys.exit(__doc__)
    files = ("primes5.txt", "primes9.txt", "primes41.txt", "primes401.txt"); rng = random.Random(59)
    for f in files: print(f"{f}: sha256 {hashlib.sha256(open(os.path.join(data_dir(), f), 'rb').read()).hexdigest()[:16]}")
    # C: the one convention allowed to be fixed, on the five-factor file
    Q, rows = read("primes5.txt"); PIS = [generator(q) for q in Q]; mine = [word_from_prime(p, PIS)[0] for p, w in rows]
    plus = all(m == w for m, (p, w) in zip(mine, rows)); minus = all(isinstance(m, list) and [(-x) % 3 for x in m] == w for m, (p, w) in zip(mine, rows)); sign = 1 if plus else -1
    print(f"C  five factors, {len(rows)} primes: recorded word equals the formula's word: {plus}; equals its negative: {minus}  ->  convention: {'as recorded' if plus else 'negated' if minus else 'NEITHER'}")
    ok_all = plus or minus; tot_c = tot_ok = tot_p = p_ok = none = 0; layers = collections.Counter(); raw_primes = raw_ok = raw_groups = raw_one = raw_lin = 0; raw_word_ok = 0; bad = []
    for f in files:
        Q, rows = read(f); d = len(Q); PIS = [generator(q) for q in Q]; assert all(abs(t * t - 5 * r * r) == q for (t, r), q in zip(PIS, Q))
        if d <= 9: groups = [[-1 if (x >> i) & 1 else 1 for i in range(d - 1)] + [1] for x in range(2 ** (d - 1))]
        else:
            groups = [[1] * d] + [[-1 if j == i else 1 for j in range(d)] for i in range(d - 1)] + [[-1] * (d - 1) + [1]] + [[rng.choice((1, -1)) for _ in range(d - 1)] + [1] for _ in range(150)]
        anchor = groups.index([1] * d); flips = [groups.index([-1 if j == i else 1 for j in range(d)]) for i in range(d - 1)]; last = groups.index([-1] * (d - 1) + [1])
        fc = fok = fp = fpok = 0
        for n, (p, rec) in enumerate(rows):
            w, k = word_from_prime(p, PIS); layers[k] += 1
            if not isinstance(w, list): none += 1; bad.append((f, p, w)); continue
            w = [(sign * x) % 3 for x in w]; same = sum(a == b for a, b in zip(w, rec)); fc += d; fok += same; fp += 1; fpok += same == d
            if same != d: bad.append((f, p, f"{d - same} coordinates differ"))
            ans, deg = answers_from_recurrence(p, PIS, groups); raw_primes += 1; raw_groups += len(groups); one = sum(len(a) == 1 for a in ans); raw_one += one
            if one == len(groups):
                u = [a[0] for a in ans]; wr = [(2 * (u[anchor] - u[fl])) % 3 for fl in flips] + [(2 * (u[anchor] + u[last])) % 3]; raw_word_ok += wr == w
                lin = sum(u[gi] == sum(wi * si for wi, si in zip(w, s)) % 3 for gi, s in enumerate(groups)); raw_lin += lin; raw_ok += lin == len(groups) and wr == w
            if n % 100 == 99: print(f"   {f}: {n + 1} primes done", flush=True)
        if f != "primes5.txt": tot_c += fc; tot_ok += fok; tot_p += fp; p_ok += fpok
        print(f"   {f}: {len(rows)} primes, {d} factors, {len(groups)} groups each for the recurrence; coefficients equal to the record: {fok:,} of {fc:,}; primes with the whole word equal: {fpok} of {fp}", flush=True)
    for x in bad[:8]: print("   exception:", x)
    print(f"P1 word from the prime alone equals the recorded word (9, 41 and 401 factors): {p_ok} of {tot_p} primes, {tot_ok:,} of {tot_c:,} coefficients: {say(ok_all and p_ok == tot_p == 10 + 42 + 402 and tot_ok == tot_c)}")
    print(f"P2 the recurrence itself, all four files: {raw_primes} primes, {raw_groups:,} groups; exactly one member in {raw_one:,} groups; the member equals w.s in {raw_lin:,}; the word read off the recurrence equals the formula's for {raw_word_ok} primes; primes right on everything: {raw_ok}: {say(raw_ok == raw_primes == 6 + 10 + 42 + 402 and raw_one == raw_groups)}")
    print(f"P3 every recorded prime has a full word by the formula: {raw_primes} with a word, {none} without: {say(none == 0)}; layers k (count): {dict(sorted(layers.items(), key=str))}")
