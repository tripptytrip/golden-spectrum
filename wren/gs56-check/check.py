"""Independent check of golden-spectrum note 56, pages 4 to 7 (the four cube types and the tree correspondence),
written from local.pdf alone at Rowan's request (shared scratchpad, log 42).  None of the note's programs opened.
Everything is finite and done by direct enumeration over the field of three elements.   Run: python check.py"""
import itertools
import collections
import math

OK = []
def claim(text, got, want):
    good = got == want; OK.append(good); print(f"  [{'ok' if good else 'DIFFERENT'}] {text}: {got}" + ("" if good else f"   (the note says {want})"), flush=True)


if __name__ == "__main__":
    F = range(3)
    print("1. Page 4: rules on one square (any three answers fix the fourth)")
    # all functions f(a, b, c) that are a bijection in each argument when the other two are fixed
    lat = []
    def build(vals):
        k = len(vals)
        if k == 27: lat.append(tuple(vals)); return
        a, b, c = k // 9, (k // 3) % 3, k % 3
        for v in F:
            if any(vals[9 * a + 3 * b + cc] == v for cc in range(c)): continue
            if any(vals[9 * a + 3 * bb + c] == v for bb in range(b)): continue
            if any(vals[9 * aa + 3 * b + c] == v for aa in range(a)): continue
            build(vals + [v])
    build([])
    affine = sum(any(all((s1 * a + s2 * b + s3 * c + k) % 3 == f[9 * a + 3 * b + c] for a in F for b in F for c in F) for s1 in (1, 2) for s2 in (1, 2) for s3 in (1, 2) for k in F) for f in lat)
    claim("rules for the fourth corner from the other three; of those, sums with coefficients +-1 plus a constant", (len(lat), affine), (24, 24))

    print("2. Page 4: cubes whose six faces fit together")
    # a law on a face: sum a_x y_x = b with a_x = +-1, first coefficient +1: 8 sign patterns x 3 constants
    laws = [((1,) + s, b) for s in itertools.product((1, -1), repeat=3) for b in F]
    faces = []                                     # (direction i, direction j, fixed bit value of the third direction k) -> its four vertices in a fixed order
    for (i, j) in ((0, 1), (0, 2), (1, 2)):
        k = 3 - i - j
        for fix in (0, 1): faces.append(((i, j, fix), [(fix << k) | (a << i) | (bb << j) for a in (0, 1) for bb in (0, 1)]))
    lower = [f for f in faces if f[0][2] == 0]; upper = [f for f in faces if f[0][2] == 1]      # faces through vertex 0, faces through vertex 7
    seeds = (0, 1, 2, 4)
    def solve_for(law, verts, target, known):
        """affine form (coefficients on the four seeds, constant) of vertex `target` from a face law and the forms of the other three"""
        a, b = law; idx = verts.index(target); form = [0, 0, 0, 0, b]
        for t, v in enumerate(verts):
            if v == target: continue
            kf = known[v]; form = [(x - a[t] * y) % 3 for x, y in zip(form, kf)]
        inv = a[idx] % 3; inv = 1 if inv == 1 else 2                      # inverse of +-1
        return tuple((inv * x) % 3 for x in form)
    base = {v: tuple(int(t == q) for t in range(4)) + (0,) for q, v in enumerate(seeds)}
    total = 0; systems = []
    for lw in itertools.product(laws, repeat=3):
        known = dict(base)
        for law, (_, verts) in zip(lw, lower):
            tgt = next(v for v in verts if v not in seeds); known[tgt] = solve_for(law, verts, tgt, known)
        forms = [collections.defaultdict(list) for _ in range(3)]
        for q, (_, verts) in enumerate(upper):
            for law in laws: forms[q][solve_for(law, verts, 7, known)].append(law)
        for f0, l0 in forms[0].items():
            if f0 in forms[1] and f0 in forms[2]:
                for a in l0:
                    for bq in forms[1][f0]:
                        for c in forms[2][f0]: total += 1; systems.append((lw, (a, bq, c)))
    claim("systems of six face rules in which the corner 0 and its three neighbours can be chosen freely and everything else follows", total, 41472)
    # the same freedom at every corner; signs along edges
    def edge_signs(system):
        lw, up = system; allf = list(zip(lower, lw)) + list(zip(upper, up)); sign = collections.defaultdict(list)
        for ((i, j, fix), verts), (a, b) in allf:
            for d in (i, j):
                for x in verts:
                    if (x >> d) & 1: continue
                    y = x | (1 << d); sign[(x, d)].append(-a[verts.index(x)] * a[verts.index(y)])      # t = -a_x / a_(x flipped), same as -a_x * a_y for signs
        return sign
    def free_everywhere(system):
        lw, up = system; allf = list(zip(lower, lw)) + list(zip(upper, up)); rows = []
        for ((i, j, fix), verts), (a, b) in allf:
            r = [0] * 8
            for t, v in enumerate(verts): r[v] = a[t] % 3
            rows.append(r)
        for corner in range(8):
            others = [v for v in range(8) if v != corner and bin(v ^ corner).count("1") != 1]
            M = [[r[v] for v in others] for r in rows]; rk = 0; M = [m[:] for m in M]
            for c in range(4):
                pv = next((q for q in range(rk, 6) if M[q][c]), None)
                if pv is None: continue
                M[rk], M[pv] = M[pv], M[rk]; inv = 1 if M[rk][c] == 1 else 2; M[rk] = [(x * inv) % 3 for x in M[rk]]
                for q in range(6):
                    if q != rk and M[q][c]: f = M[q][c]; M[q] = [(x - f * y) % 3 for x, y in zip(M[q], M[rk])]
                rk += 1
            if rk != 4: return False
        return True
    dis = collections.Counter(); parallel = True; everywhere = 0
    for sysm in systems:
        sg = edge_signs(sysm); bad = [(x, d) for (x, d), v in sg.items() if v[0] != v[1]]; dis[len(bad)] += 1
        if bad and len({d for x, d in bad}) != 1: parallel = False
        everywhere += free_everywhere(sysm)
    claim("of these, systems where the same freedom holds at every one of the eight corners", everywhere, 41472)
    claim("systems by number of edges on which the two faces give different signs", dict(sorted(dis.items())), {0: 10368, 4: 31104})
    claim("when four edges disagree they are the four parallel to one direction", parallel, True)
    claim("counts as products: 4 * 2^7 * 3^4 and 2^7 * 3^4", (4 * 2 ** 7 * 3 ** 4, 2 ** 7 * 3 ** 4), (41472, 10368))

    print("3. Page 6: one forbidden pattern per pair of directions leaves at most d + 1 masks, and d + 1 masks form a tree")
    for d in (3, 4, 5):
        pairs = list(itertools.combinations(range(d), 2)); words = list(range(2 ** d)); best = 0; full = 0; trees = 0; three = 0; fam = set()
        forb = {(p, c): sum(1 << w for w in words if ((w >> p[0]) & 1, (w >> p[1]) & 1) == c) for p in pairs for c in itertools.product((0, 1), repeat=2)}
        allm = (1 << 2 ** d) - 1
        for choice in itertools.product(list(itertools.product((0, 1), repeat=2)), repeat=len(pairs)):
            keep = allm
            for p, c in zip(pairs, choice): keep &= ~forb[(p, c)]
            n = bin(keep).count("1"); best = max(best, n)
            if n != d + 1: continue
            full += 1; S = [w for w in words if (keep >> w) & 1]; fam.add(tuple(S))
            edges = [(x, y) for x, y in itertools.combinations(S, 2) if bin(x ^ y).count("1") == 1]; names = sorted((x ^ y).bit_length() - 1 for x, y in edges)
            comp = {x: x for x in S}
            def find(x):
                while comp[x] != x: x = comp[x]
                return x
            for x, y in edges: comp[find(x)] = find(y)
            trees += (len(edges) == d and names == list(range(d)) and len({find(x) for x in S}) == 1)
            three += all(len({((w >> p[0]) & 1, (w >> p[1]) & 1) for w in S}) == 3 for p in pairs)
        claim(f"d = {d}: largest number of masks; choices leaving exactly d + 1; of those, trees with each direction naming one edge; of those, every pair of directions showing exactly three combinations; distinct mask sets", (best, full, trees, three, len(fam)), (d + 1, (d + 1) ** (d - 2) * 2 ** d, (d + 1) ** (d - 2) * 2 ** d, (d + 1) ** (d - 2) * 2 ** d, (d + 1) ** (d - 2) * 2 ** d))

    print("4. Page 7 and the counts on the page: trees with seven named edges and one colour marked")
    m = 8; byk = collections.Counter(); tot = 0; mind = collections.Counter()
    for code in itertools.product(range(m), repeat=m - 2):                       # every labelled tree on eight vertices, by its Pruefer code
        deg = [1] * m
        for x in code: deg[x] += 1
        adj = [[] for _ in range(m)]; dg = deg[:]; leaves = sorted(v for v in range(m) if dg[v] == 1)
        import heapq; heapq.heapify(leaves)
        for x in code:
            leaf = heapq.heappop(leaves); adj[leaf].append(x); adj[x].append(leaf); dg[x] -= 1
            if dg[x] == 1: heapq.heappush(leaves, x)
        u, v = heapq.heappop(leaves), heapq.heappop(leaves); adj[u].append(v); adj[v].append(u)
        col = [-1] * m; col[0] = 0; stack = [0]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if col[y] < 0: col[y] = 1 - col[x]; stack.append(y)
        k0 = col.count(0); tot += 1
        for marked in (0, 1):
            k = k0 if marked == 0 else m - k0; byk[k] += 1
            if k == 6: mind[min(deg[x] for x in range(m) if col[x] != marked)] += 1
    claim("labelled trees on eight vertices (8^6)", tot, 8 ** 6)
    systems_by_k = {k: v // m for k, v in sorted(byk.items())}                  # eight vertex labellings for each labelling of the seven edges
    claim("systems (edge-named trees with a marked colour) in all", sum(systems_by_k.values()), 65536)
    claim("systems by number k of marked vertices", systems_by_k, {k: math.comb(8, k) * k ** (8 - k - 1) * (8 - k) ** (k - 1) // 8 for k in range(1, 8)})
    print("     k: systems, full patterns 3^k: " + ", ".join(f"{k}: {v}, {3 ** k}" for k, v in systems_by_k.items()))
    claim("systems with all seven leaves marked (the star), and with k = 6", (systems_by_k[7], systems_by_k[6]), (1, 672))
    claim("k = 6: systems by the smaller degree of the two unmarked vertices, 1, 2, 3 (page 8: first ties at that distance)", {k: v // m for k, v in sorted(mind.items())}, {1: 42, 2: 210, 3: 420})

    print("5. Pages 6 and 7: every tree gives a system in which every cube passes (all trees at d = 4, a spread at d = 5)")
    def check_family(S, d):
        cols = [[(1 if bin(w & x).count("1") % 2 == 0 else 2) for w in S] for x in range(2 ** d)]      # values of the d + 1 characters at each point, modulo 3
        def rank(rows):
            M = [r[:] for r in rows]; rk = 0
            for c in range(len(M[0])):
                pv = next((q for q in range(rk, len(M)) if M[q][c]), None)
                if pv is None: continue
                M[rk], M[pv] = M[pv], M[rk]; inv = 1 if M[rk][c] == 1 else 2; M[rk] = [(x * inv) % 3 for x in M[rk]]
                for q in range(len(M)):
                    if q != rk and M[q][c]: f = M[q][c]; M[q] = [(x - f * y) % 3 for x, y in zip(M[q], M[rk])]
                rk += 1
            return rk
        for i, j in itertools.combinations(range(d), 2):                       # every face: the answers span exactly three dimensions, by a sum with coefficients +-1
            for x in range(2 ** d):
                if (x >> i) & 1 or (x >> j) & 1: continue
                pts = [x, x | 1 << i, x | 1 << j, x | 1 << i | 1 << j]
                if rank([cols[q] for q in pts]) != 3: return False
                if not any(all((cols[pts[0]][c] + s1 * cols[pts[1]][c] + s2 * cols[pts[2]][c] + s3 * cols[pts[3]][c]) % 3 == 0 for c in range(d + 1)) for s1 in (1, 2) for s2 in (1, 2) for s3 in (1, 2)): return False
        for i, j, k in itertools.combinations(range(d), 3):                    # every cube: corner and three neighbours free, eight answers span four dimensions
            for x in range(2 ** d):
                if (x >> i) & 1 or (x >> j) & 1 or (x >> k) & 1: continue
                cube = [x | (a << i) | (b << j) | (c << k) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
                if rank([cols[q] for q in cube]) != 4: return False
                for corner in cube:
                    nb = [corner ^ (1 << t) for t in (i, j, k)]
                    if rank([cols[corner]] + [cols[q] for q in nb]) != 4: return False
        return True
    import random
    rng = random.Random(5)
    for d, take in ((4, None), (5, 150)):
        pairs = list(itertools.combinations(range(d), 2)); words = list(range(2 ** d)); fams = []
        forb = {(p, c): sum(1 << w for w in words if ((w >> p[0]) & 1, (w >> p[1]) & 1) == c) for p in pairs for c in itertools.product((0, 1), repeat=2)}; allm = (1 << 2 ** d) - 1
        for choice in itertools.product(list(itertools.product((0, 1), repeat=2)), repeat=len(pairs)):
            keep = allm
            for p, c in zip(pairs, choice): keep &= ~forb[(p, c)]
            if bin(keep).count("1") == d + 1: fams.append([w for w in words if (keep >> w) & 1])
        chosen = fams if take is None else rng.sample(fams, take)
        claim(f"d = {d}: tree systems checked, and how many pass every face and every cube", (len(chosen), sum(check_family(S, d) for S in chosen)), (len(chosen), len(chosen)))
    print(f"\n{sum(OK)} of {len(OK)} checked statements agree with the note")
