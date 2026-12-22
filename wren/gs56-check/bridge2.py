"""Bridge test, the two registered checks of predictions-bridge.md.   Run: python bridge2.py"""
import sys
import math
import cypari2
sys.path.insert(0, "../rings")
import rebuild as R
import look_parity as L
pari = cypari2.Pari()
import os; FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "gs55", "data", "complete.txt")


def generator(q):
    y = 1
    while True:
        for sg in (1, -1):
            x2 = 5 * y * y + sg * q
            if x2 > 0 and math.isqrt(x2) ** 2 == x2: return math.isqrt(x2), y
        y += 1


def word_from_prime(p, G):
    """(E*k_i) modulo 3, or a string naming the condition that fails"""
    if p % 9 != 1: return "not 1 mod 9"
    if p % 5 not in (1, 4): return "not +-1 mod 5"
    s = int(pari(f"lift(sqrt(Mod(5,{p})))")); e = (1 + s) * pow(2, -1, p) % p
    if pow(e, (p - 1) // 3, p) != 1: return "phi not a cube"
    W = int(pari(f"lift(znprimroot({p})^(({p}-1)/3))")); idx = {1: 0, W: 1, W * W % p: 2}; E = idx[pow(e, (p - 1) // 9, p)]
    if E == 0: return "phi a ninth power"
    img = lambda x, y: (x + y * s) % p
    return [E * idx[pow(img(x, y) * pow(img(x, -y), -1, p) % p, (p - 1) // 3, p)] % 3 for x, y in G]


def word_from_answers(col):
    """the word read off a full column of 1,536 answers (index 3*mask + member), or a string saying what is wrong"""
    sel = []
    for m in range(512):
        us = [u for u in range(3) if col[3 * m + u]]
        if len(us) != 1: return "not one member per pattern"
        sel.append(us[0])
    a = [0] * 10
    for i in range(9): a[i] = ((sel[0] - sel[1 << i]) * 2) % 3
    a[9] = (sel[0] - sum(a[:9])) % 3
    if any((sum(a[i] * (1 - 2 * ((m >> i) & 1)) for i in range(9)) + a[9]) % 3 != sel[m] for m in range(512)): return "not a sum of one term per sign"
    return a


if __name__ == "__main__":
    say = lambda v: "held" if v else "FAILED"
    rows = [l.split() for l in open(FILE)]; digits = lambda c, d: [(c // 3 ** (d - 1 - i)) % 3 for i in range(d)]
    assert [(L.S[i]["mask"], L.S[i]["unit"]) for i in range(1536)] == [(m, u) for m in range(512) for u in range(3)]
    # P1
    ten = sorted((int(p), int(c)) for d, c, p in rows if d == "10" and int(p) < 400000); one = lin = rec = alone = 0; bad = []
    for n, (p, c) in enumerate(ten):
        w = word_from_answers(R.answers(p, L.st)); one += w != "not one member per pattern"; lin += isinstance(w, list)
        r = w == digits(c, 10); a = w == word_from_prime(p, R.G); rec += r; alone += a
        if not (r and a): bad.append((p, w))
        if n % 100 == 99: print(f"   P1: {n + 1} primes done", flush=True)
    print(f"P1 ten-factor witnesses below 400,000, answers from the recurrence itself: {len(ten)} primes; one member per pattern {one}; a sum of one term per sign {lin}; word equals Rowan's {rec}; equals the word from the prime alone {alone}: {say(len(ten) == 379 and one == lin == rec == alone == len(ten))}", flush=True)
    for x in bad[:5]: print("   ", x)
    # P2
    Q8 = (101, 109, 131, 139, 149, 151, 179, 181); G8 = [generator(q) for q in Q8]; assert all(abs(x * x - 5 * y * y) == q for q, (x, y) in zip(Q8, G8))
    print("P2 my generators for", ", ".join(f"{q}: {x}+{y}r5" for q, (x, y) in zip(Q8, G8)))
    eight = sorted((int(p), int(c)) for d, c, p in rows if d == "8"); words = [(p, digits(c, 8), word_from_prime(p, G8)) for p, c in eight]
    outside = [(p, w) for p, d, w in words if isinstance(w, str)]; fit, rest = words[:30], words[30:]; signs = []; consistent = True
    for i in range(8):
        opts = [sg for sg in (1, 2) if all(isinstance(w, list) and sg * w[i] % 3 == d[i] for p, d, w in fit)]
        seen = any(isinstance(w, list) and w[i] for p, d, w in fit)
        if len(opts) != 1 or not seen: consistent = False; signs.append(None)
        else: signs.append(opts[0])
    print(f"   (a) eight signs fixed on the 30 smallest witnesses (primes {fit[0][0]} to {fit[-1][0]}): {['+' if x == 1 else '-' if x == 2 else '?' for x in signs]}; consistent: {consistent}")
    good = sum(isinstance(w, list) and consistent and [sg * x % 3 for sg, x in zip(signs, w)] == d for p, d, w in rest) if consistent else 0
    print(f"   (b) with those signs, word from the prime alone equals Rowan's recorded word: {good} of {len(rest)} remaining witnesses")
    print(f"   (c) witnesses outside my conditions: {len(outside)} of {len(words)}  {outside[:3]}")
    print(f"P2: {say(len(words) == 6561 and consistent and good == len(rest) and not outside)}")
