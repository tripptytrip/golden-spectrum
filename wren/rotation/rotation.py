"""The registered test of predictions.md.   Run: python rotation.py"""
import os, sys, math, itertools, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for rel in ("../gs59-bridge", "../gs59-decoder", "../members", "../folds"): sys.path.insert(0, os.path.join(HERE, rel))
import bridge
import members as MB
import best as B
import kinds as K
say = lambda v: "held" if v else "FAILED"
D = 4; GROUPS = K.groups_of(D); ANCHOR = 0; FLIPS = [1 << i for i in range(D - 1)]; REP = 2 ** (D - 1) - 1


def resp(p, lg, E, L):
    Ysw = [sum(int(e) * int(y) for e, y in zip(row, lg[1:1 + D])) for row in E]; X = lg[0]; N = (p - 1) // 2; G = math.gcd(N, 2 * L * X); out = []
    for s in GROUPS:
        sm = sum(si * y for si, y in zip(s, Ysw)); out.append([u for u in range(L) if ((L + 2 * u) * X + L * sm) % G == 0])
    return out


def word_of(u, L):
    h = pow(2, -1, L); return [((u[ANCHOR] - u[f]) * h) % L for f in FLIPS] + [((u[ANCHOR] + u[REP]) * h) % L]


def embed(M):
    E = [[int(i == j) for j in range(D)] for i in range(D)]
    for i, row in enumerate(M):
        for j, v in enumerate(row): E[i][j] = v
    return E


