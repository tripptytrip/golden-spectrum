"""LOOK (raw data first, nothing registered yet): for the primes up to 30,000 whose rule has a dial of size 2, which
switches does the dial read?  Compare with whether p is a square modulo each of the ten factors of b."""
import csv
import rebuild as R
S = R.sources(); st = [R.terms(s["v"]) for s in S]
leg = lambda a, p: 1 if pow(a % p, (p - 1) // 2, p) == 1 else -1


def parity_masks(ans):
    """all masks b (as 9-bit integers) with b.s constant on the yes-inputs, by elimination over the two-element field"""
    pos = [S[i]["mask"] for i, a in enumerate(ans) if a]; basis = []                     # span of the differences
    for m in pos[1:]:
        v = m ^ pos[0]
        for b in basis: v = min(v, v ^ b)
        if v: basis.append(v)
    out = [b for b in range(1, 512) if all(bin(b & v).count("1") % 2 == 0 for v in basis)]
    return out, pos[0]


if __name__ == "__main__":
    rows = [r for r in csv.DictReader(open("census-to-30000.csv")) if r["dials"] == "2"]
    print(f"{len(rows)} primes up to 30,000 with a dial of size 2")
    print("prime kind hits eq | switches read by the dial (1-9) | p is a NON-square modulo 11 19 29 31 41 59 61 71 79 | 89 | agree")
    agree = 0; one = 0
    for r in rows:
        p = int(r["prime"]); ans = R.answers(p, st); masks, first = parity_masks(ans)
        non = "".join("1" if leg(p, q) == -1 else "0" for q in R.Q)
        if len(masks) == 1:
            one += 1; b = "".join(str(masks[0] >> j & 1) for j in range(9)); ok = b == non[:9]; agree += ok
            print(f"{p:6d} {r['kind']} {int(r['hits']):4d} {r['equalities']} | {b} | {non[:9]} | {non[9]} | {'yes' if ok else 'NO'}   p mod 8 = {p % 8}, p mod 5 = {p % 5}")
        else:
            print(f"{p:6d} {r['kind']} {int(r['hits']):4d} {r['equalities']} | {len(masks)} parity relations hold on the yes-inputs | {non[:9]} | {non[9]} |")
    print(f"\nprimes with exactly one parity relation: {one}; the switches read equal the non-square pattern in {agree} of them")
