"""The small check of predictions.md.   Run: python folds.py"""
import os, sys, itertools, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for rel in ("../gs59-bridge", "../gs59-decoder"): sys.path.insert(0, os.path.join(HERE, rel))
import bridge
from decoder import reduce3
say = lambda v: "held" if v else "FAILED"
mul = lambda a, b: (a[0] * b[0] + 5 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def groups(d): return [[-1 if (x >> i) & 1 else 1 for i in range(d - 1)] + [1] for x in range(2 ** (d - 1))]
def dist_stats(d):
    G = groups(d); A = np.array(G); unf = (A[:, None, :] != A[None, :, :]).sum(axis=2); fol = np.minimum(unf, d - unf); return int(unf.max()), int(fol.max()), float(fol[np.triu_indices(len(G), 1)].mean())


if __name__ == "__main__":
    Q, rows = bridge.read("primes9.txt"); PIS = [bridge.generator(q) for q in Q]; d = len(Q); print("factors", Q)
    # A
    full = np.array(list(itertools.product((1, -1), repeat=d))); unfolded_max = int((full[:, None, :] != full[None, :, :]).sum(axis=2).max()); _, fmax, fmean = dist_stats(d)
    print(f"A  nine switches: {2 ** d} settings, {2 ** (d - 1)} groups; greatest distance unfolded {unfolded_max}, folded {fmax} (mean folded distance {fmean:.2f}): {say(unfolded_max == 9 and fmax == 4)}")
    # B
    isprime = lambda n: n > 1 and all(n % q for q in range(2, int(n ** .5) + 1)); words = []
    for p in range(7, 200000):
        if p % 5 in (1, 4) and (p - 1) % 3 == 0 and isprime(p) and p not in Q:
            w, k = bridge.word_from_prime(p, PIS)
            if isinstance(w, list) and any(w): words.append(w)
    W = np.array(words); rk = len(reduce3(W)[1]); G = np.array(groups(d)); cols = (W @ G.T) % 3; alike = len(G) - len({c.tobytes() for c in cols.T.astype(np.int8)})
    print(f"B  primes below 200,000 with a non-zero full word (from the prime alone): {len(words)}; rank modulo 3: {rk}; groups answered alike by all of them: {alike}: {say(rk == 9 and alike == 0)}")
    # C
    PIS10 = PIS + [mul(PIS[0], PIS[1])]; G10 = groups(10); print(f"C  tenth switch = product of the generators of {Q[0]} and {Q[1]}: {PIS10[-1]}")
    def start(s):
        z = (1, 0)
        for (t, r), si in zip(PIS10, s): z = mul(z, (t, r if si == 1 else -r))
        return z
    canon = lambda z: min([(z[0], z[1]), (-z[0], -z[1]), (z[0], -z[1]), (-z[0], z[1])])           # a number, its negative and their conjugates name the same group
    cls = collections.defaultdict(list)
    for gi, s in enumerate(G10): cls[canon(start(s))].append(gi)
    pairs = [v for v in cls.values() if len(v) == 2]; flips = collections.Counter()
    for a, b in pairs:
        diff = tuple(i + 1 for i in range(10) if G10[a][i] != G10[b][i]); alt = tuple(i + 1 for i in range(10) if G10[a][i] == G10[b][i]); flips[min(diff, alt, key=len)] += 1
    c1 = len(cls) == 448 and len(pairs) == 64 and all(len(v) <= 2 for v in cls.values())
    print(f"   (1) distinct groups {len(cls)} of {len(G10)}; pairs with exactly the same starting numbers: {len(pairs)}; switches in which the two settings of a pair differ (shorter way round): {dict(flips)}: {say(c1)}")
    cover = []; c2 = c3 = True; anchor = G10.index([1] * 10); flip = [G10.index([-1 if j == i else 1 for j in range(10)]) for i in range(9)]; last = G10.index([-1] * 9 + [1]); table = []
    for p in range(7, 9000):
        if not (p % 5 in (1, 4) and (p - 1) % 3 == 0 and isprime(p)) or p in Q: continue
        ans, deg = bridge.answers_from_recurrence(p, PIS10, G10)
        if deg or any(len(a) != 1 for a in ans): continue
        u = [a[0] for a in ans]; w = [(2 * (u[anchor] - u[f])) % 3 for f in flip] + [(2 * (u[anchor] + u[last])) % 3]; cover.append(p); table.append(u)
        c2 &= w[9] == (w[0] + w[1]) % 3; c3 &= all(u[a] == u[b] for a, b in pairs)
    T = np.array(table); rk10 = len(reduce3((T[1:] - T[0]) % 3)[1]) if len(T) > 1 else 0
    print(f"   primes below 9,000 giving exactly one member in all 512 groups (from the recurrence): {len(cover)}, first few {cover[:8]}")
    print(f"   (2) tenth coefficient = first + second for every such prime: {c2}: {say(c2 and len(cover) >= 5)}")
    print(f"   (3) both settings of every pair answered alike by every such prime: {c3}: {say(c3 and len(cover) >= 5)}")
    print(f"   (4) rank of the answers of these primes: {rk10}: {say(rk10 == 9)}")
    # look: distances after the designed fold (flips needed between groups, moving along single switches)
    A = np.array(G10); unf = (A[:, None, :] != A[None, :, :]).sum(axis=2); fol = np.minimum(unf, 10 - unf); rep = {gi: min(v) for v in cls.values() for gi in v}; nodes = sorted(set(rep.values())); idx = {g: i for i, g in enumerate(nodes)}
    adj = [set() for _ in nodes]
    for gi in range(len(G10)):
        for gj in np.nonzero(fol[gi] == 1)[0]: adj[idx[rep[gi]]].add(idx[rep[int(gj)]])
    def bfs(s):
        dist = {s: 0}; q = collections.deque([s])
        while q:
            x = q.popleft()
            for y in adj[x]:
                if y not in dist: dist[y] = dist[x] + 1; q.append(y)
        return dist
    D = [bfs(i) for i in range(len(nodes))]; dmax = max(max(dd.values()) for dd in D); dmean = float(np.mean([v for i, dd in enumerate(D) for j, v in dd.items() if j > i]))
    print(f"   look: ten switches folded once: greatest distance {int(fol.max())}, mean {fol[np.triu_indices(512, 1)].mean():.3f}; with the designed fold as well: {len(nodes)} groups, greatest distance {dmax}, mean {dmean:.3f}")
