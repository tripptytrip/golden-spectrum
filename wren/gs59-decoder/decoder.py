"""My own decoder for the masked answer tables of golden-spectrum note 59, written from Theorem 1 on page 6 of
depth.pdf and the description of the reference groups on page 7.  The note's recover.py was not opened.

Input (the published json files): answers[t][g] in {0,1,2} for test t and group g, with the three names permuted
independently at every group; the list of reference groups; lists of target panels.  Nothing else.

Steps
  1. Subtract the first test from the others modulo 3.  The rows must have rank d on the references (d = half the
     number of references plus one) and on all groups.
  2. Every group is now a column in F_3^d.  Find every dependency of four reference columns (two pairs with the same
     sum or difference up to sign; found on a random projection, then verified exactly).  There must be d - 2, all
     sharing one column (the anchor), and together they must span every dependency among the reference columns.
  3. A combination of the rows that is nowhere zero on the references is the same thing as a choice of +-1 on the
     reference columns satisfying every dependency.  Find all of them with the anchor set to +1 (one dependency at a
     time, keeping every partial choice).  There must be exactly d.
  4. Extend each to all groups by linear algebra.  Each must be +-1 everywhere.  These d rows are the hidden signs.
  5. For a panel, the sign matrix is those rows at the panel's groups; its Smith exponents at 3 are computed (smith3.py).
The decoder stops with a message if any "must" fails."""
import os
import sys
import json
import math
import itertools
import collections
import numpy as np


def reduce3(M):
    """row reduction modulo 3: returns (reduced matrix, pivot columns, row indices of the original that are independent)"""
    M = (np.array(M, dtype=np.int64) % 3); rows, cols = M.shape; piv = []; rk = 0; order = list(range(rows))
    for c in range(cols):
        if rk == rows: break
        nz = np.nonzero(M[rk:, c])[0]
        if len(nz) == 0: continue
        i = rk + int(nz[0]); M[[rk, i]] = M[[i, rk]]; order[rk], order[i] = order[i], order[rk]
        if M[rk, c] == 2: M[rk] = (2 * M[rk]) % 3
        f = M[:, c].copy(); f[rk] = 0; M = (M - np.outer(f, M[rk])) % 3; piv.append(c); rk += 1
    return M, piv, order[:rk]


def inverse3(M):
    n = len(M); R, piv, _ = reduce3(np.concatenate([np.array(M, dtype=np.int64) % 3, np.eye(n, dtype=np.int64)], axis=1))
    if piv[:n] != list(range(n)): raise ValueError("matrix is not invertible modulo 3")
    return R[:, n:]


class DecodeError(Exception): pass


