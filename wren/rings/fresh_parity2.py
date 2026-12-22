"""Test of predictions-parity2.md on a second fresh range: 300,000 < p <= 450,000, p = 1 mod 8, p = +-1 mod 5.
Same computation as fresh_parity.py, plus whether the golden ratio is a square modulo p.   Run: python fresh_parity2.py"""
import csv
import collections
import cypari2
import rebuild as R
import look_parity as L
pari = cypari2.Pari(); LO, HI = 300000, 450000


def phi_square(p):
    s = int(pari(f"lift(sqrt(Mod(5,{p})))")); return pow((1 + s) * pow(2, -1, p) % p, (p - 1) // 2, p) == 1


if __name__ == "__main__":
    X = [[(s["mask"] >> j) & 1 for j in range(9)] + [s["unit"]] for s in L.S]
    primes = [p for p in range(LO + 1, HI + 1) if p % 8 == 1 and p % 5 in (1, 4) and all(p % d for d in range(3, int(p ** .5) + 1, 2))]
    print(f"{len(primes)} candidate primes", flush=True); tab = collections.Counter(); ex = []
    with open("fresh-parity2.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["prime", "kind", "hits", "equalities", "dials", "parity_relations", "non_square_nine", "non_square_tenth", "pattern_is_a_relation", "phi_is_a_square"])
        for n, p in enumerate(primes):
            ans = R.answers(p, L.st); kind, hits, eq, dials, first = R.ring(ans, X); non9 = sum((1 << j) for j, q in enumerate(R.Q[:9]) if L.leg(p, q) == -1); non10 = int(L.leg(p, R.Q[9]) == -1)
            masks = L.parity_masks(ans)[0] if kind in "CU" else []; rel = non9 in masks; sq = phi_square(p)
            w.writerow([p, kind, hits, eq, dials, len(masks), format(non9, "09b")[::-1], non10, int(rel), int(sq)])
            if kind in "CU" and non9:
                tab[(sq, rel)] += 1
                if sq != rel: ex.append((p, kind, dials, eq, hits))
            if n % 300 == 299: print(f"   {n + 1} primes done (to {p})", flush=True)
    say = lambda v: "held" if v else "FAILED"; a, b = tab[(True, True)], tab[(True, False)]; c, d = tab[(False, True)], tab[(False, False)]
    print(f"\nprimes with varying answers and a non-empty pattern: {a + b + c + d}")
    print(f"E3 golden ratio a square: the pattern is a parity relation in {a} of {a + b}: {say(b == 0 and a > 0)}")
    print(f"E4 golden ratio not a square: the pattern is a relation in {c} of {c + d} (under 3% predicted): {say(c + d > 0 and c / (c + d) < 0.03)}")
    print("cases where the two disagree (prime, kind, dials, equalities, hits):", ex[:10])
