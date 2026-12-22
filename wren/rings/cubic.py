"""The cube layer read from how p is written as a norm from L = Q(sqrt 5, sqrt -3).

For a prime p = 1 mod 3 and +-1 mod 5, let P be a prime of L above p and Pi a generator of it (L has class
number 1).  For the generator g_i of the i-th factor of b:
    m_i = cubic symbol of g_i modulo P            (what the catalogue's rule uses)
    r_i = cubic symbol of Pi modulo g_i            (read from Pi modulo the factor)
Cubic reciprocity says m_i - r_i is the symbol at the prime above 3, which depends only on g_i and Pi modulo 9
and is bilinear and alternating in them: m_i - r_i = u_i^T H v, with u_i, v the coordinates of g_i and Pi in
(units modulo 9)/(cubes), a five-dimensional space over the field of three elements, and H one fixed matrix.

look : fit H on the primes up to 30,000 and report how well it fits.   (exploration, not a prediction)
test : with H frozen in cubic-H.json, check every prime and generator in a fresh range.
Run: python cubic.py look | test"""
import sys
import json
import itertools
import cypari2
import rebuild as R
pari = cypari2.Pari(); pari.allocatemem(600 * 10 ** 6)
comp = pari("polcompositum(x^2-5, x^2+x+1, 1)")[0]; POL, S5, OM = comp[0], comp[1], comp[2]
L = pari.bnfinit(POL, 1)
pari('csym(nf, x, pr, om) = { my(m = nfmodprinit(nf, pr), q = idealnorm(nf, pr), v = nfmodpr(nf, x, m)^((q-1)/3), w = nfmodpr(nf, om, m)); if(v == 1, 0, if(v == w, 1, if(v == w^2, 2, error("not a cube root of unity")))); }')
csym = pari("csym"); BID = pari.idealstar(L, 9, 2); CYC = [int(c) for c in BID.bid_get_cyc()]; KEEP = [j for j, c in enumerate(CYC) if c % 3 == 0]
GL = [x + y * S5 for x, y in R.G]
ABOVE = [[pr for pr in pari.idealprimedec(L, q) if int(pari.idealval(L, g, pr)) > 0] for g, q in zip(GL, R.Q)]
isprime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))


def coords(x):
    lg = pari.ideallog(L, x, BID); return [int(lg[j]) % 3 for j in KEEP]


UG = [coords(g) for g in GL]


def prime_data(p):
    """Pi, m (ten symbols of the generators modulo P), r (ten symbols of Pi modulo the generators), coordinates of Pi"""
    x, y = (int(v) for v in pari(f"qfbsolve(Qfb(1,0,-5),{p})")); piK = abs(x) + (y if x > 0 else -y) * S5
    P = next(pr for pr in pari.idealprimedec(L, p) if int(pari.idealval(L, piK, pr)) > 0)
    Pi = pari.nfbasistoalg(L, pari.bnfisprincipal(L, P)[1])
    m = [int(csym(L, g, P, OM)) for g in GL]; r = [sum(int(csym(L, Pi, pr, OM)) for pr in prs) % 3 for prs in ABOVE]
    return Pi, m, r, coords(Pi)


PAIRS = list(itertools.combinations(range(len(KEEP)), 2))
row = lambda u, v: [(u[a] * v[b] - u[b] * v[a]) % 3 for a, b in PAIRS]


def solve_mod3(rows, rhs):
    """least-effort elimination over the field of three elements; returns one solution or None"""
    M = [r[:] + [c] for r, c in zip(rows, rhs)]; n = len(rows[0]); piv = []; rk = 0
    for col in range(n):
        pr = next((i for i in range(rk, len(M)) if M[i][col]), None)
        if pr is None: continue
        M[rk], M[pr] = M[pr], M[rk]; inv = M[rk][col]                      # 1 or 2, self-inverse modulo 3
        M[rk] = [(v * inv) % 3 for v in M[rk]]
        for i in range(len(M)):
            if i != rk and M[i][col]:
                f = M[i][col]; M[i] = [(a - f * b) % 3 for a, b in zip(M[i], M[rk])]
        piv.append(col); rk += 1
    if any(not any(r[:n]) and r[n] for r in M): return None, rk
    sol = [0] * n
    for i, col in enumerate(piv): sol[col] = M[i][n]
    return sol, rk