def decode(answers, reference, say=lambda *a: None):
    A = np.array([[int(c) for c in row] for row in answers], dtype=np.int64); T, G = A.shape; R = list(reference); nR = len(R); d = nR // 2 + 1
    D = (A[1:] - A[0]) % 3
    _, pivR, _ = reduce3(D[:, R]); _, _, indep = reduce3(D)
    say(f"tests {T}, groups {G}, references {nR}, so d = {d}; rank of the differences on the references {len(pivR)}, on all groups {len(indep)}")
    if len(pivR) != d or len(indep) != d: raise DecodeError("rank check failed")
    rows_used = sorted(indep); Bm = D[rows_used]; C = Bm[:, R].T.copy()                       # C[g] = column of reference group g, in F_3^d
    # 2. dependencies of four columns
    rng = np.random.default_rng(59); width = 40; Pc = (C @ rng.integers(0, 3, size=(d, width))) % 3; table = collections.defaultdict(list)
    for sg in (1, 2):
        for g in range(nR - 1):
            V = (Pc[g][None, :] + sg * Pc[g + 1:]) % 3; nz = V != 0; has = nz.any(axis=1); first = nz.argmax(axis=1); lead = V[np.arange(len(V)), first]; V = (V * lead[:, None]) % 3
            if not has.all(): raise DecodeError("two reference columns are equal up to sign")
            for off, row in enumerate(V.astype(np.int8)): table[row.tobytes()].append((g, g + 1 + off))
    supports = set()
    for lst in table.values():
        if len(lst) > 1:
            for (a, b), (c, e) in itertools.combinations(lst, 2):
                if len({a, b, c, e}) == 4: supports.add(tuple(sorted((a, b, c, e))))
    relations = []
    for sup in sorted(supports):
        found = [k for k in itertools.product((1, 2), repeat=3) if not ((C[sup[0]] + k[0] * C[sup[1]] + k[1] * C[sup[2]] + k[2] * C[sup[3]]) % 3).any()]
        if len(found) == 1: relations.append((sup, (1,) + found[0]))
        elif len(found) > 1: raise DecodeError("a dependency of fewer than four columns")
    common = set(range(nR))
    for sup, k in relations: common &= set(sup)
    say(f"dependencies of four reference columns: {len(relations)} (expected d - 2 = {d - 2}); columns common to all: {len(common)}")
    if len(relations) != d - 2 or len(common) != 1: raise DecodeError("the four-column dependencies do not have the expected shape")
    anchor = common.pop(); Rel = np.zeros((len(relations), nR), dtype=np.int64)
    for i, (sup, k) in enumerate(relations): Rel[i, list(sup)] = k
    _, pr, _ = reduce3(Rel)
    if len(pr) != nR - d: raise DecodeError("the dependencies found do not span every dependency")
    if not Rel.any(axis=0).all(): raise DecodeError("a reference column is in no dependency")
    # 3. all choices of +-1 satisfying every dependency, anchor = +1; dependencies taken in an order that follows shared columns
    where = collections.defaultdict(list)
    for i, (sup, k) in enumerate(relations):
        for c in sup:
            if c != anchor: where[c].append(i)
    shared = sorted(c for c, l in where.items() if len(l) == 2)
    ends = [i for i, (sup, k) in enumerate(relations) if sum(len(where[c]) == 2 for c in sup if c != anchor) == 1]
    order = []; seen = set(); queue = collections.deque(ends[:1] or [0])
    while queue:
        i = queue.popleft()
        if i in seen: continue
        seen.add(i); order.append(i)
        for c in relations[i][0]:
            if c != anchor:
                for j in where[c]:
                    if j not in seen: queue.append(j)
    order += [i for i in range(len(relations)) if i not in seen]
    start = np.zeros(nR, dtype=np.int8); start[anchor] = 1; partial = [start]; most = 1
    for i in order:
        sup, k = relations[i]; nxt = []
        for p in partial:
            free = [c for c in sup if p[c] == 0]
            for vals in itertools.product((1, 2), repeat=len(free)):
                q = p.copy(); q[free] = vals
                if sum(int(kc) * int(q[c]) for c, kc in zip(sup, k)) % 3 == 0: nxt.append(q)
        partial = nxt; most = max(most, len(partial))
        if len(partial) > 20 * d + 100: raise DecodeError("too many partial choices; the references are not of the expected kind")
    say(f"choices of +-1 on the references satisfying every dependency (anchor +1): {len(partial)} (expected d = {d}); most partial choices at any step: {most}")
    if len(partial) != d or any((p == 0).any() for p in partial): raise DecodeError("the number of nowhere-zero lines is not d")
    V = np.array(partial, dtype=np.int64)                                                          # d x nR
    # 4. extend to all groups
    _, pivc, _ = reduce3(Bm[:, R]); J = pivc[:d]; Lam = (V[:, J] @ inverse3(Bm[:, R][:, J])) % 3
    if ((Lam @ Bm[:, R]) % 3 != V).any(): raise DecodeError("a line does not extend")
    rows = (Lam @ Bm) % 3
    if (rows == 0).any(): raise DecodeError("an extended line vanishes on some group")
    signs = np.where(rows == 1, 1, -1).astype(np.int64)                                            # d x G, the hidden signs up to order, direction and group orientation
    return {"d": d, "signs": signs, "anchor": R[anchor], "V": V, "shared": shared, "Lam": Lam, "tests_used": [r + 1 for r in rows_used], "T": T}


def alignments(res):
    """the orders of the recovered coordinates allowed by the reference groups: position along the prefix flips, read from
    the columns shared by two dependencies.  Coordinates 1, 2 and d-1, d cannot be told apart, and neither can the direction."""
    V, shared, d = res["V"], res["shared"], res["d"]; out = []
    for i0 in range(d):
        cnt = (V[:, shared] != V[i0, shared]).sum(axis=1)
        if sorted(cnt.tolist()) != [0, 0] + list(range(1, d - 3)) + [d - 3, d - 3]: continue
        lo = [i for i in range(d) if cnt[i] == 0]; hi = [i for i in range(d) if cnt[i] == d - 3]
        for a in (lo, lo[::-1]):
            for b in (hi, hi[::-1]):
                pos = [0] * d
                for i in range(d):
                    if 0 < cnt[i] < d - 3: pos[i] = int(cnt[i]) + 1                              # zero-based position j - 1 = count + 1
                pos[a[0]], pos[a[1]], pos[b[0]], pos[b[1]] = 0, 1, d - 2, d - 1
                if pos not in out: out.append(pos)
    return out


def match_words(res, W):
    """do the tests, written in the recovered coordinates, equal the words W (one row per prime) up to the allowed changes?
    Returns the list of (alignment index, sign, base prime index) that match exactly as sets."""
    d = res["d"]; Om = inverse3(res["Lam"])                                                        # row i: test tests_used[i] minus test 0, in recovered coordinates
    W = np.array(W, dtype=np.int64) % 3; sets = [frozenset(r.tobytes() for r in np.delete((W - W[p0]) % 3, p0, axis=0).astype(np.int8)) for p0 in range(len(W))]; hits = []
    for ai, pos in enumerate(alignments(res)):
        P = np.zeros((len(Om), d), dtype=np.int64); P[:, pos] = Om
        for sg in (1, 2):
            mine = frozenset(r.tobytes() for r in ((sg * P) % 3).astype(np.int8))
            for p0, s in enumerate(sets):
                if mine == s: hits.append((ai, sg, p0))
    return hits


def panel_matrix(res, panel): return res["signs"][:, list(panel)].T


if __name__ == "__main__":
    sys.exit(__doc__)
