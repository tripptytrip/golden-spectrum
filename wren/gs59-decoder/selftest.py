"""A table I simulate myself, to test decoder.py before it reads the note's file: the reference groups of page 7, my
rebuilt panels of gs59-look as targets, random words, then everything scrambled the way the note describes (group
order, test order, the three names at each group).  Run: python selftest.py"""
import sys
import random
import numpy as np
sys.path.insert(0, "../gs59-look")
from rebuild512 import block
import decoder
import smith3


def panels():
    blocks = [block(a, r) for a, r in ((3, 120), (2, 39), (2, 37))]; n = sum(len(A) for A, t, r in blocks); out = []
    for linked in (False, True):
        M = np.zeros((n, n), dtype=np.int64); off = 0; starts = []
        for A, t, r in blocks: M[off:off + len(A), off:off + len(A)] = A; starts.append(off); off += len(A)
        if linked:
            for (A, t, r), s0, (A2, t2, r2), s1 in zip(blocks, starts, blocks[1:], starts[1:]): M[s0 + t + r - 1, s1 + t2] = 1
        S = np.zeros((n + 1, n + 1), dtype=np.int64); S[:n, :n] = M; out.append(1 - 2 * S)
    return out


if __name__ == "__main__":
    rng = random.Random(7); d = 401; P = panels(); canon = lambda s: tuple(s) if s[-1] == 1 else tuple(-x for x in s)
    refs = [[1] * d] + [[-1] * i + [1] * (d - i) for i in range(1, d)] + [[-1 if j == i else 1 for j in range(d)] for i in range(1, d - 1)]
    assert len(refs) == 2 * d - 2 and len({canon(s) for s in refs}) == len(refs)
    groups = {canon(s): None for s in refs}
    for S in P:
        for row in S.tolist(): groups.setdefault(canon(row), None)
    glist = list(groups); rng.shuffle(glist); index = {g: i for i, g in enumerate(glist)}; G = len(glist); print(f"groups {G} ({len(refs)} references, {G - len(refs)} others)")
    S = np.array(glist, dtype=np.int64)
    while True:
        W = np.array([[rng.randrange(3) for _ in range(d)] for _ in range(d + 1)], dtype=np.int64)
        if len(decoder.reduce3((W[1:] - W[0]) % 3)[1]) == d: break
    Ans = (W @ S.T) % 3; alpha = np.array([rng.choice((1, 2)) for _ in range(G)]); beta = np.array([rng.randrange(3) for _ in range(G)]); Ans = (Ans * alpha + beta) % 3
    torder = list(range(d + 1)); rng.shuffle(torder); Ans = Ans[torder]
    table = {"answers": ["".join(map(str, r)) for r in Ans.tolist()], "reference": sorted(index[canon(s)] for s in refs), "panels": [sorted(index[canon(r)] for r in Sp.tolist()) for Sp in P]}
    res = decoder.decode(table["answers"], table["reference"], say=lambda *a: print("  ", *a))
    for name, pan in zip(("separate", "linked"), table["panels"]):
        e = smith3.exponents_pari(decoder.panel_matrix(res, pan)); print(f"   panel built as {name}: positive exponents {[x for x in e if x]}, zeros {e.count(0)}")
    # the recovered signs against the truth: every recovered row must be a true coordinate up to sign, each used once
    truth = S.T * np.where(alpha == 1, 1, -1)[None, :]; used = set(); good = 0; a = res["signs"][:, index[canon([1] * d)]]
    for i in range(d):
        r = res["signs"][i]; j = [j for j in range(d) if (truth[j] == r).all() or (truth[j] == -r).all()]
        if len(j) == 1 and j[0] not in used: used.add(j[0]); good += 1
    print(f"   recovered rows that are a true coordinate up to one overall sign, each a different one: {good} of {d}")
    hits = decoder.match_words(res, W); print(f"   tests in the recovered coordinates equal the true word differences: {len(hits)} matching (alignment, sign, base test) combinations; base test recovered correctly: {bool(hits) and all(h[2] == torder[0] for h in hits)}")
