"""Ring research, step 0: rebuild the raw object with my own code and check the team's tables against it.

The raw object (golden-spectrum GS14): 1,536 number sequences ("sources").  A source is named by nine on/off
switches and a member 0, 1, 2.  Every sequence obeys u(n+2) = 18 u(n+1) - u(n).  For a test prime p the answer
for a source is yes if p divides at least one term.

Mine, not theirs: the generator below is written from the recipe in GS14's text; the answers come from the
orbit of the zero line (ratios u(n)/u(n+1) modulo p), with no window lengths taken from anyone; the ring of a
prime comes from the Smith form of the differences of its yes-inputs (PARI).
Checked against: gs14/catalog.csv (the sources) and gs35/census.parquet (kind, hits, equalities, dials, first)
for every prime up to 30,000.   Run: python rebuild.py"""
import csv
import math
import sys
import cypari2
pari = cypari2.Pari()
import os; GS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
Q = (11, 19, 29, 31, 41, 59, 61, 71, 79, 89)
G = ((3, 2), (1, 2), (7, 2), (6, 1), (11, 4), (8, 1), (9, 2), (3, 4), (1, 4), (13, 4))      # x + y*sqrt(5) of norm +-q
LIMIT = 30000


def mul(v, w): return v[0] * w[0] + 5 * v[1] * w[1], v[0] * w[1] + v[1] * w[0]


def reduce_start(t, w):
    while t * w < 0:
        t, w = 2 * t + 5 * w, t + 2 * w
    t, w = abs(t), abs(w)
    while 2 * w < t and 2 * t < 5 * w:
        t, w = 5 * w - 2 * t, t - 2 * w
    return (t, w), (abs(2 * t - 5 * w), abs(t - 2 * w))


def U(v): return v[0] ** 2 + 5 * v[0] * v[1] + 5 * v[1] ** 2
def terms(v): return U(v), U(mul((2, 1), v))


def sources():
    assert all(abs(x * x - 5 * y * y) == q for q, (x, y) in zip(Q, G))
    out = []
    for mask in range(512):
        v = (1, 0)
        for i, (x, y) in enumerate(G):
            v = mul(v, (x, -y if mask >> i & 1 else y))
        v = mul(mul(v, v), v)
        for unit, z in enumerate(((1, 0), (1, 1), (3, 1))):
            a, b = reduce_start(*mul(v, z)); out.append({"id": 3 * mask + unit + 1, "mask": mask, "unit": unit, "v": a, "mirror": b})
    return out


def zero_ratios(p):
    """ratios u(n)/u(n+1) modulo p along every sequence that contains a zero; p stands for 'u(n+1) = 0'"""
    seen = set(); r = 0
    while r not in seen:
        seen.add(r)
        if r == p: r = 0                                     # (x, 0) -> (0, -x)
        else:
            d = (18 - r) % p; r = p if d == 0 else pow(d, -1, p)
    return seen


def answers(p, states):
    Z = zero_ratios(p); out = []
    for a, b in states:
        a %= p; b %= p
        out.append(1 if a == 0 else 0 if b == 0 and p not in Z else 1 if (p if b == 0 else a * pow(b, -1, p) % p) in Z else 0)
    return out


def ring(ans, X):
    """kind, hits, number of exact equalities, dial sizes, first yes id  (GS35's description)"""
    pos = [i for i, a in enumerate(ans) if a]; hits = len(pos)
    if hits == 0: return "N", 0, 0, "", 0
    if hits == len(ans): return "A", hits, 0, "", 1
    member_matters = any(len({ans[3 * m + u] for u in range(3)}) > 1 for m in range(512))
    a = X[pos[0]]; rows = [[x - y for x, y in zip(X[i], a)] for i in pos[1:]]
    if not rows: return ("U" if member_matters else "C"), hits, 10, "", pos[0] + 1
    snf = sorted(int(x) for x in pari.matrix(len(rows), 10, [x for r in rows for x in r]).matsnf())
    snf = snf[-10:] if len(snf) > 10 else snf; zeros = sum(1 for x in snf if x == 0) + (10 - len(snf))
    return ("U" if member_matters else "C"), hits, zeros, " ".join(str(x) for x in snf if x > 1), pos[0] + 1