if __name__ == "__main__" and sys.argv[1] == "look":
    print(f"field: {POL}; class group {L.bnf_get_cyc()}; (units mod 9) has cyclic factors {CYC}; coordinates kept: {len(KEEP)}")
    print("coordinates of the ten generators:", UG)
    primes = [p for p in range(100, 30001) if isprime(p) and p % 3 == 1 and p % 5 in (1, 4)]; rows, rhs, plain = [], [], 0
    for p in primes:
        Pi, m, r, v = prime_data(p)
        for i in range(10):
            rows.append(row(UG[i], v)); rhs.append((m[i] - r[i]) % 3); plain += m[i] == r[i]
    print(f"{len(primes)} primes, {len(rows)} symbol pairs; m = r with no correction in {plain}")
    H, rank = solve_mod3(rows, rhs)
    print(f"alternating matrix H: {'exact solution found' if H else 'NO exact solution'}; rank of the system {rank} of {len(PAIRS)} unknowns")
    if H:
        fit = sum(sum(a * b for a, b in zip(rw, H)) % 3 == c for rw, c in zip(rows, rhs)); print(f"equations satisfied by H: {fit} of {len(rows)}"); print("H (upper triangle, pairs in order):", dict(zip(PAIRS, H)))
        json.dump({"pairs": PAIRS, "H": H, "keep": KEEP, "cyc": CYC, "fitted_on": "primes 1 mod 3, +-1 mod 5, up to 30,000"}, open("cubic-H.json", "w"))

if __name__ == "__main__" and sys.argv[1] == "test":
    H = json.load(open("cubic-H.json"))["H"]; say = lambda v: "held" if v else "FAILED"
    primes = [p for p in range(30001, 150001) if isprime(p) and p % 3 == 1 and p % 5 in (1, 4)]; good = tot = 0; bad = []
    for p in ([] if len(sys.argv) > 2 and sys.argv[2] == "k2only" else primes):
        Pi, m, r, v = prime_data(p)
        for i in range(10):
            pred = (r[i] + sum(a * b for a, b in zip(row(UG[i], v), H))) % 3; tot += 1; good += pred == m[i]
            if pred != m[i]: bad.append((p, i))
    if tot: print(f"K1 on {len(primes)} primes between 30,000 and 150,000: the symbol read from Pi equals the symbol the rule uses: {good} of {tot}: {say(good == tot)}  {bad[:6]}")
    # K2: the member relation of results-cubes.md with weights taken from Pi, on answers from my sequence computation
    import look_parity as LP
    pari('rint(nf, x, pr) = { my(m = nfmodprinit(nf, pr), v = nfmodpr(nf, x, m)); if(type(v) == "t_FFELT", polcoef(v.pol, 0), lift(v)) }'); rint = pari("rint"); n2 = ok2 = 0; ex = []   # conversion fix (t_FFELT), made before any K2 output existed
    for p in [p for p in range(30001, 150001) if isprime(p) and p % 9 == 1 and p % 5 in (1, 4)]:
        x, y = (int(v) for v in pari(f"qfbsolve(Qfb(1,0,-5),{p})")); piK = abs(x) + (y if x > 0 else -y) * S5
        P = next(pr for pr in pari.idealprimedec(L, p) if int(pari.idealval(L, piK, pr)) > 0); Pi = pari.nfbasistoalg(L, pari.bnfisprincipal(L, P)[1])
        s5 = int(rint(L, S5, P)) % p; W = int(rint(L, OM, P)) % p; assert (s5 * s5 - 5) % p == 0 and pow(W, 3, p) == 1 and W != 1
        e = (1 + s5) * pow(2, -1, p) % p
        if pow(e, (p - 1) // 3, p) != 1: continue
        idx = {1: 0, W: 1, W * W % p: 2}; v = coords(Pi); r = [sum(int(csym(L, Pi, pr, OM)) for pr in prs) % 3 for prs in ABOVE]
        m = [(r[i] + sum(a * b for a, b in zip(row(UG[i], v), H))) % 3 for i in range(10)]                    # read from Pi only
        n = [idx[pow((gx * gx - 5 * gy * gy) % p, (p - 1) // 3, p)] for gx, gy in R.G]; k = [(2 * m[i] - n[i]) % 3 for i in range(10)]; K0 = sum(k) % 3; E = idx[pow(e, (p - 1) // 9, p)]
        ans = R.answers(p, LP.st); yes = [(LP.S[i]["mask"], LP.S[i]["unit"]) for i, a in enumerate(ans) if a]
        if not yes: continue
        n2 += 1; fine = all((2 * E * u + K0 + sum(k[j] for j in range(9) if mk >> j & 1)) % 3 == 0 for mk, u in yes); ok2 += fine
        if not fine: ex.append(p)
    print(f"K2 member relation with weights read from Pi: every yes-source satisfies it for {ok2} of {n2} primes with a yes (p = 1 mod 9, phi a cube, 30,000 to 150,000): {say(ok2 == n2 and n2 > 0)}  {ex[:6]}")