if __name__ == "__main__":
    Q9, _ = bridge.read("primes9.txt"); base = [bridge.generator(q) for q in Q9[:D]]
    rot2 = lambda a, b: [[a, b], [-b, a]]
    cats = {"none": embed([[1]]), "(1,1) 45.0": embed(rot2(1, 1)), "(2,1) 26.6": embed(rot2(2, 1)), "(4,1) 14.0": embed(rot2(4, 1)), "(1,2) 63.4": embed(rot2(1, 2)), "(1,3) 71.6": embed(rot2(1, 3)),
            "3D 70.5": embed([[2, 2, 1], [-2, 1, 2], [1, -2, 2]])}
    primes = [p for p in B.sieve(600000) if p > 5 and p % 5 in (1, 4) and p not in Q9]; logs = {}
    for p in primes:
        lg = B.logs_full(p, base)
        if lg is not None: logs[p] = lg
    print(f"split primes with logarithms below 600,000: {len(logs):,}", flush=True)
    # V0
    agree = tot = 0
    for name, E in cats.items():
        els = [K.element(base, row) for row in E]
        for L in (3, 5):
            for p in [p for p in logs if p < 8000]:
                tot += 1; agree += resp(p, logs[p], E, L) == [sorted(a) for a in MB.answers(p, els, L, GROUPS)]
    v0 = agree == tot; print(f"V0 criterion against the recurrence itself: {agree} of {tot}: {say(v0)}", flush=True)
    # measure
    words = {}; full = {}; q1_ok = q1_n = 0
    for name, E in cats.items():
        for L in (3, 5):
            W = {}; R = {}
            for p, lg in logs.items():
                r = resp(p, lg, E, L); R[p] = r
                if all(len(a) == 1 for a in r):
                    w = word_of([a[0] for a in r], L); W[p] = w; wb, k = MB.word_from_prime(p, base, L)
                    if wb is not None and k is not None and k <= 1:
                        q1_n += 1; q1_ok += w == [sum(int(e) * x for e, x in zip(row, wb)) % L for row in E]
            words[(name, L)] = W; full[(name, L)] = R
    print(f"Q1 measured word = rotation of the word from the prime alone: {q1_ok:,} of {q1_n:,} (covering prime, catalogue, member count) cases: {say(q1_ok == q1_n and q1_n > 0)}", flush=True)
    # Q2
    def related(A, Bn, J):
        WA, WB = words[(A, 3)], words[(Bn, 3)]; both = [p for p in WA if p in WB]; ok = sum(WA[p][:2] == [(J[0][0] * WB[p][0] + J[0][1] * WB[p][1]) % 3, (J[1][0] * WB[p][0] + J[1][1] * WB[p][1]) % 3] and WA[p][2:] == WB[p][2:] for p in both); return ok, len(both)
    I2 = [[1, 0], [0, 1]]; inv45 = [[2, 1], [2, 2]]                      # inverse of [[1,1],[-1,1]] modulo 3
    def Jfor(M): return [[sum(M[i][k] * inv45[k][j] for k in range(2)) % 3 for j in range(2)] for i in range(2)]
    J21, J12 = Jfor(rot2(2, 1)), Jfor(rot2(1, 2)); signed = lambda J: sorted(sorted(min(x, 3 - x) for x in row) for row in J) == [[0, 1], [0, 1]]
    a = related("(1,3) 71.6", "none", I2); b = related("(4,1) 14.0", "(1,1) 45.0", I2); c = related("(2,1) 26.6", "(1,1) 45.0", J21); d = related("(1,2) 63.4", "(1,1) 45.0", J12)
    differ = sum(full[("(4,1) 14.0", 3)][p] != full[("(1,1) 45.0", 3)][p] for p in logs); differ_cov = sum(full[("(4,1) 14.0", 3)][p] != full[("(1,1) 45.0", 3)][p] for p in logs if p in words[("(4,1) 14.0", 3)] and p in words[("(1,1) 45.0", 3)])
    q2 = all(x[0] == x[1] and x[1] > 0 for x in (a, b, c, d)) and signed(J21) and signed(J12) and differ >= 20 and differ_cov == 0
    print(f"Q2 three members: (1,3) same as no rotation for {a[0]} of {a[1]} primes covering both; (4,1) same as (1,1) for {b[0]} of {b[1]}; (2,1) is (1,1) with the two switches swapped by {J21} for {c[0]} of {c[1]}; (1,2) by {J12} for {d[0]} of {d[1]}; primes of any kind that tell (4,1) from (1,1): {differ} (of which covering both: {differ_cov}): {say(q2)}", flush=True)
    # Q3, Q4
    rank = {key: B.rank_mod(list(W.values()), key[1]) for key, W in words.items()}; want3 = {n: 4 for n in cats if n != "3D 70.5"}; want5 = {"none": 4, "(1,1) 45.0": 4, "(4,1) 14.0": 4, "(2,1) 26.6": 3, "(1,2) 63.4": 3, "(1,3) 71.6": 3}
    for name in cats: print(f"   {name:11s} covering primes: three members {len(words[(name, 3)]):5d}, rank {rank[(name, 3)]}; five members {len(words[(name, 5)]):5d}, rank {rank[(name, 5)]}")
    q3 = all(rank[(n, 3)] == v for n, v in want3.items()) and all(rank[(n, 5)] == v for n, v in want5.items()); print(f"Q3 in the plane three members never fold, five can: {say(q3)}", flush=True)
    U = np.array([[a[0] for a in full[("3D 70.5", 3)][p]] for p in words[("3D 70.5", 3)]]); cls = collections.defaultdict(list)
    for g in range(len(GROUPS)): cls[U[:, g].tobytes()].append(g)
    sizes = sorted(len(v) for v in cls.values()); q4 = rank[("3D 70.5", 3)] == 2 and sizes == [2, 3, 3] and rank[("3D 70.5", 5)] == 4
    print(f"Q4 three-dimensional rotation: three members rank {rank[('3D 70.5', 3)]}, groups seen as classes of sizes {sizes} ({[[''.join('+' if x == 1 else '-' for x in GROUPS[g]) for g in v] for v in cls.values()]}); five members rank {rank[('3D 70.5', 5)]}: {say(q4)}", flush=True)
    # Q5
    distinct = {name: K.truth_pairs([K.element(base, row) for row in E], GROUPS)[1] for name, E in cats.items()}; print(f"Q5 distinct groups by exact starting numbers: {distinct}: {say(all(v == 8 for v in distinct.values()))}", flush=True)
    # look: the dial angle of a partial fold (gap 6 along factor 1, as in folds/kinds.py, squared version)
    E = embed([[1, 0, 0], [0, 1, 0], [0, 0, 1]]); E[3] = [2, 1, 0, 0]; ga, gb = GROUPS.index([1, -1, 1, 1]), GROUPS.index([1, -1, -1, 1]); turns = collections.Counter(); sep = 0
    for p, lg in logs.items():
        Ysw = [sum(int(e) * int(y) for e, y in zip(row, lg[1:1 + D])) for row in E]; X = lg[0]; N = (p - 1) // 2; G = math.gcd(N, 6 * X); r = resp(p, lg, E, 3)
        if sorted((-u) % 3 for u in r[ga]) != r[gb]: sep += 1; g = G // math.gcd(G, 18 * lg[1]); turns[g] += 1
    top = sorted(turns.items(), key=lambda kv: -kv[1])[:10]
    print(f"look: partial fold with gap 6 (three base switches and one tied as (switch 1)^2 x switch 2; the pair of groups that covering primes cannot separate): {sep} primes separate the pair. On each such prime's dial the two settings sit a fraction 1/g of a turn apart (or a multiple of it); most common g with counts: {top}; a half turn (g = 2): {turns[2]}, a quarter turn (g = 4): {turns[4]}, an eighth (g = 8): {turns[8]}, a third (g = 3): {turns[3]}")
