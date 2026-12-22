"""Tests L2, L3, L5 of predictions-criterion.md against the team's census (golden-spectrum/gs35/census.parquet,
read only).  Only the prime itself is used on my side: residues, a square root of 5, a few modular powers.
Run with the system python (needs pyarrow): python3 census_laws.py"""
import collections
import numpy as np
import pyarrow.parquet as pq
import os; F = os.environ.get("GS35_CENSUS", "census.parquet")      # the GS35 census is not in this repository; Q = (11, 19, 29, 31, 41, 59, 61, 71, 79, 89); LIMIT = 20_000_000
say = lambda v: "held" if v else "FAILED"


def sqrt5(p):
    """a square root of 5 modulo p (Tonelli-Shanks); p = +-1 mod 5"""
    if p % 4 == 3: return pow(5, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0: q //= 2; s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1: z += 1
    m, c, t, r = s, pow(z, q, p), pow(5, q, p), pow(5, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1: t2 = t2 * t2 % p; i += 1
        b = pow(c, 1 << (m - i - 1), p); m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
    return r


t = pq.read_table(F, columns=["prime", "kind", "hits"]); prime = t["prime"].to_numpy(); hits = t["hits"].to_numpy()
enc = t["kind"].combine_chunks().dictionary_encode(); kind = np.array(enc.dictionary.to_pylist(), dtype="U1")[enc.indices.to_numpy()]   # loading only: avoids 50 million Python strings
print(f"census rows: {len(prime):,} (primes to {int(prime[-1]):,})")
inert = (prime % 5 == 2) | (prime % 5 == 3); n_in = int(inert.sum()); n_never = int((kind[inert] == "N").sum())
print(f"L2 primes that are +-2 modulo 5 never say yes: {n_never:,} of {n_in:,}: {say(n_never == n_in)}")
if n_never != n_in: print("   exceptions:", prime[inert & (kind != "N")][:10])

sel = np.nonzero((prime <= LIMIT) & ~inert & (prime > 89))[0]; print(f"split primes above 89 up to {LIMIT:,}: {len(sel):,}")
t3 = collections.Counter(); t5 = collections.Counter(); bad3 = []; bad5 = []
for j in sel:
    p = int(prime[j]); k = kind[j]; h = int(hits[j]); e = (1 + sqrt5(p)) * pow(2, -1, p) % p
    # L3: does 3 divide the order of e?
    n = p - 1
    while n % 3 == 0: n //= 3
    three = pow(e, n, p) != 1
    okk = (k in "UN" and h <= 512) if three else (k in "CAN")
    t3[(three, k)] += 1
    if not okk: bad3.append((p, k, h, three))
    # L5: p = 1 mod 4 and (phi/p)(b/p) = -1  =>  never
    if p % 4 == 1:
        le = 1 if pow(e, (p - 1) // 2, p) == 1 else -1; lb = 1
        for q in Q: lb *= 1 if pow(p % q, (q - 1) // 2, q) == 1 else -1
        t5[(le * lb, k)] += 1
        if le * lb == -1 and k != "N": bad5.append((p, k, h))
print(f"L3 member law.  3 divides the order of phi: kinds {dict(sorted((k, v) for (th, k), v in t3.items() if th))}; 3 does not: kinds {dict(sorted((k, v) for (th, k), v in t3.items() if not th))}")
print(f"   exceptions: {len(bad3)}: {say(not bad3)}  {bad3[:8]}")
print(f"L5 never law, primes 1 mod 4.  (phi/p)(b/p) = -1: kinds {dict(sorted((k, v) for (s, k), v in t5.items() if s == -1))}; = +1: kinds {dict(sorted((k, v) for (s, k), v in t5.items() if s == 1))}")
print(f"   exceptions: {len(bad5)}: {say(not bad5)}  {bad5[:8]}")