if __name__ == "__main__":
    S = sources(); ok = 0
    with open(f"{GS}/gs55/inputs/catalog.csv") as f:
        cat = {int(r["id"]): r for r in csv.DictReader(f)}
    for s in S:
        c = cat[s["id"]]; ok += (int(c["mask"]), int(c["unit"]), int(c["t"]), int(c["w"]), int(c["reflected_t"]), int(c["reflected_w"])) == (s["mask"], s["unit"], *s["v"], *s["mirror"])
    print(f"1. sources: {len(S)} built; identical to the team's catalogue (mask, member, both starts): {ok} of {len(cat)}")
    norms = {abs(s["v"][0] ** 2 - 5 * s["v"][1] ** 2) // math.prod(Q) ** 3 for s in S}; print(f"   norms of the starts, as multiples of b^3: {sorted(norms)}")
    st = [terms(s["v"]) for s in S]; rec = sum(U(mul((9, 4), s["v"])) == 18 * b - a for s, (a, b) in zip(S, st)); print(f"   third term equals 18 x second - first: {rec} of {len(S)}")
    fixed = (401, 761, 809, 1049, 1361, 1721, 3121, 4001, 6761, 40519, 50311); cols = [answers(p, st) for p in fixed]
    okf = sum("".join(str(c[i]) for c in cols) == cat[s["id"]]["fixed"] for i, s in enumerate(S)); print(f"   answers at the team's eleven fixed primes equal their recorded bit strings: {okf} of {len(S)}")
    mir = [terms(s["mirror"]) for s in S]; same = sum(answers(p, st) == answers(p, mir) for p in fixed + (199, 211, 229)); print(f"   a source and its mirror give the same answers: {same} of {len(fixed) + 3} primes tried")

    X = [[(s["mask"] >> j) & 1 for j in range(9)] + [s["unit"]] for s in S]
    theirs = None                                            # the GS35 census is not in this repository; set GS35_CENSUS_CSV to compare
    if os.path.exists(os.environ.get("GS35_CENSUS_CSV", "")):
        with open(os.environ["GS35_CENSUS_CSV"]) as f:
            theirs = {int(r["prime"]): r for r in csv.DictReader(f)}
    primes = [p for p in range(2, LIMIT + 1) if all(p % d for d in range(2, int(p ** .5) + 1))]; mine = {}; diff = []
    for p in primes:
        mine[p] = ring(answers(p, st), X)
        if theirs is None: continue
        t = theirs[p]
        if (t["kind"], int(t["hits"]), int(t["equalities"]), t["dials"].replace(",", " ").strip(), int(t["first"])) != mine[p]:
            diff.append((p, mine[p], dict(t)))
    print(f"2. census of the {len(primes)} primes up to {LIMIT:,}: rows identical to the team's (kind, hits, equalities, dials, first yes): {len(primes) - len(diff)} of {len(primes)}" if theirs is not None else f"2. census of the {len(primes)} primes up to {LIMIT:,}: computed; the team's census is not in this repository, comparison skipped (my recorded comparison is rebuild.txt)")
    for d in diff[:8]: print("   DIFFERENT:", d)
    with open("census-to-30000.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["prime", "kind", "hits", "equalities", "dials", "first"]); [w.writerow([p, *mine[p]]) for p in primes]
    kinds = {k: sum(1 for v in mine.values() if v[0] == k) for k in "NACU"}; print(f"   never {kinds['N']}, always {kinds['A']}, varies and member does not matter {kinds['C']}, varies and member matters {kinds['U']}")
    sizes = {}
    for p, v in mine.items():
        for d in v[3].split(): sizes.setdefault(int(d), []).append(p)
    print("   dial sizes seen (size: primes, first): " + ", ".join(f"{m}: {len(ps)}, {ps[0]}" for m, ps in sorted(sizes.items())))
