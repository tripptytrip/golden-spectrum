"""Test of predictions-parity.md on fresh primes: 30,000 < p <= 300,000 with p = 1 mod 8 and p = +-1 mod 5
(every even-dial prime up to 30,000 is of this kind, and GS38 proves it must be).  For each: the full answer
column by my own method, its ring by the Smith form, the parity relations on its yes-inputs, and the pattern
of factors of b at which p is not a square.   Run: python fresh_parity.py"""
import csv
import collections
import rebuild as R
import look_parity as L
LO, HI = 30000, 300000
X = [[(s["mask"] >> j) & 1 for j in range(9)] + [s["unit"]] for s in L.S]
primes = [p for p in range(LO + 1, HI + 1) if p % 8 == 1 and p % 5 in (1, 4) and all(p % d for d in range(3, int(p ** .5) + 1, 2))]
print(f"{len(primes)} candidate primes", flush=True); out = []; sizes = collections.Counter(); e1 = e_all = 0; counts = collections.Counter(); one = 0; bad = []
with open("fresh-parity.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["prime", "kind", "hits", "equalities", "dials", "parity_relations", "non_square_nine", "non_square_tenth", "pattern_is_a_relation"])
    for n, p in enumerate(primes):
        ans = R.answers(p, L.st); kind, hits, eq, dials, first = R.ring(ans, X); non9 = sum((1 << j) for j, q in enumerate(R.Q[:9]) if L.leg(p, q) == -1); non10 = int(L.leg(p, R.Q[9]) == -1)
        masks = L.parity_masks(ans)[0] if kind in "CU" else []; isrel = non9 in masks
        w.writerow([p, kind, hits, eq, dials, len(masks), format(non9, "09b")[::-1], non10, int(isrel)])
        if dials and int(dials.split()[0]) % 2 == 0:
            e_all += 1; e1 += isrel; sizes[dials] += 1; counts[bin(non9).count("1") + non10] += 1; one += len(masks) == 1
            if not isrel: bad.append((p, dials, len(masks)))
        if n % 400 == 399: print(f"   {n + 1} primes done (to {p})", flush=True)
say = lambda v: "held" if v else "FAILED"
print(f"\neven-dial primes in the fresh range: {e_all}; by dial size: {sorted(sizes.items(), key=lambda kv: int(kv[0].split()[0]))}")
print(f"with exactly one parity relation: {one}")
print(f"E1 the non-square pattern is a parity relation of the yes-inputs: {e1} of {e_all}: {say(e1 == e_all and e_all > 0)}" + (f"   exceptions {bad[:6]}" if bad else ""))
print(f"   number of the ten factors at which p is a non-square: {sorted(counts.items())}")
print(f"E2 that number is always even and never 0 or 2: {say(all(k % 2 == 0 and k >= 4 for k in counts))}")
