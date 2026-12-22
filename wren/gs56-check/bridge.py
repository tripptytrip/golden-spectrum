"""Bridge test: a prime's full pattern computed from the prime alone, against the pattern Rowan recorded for it.

Rowan's side (golden-spectrum GS55, data/complete.txt, read only): for ten factors, each of the 59,049 = 3^10
possible one-third patterns with a witness prime.  A pattern is a word of ten coefficients modulo 3 (the selected
member is a linear form in the ten signs, the last sign fixed positive); the file gives the word as a base-three
integer, coefficients read from left to right.

My side (digit-maps/rings): for a prime p = 1 mod 9 with phi a cube modulo p, take a square root s of 5, e = (1+s)/2,
gamma_i = image of the i-th generator over the image of its conjugate, one cube root of unity W, and indices
    E   = index of e^((p-1)/9),        k_i = index of gamma_i^((p-1)/3)      (i = 1..10).
Claim: the word is (E*k_1, ..., E*k_10) modulo 3.  About a dozen modular powers; no sequence, no answer column.
Run: python bridge.py"""
import sys
import math
import random
import cypari2
sys.path.insert(0, "../rings")
import rebuild as R
import criterion as C
import look_parity as L
pari = cypari2.Pari()
import os; FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "gs55", "data", "complete.txt")


def word_from_prime(p):
    if p % 9 != 1 or p % 5 not in (1, 4): return None
    s, e, gam = C.setup(p)
    if pow(e, (p - 1) // 3, p) != 1: return None
    W = int(pari(f"lift(znprimroot({p})^(({p}-1)/3))")); idx = {1: 0, W: 1, W * W % p: 2}
    E = idx[pow(e, (p - 1) // 9, p)]
    if E == 0: return None
    return [E * idx[pow(g, (p - 1) // 3, p)] % 3 for g in gam]


def word_from_column(p):
    """the same word read off the full answer column (formula of results-criterion.md), or None if the prime does not accept exactly one member per switch pattern"""
    col = C.column(p); sel = []
    for m in range(512):
        us = [u for u in range(3) if col[3 * m + u]]
        if len(us) != 1: return None
        sel.append(us[0])
    # linear form in the ten signs sigma_i = +1 (bit 0) or -1 (bit 1), sigma_10 = +1:  u = sum a_i sigma_i
    a = [0] * 10
    for i in range(9): a[i] = ((sel[0] - sel[1 << i]) * 2) % 3            # u(0) - u(bit i) = 2 a_i
    a[9] = (sel[0] - sum(a[:9])) % 3
    ok = all((sum(a[i] * (1 - 2 * ((m >> i) & 1)) for i in range(9)) + a[9]) % 3 == sel[m] for m in range(512))
    return a if ok else "not linear"


if __name__ == "__main__":
    rows = [l.split() for l in open(FILE)]; ten = [(int(c), int(p)) for d, c, p in rows if d == "10"]; print(f"ten-factor witnesses in Rowan's file: {len(ten)}; distinct codes {len({c for c, p in ten})}")
    digits = lambda c: [(c // 3 ** (9 - i)) % 3 for i in range(10)]         # coefficients left to right, most significant first
    same = neg = none = 0; other = []
    for c, p in ten:
        w = word_from_prime(p)
        if w is None: none += 1; continue
        d = digits(c)
        if w == d: same += 1
        elif [(-x) % 3 for x in w] == d: neg += 1
        else: other.append((c, p, w, d))
    print(f"word from the prime alone (E*k_i) equals Rowan's recorded word: {same} of {len(ten)}; equals its negative: {neg}; prime outside my conditions: {none}; anything else: {len(other)}")
    for x in other[:5]: print("   ", x)
    rng = random.Random(3); sample = rng.sample(ten, 400); agree = 0; bad = []
    for c, p in sample:
        wc = word_from_column(p)
        if wc == digits(c): agree += 1
        else: bad.append((c, p, wc))
    print(f"check on 400 of them with the full answer column: the column accepts one member per pattern, linearly in the signs, with Rowan's word: {agree} of 400  {bad[:3]}")
