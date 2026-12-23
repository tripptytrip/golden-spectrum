"""The registered test of predictions-saving.md.   Run: python saving.py"""
import os, sys, random, itertools, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for rel in ("../gs59-bridge", "../gs59-decoder"): sys.path.insert(0, os.path.join(HERE, rel))
import bridge
from decoder import reduce3, inverse3
say = lambda v: "held" if v else "FAILED"
mul = lambda a, b: (a[0] * b[0] + 5 * a[1] * b[1], a[0] * b[1] + a[1] * b[0])
isprime = lambda n: n > 1 and all(n % q for q in range(2, int(n ** .5) + 1)); D12 = 12


def table_settings(rng, folded):
    S = [[1] * D12] + [[-1 if j == i else 1 for j in range(D12)] for i in range(D12 - 1)] + [[-1] * (D12 - 1) + [1]]
    for bits in itertools.product((1, -1), repeat=6):
        s = [1] * D12
        for pos, b in zip((0, 1, 2, 3, 9, 10), bits): s[pos] = b
        S.append(s)
    for _ in range(250): S.append([rng.choice((1, -1)) for _ in range(D12 - 1)] + [1])
    if folded:
        for _ in range(10):
            s = [rng.choice((1, -1)) for _ in range(D12 - 1)] + [1]; s[4] = s[5] = -1; S.append(s); S.append([x if i in (4, 5, 11) else -x for i, x in enumerate(s)])     # a pair for the fold on switches 5, 6, 12
    out = []
    for s in S:
        if s not in out: out.append(s)
    rng.shuffle(out); return out


def start(PIS, s):
    z = (1, 0)
    for (t, r), si in zip(PIS, s): z = mul(z, (t, r if si == 1 else -r))
    return z


def collect(PIS, S, need_first=10, need_more=30, limit=400000):
    """primes with one member in every listed group, from the recurrence: the first, then each adding a direction, then others with a non-zero word"""
    kept, more, words = [], [], []
    for p in range(7, limit):
        if not (p % 5 in (1, 4) and (p - 1) % 3 == 0 and isprime(p)): continue
        w, k = bridge.word_from_prime(p, PIS)
        if not isinstance(w, list): continue
        if kept:
            dif = [[(a - b) % 3 for a, b in zip(x, words[0])] for x in words[1:] + [w]]; grows = len(reduce3(np.array(dif))[1]) == len(words)
        else: grows = True
        take_first = len(kept) < need_first and grows; take_more = not take_first and any(w) and len(more) < need_more
        if not (take_first or take_more): continue
        ans, deg = bridge.answers_from_recurrence(p, PIS, S)
        if deg or any(len(a) != 1 for a in ans): continue
        row = [a[0] for a in ans]
        if take_first: kept.append((p, row)); words.append(w)
        else: more.append((p, row))
        if len(kept) == need_first and len(more) == need_more: break
    return kept, more


def decode(M, S):
    """M: masked answers of the first primes (rows) on the groups (columns); S: the switch setting of each group.
    Returns the fitted matrix V (differences of words, one row per prime after the first), the number of consistent orientations, the differences D."""
    S = np.array(S); G = len(S); D = (M[1:] - M[0]) % 3; a = next(g for g in range(G) if (S[g] == 1).all())
    fl = [next(g for g in range(G) if (S[g] == [(-1 if j == i else 1) for j in range(D12)]).all()) for i in range(D12 - 1)] + [next(g for g in range(G) if (S[g] == [-1] * (D12 - 1) + [1]).all())]
    good = []
    for sig in itertools.product((1, 2), repeat=D12):
        V = np.stack([(sg * D[:, g] - D[:, a]) % 3 for sg, g in zip(sig, fl)], axis=1); V[:, D12 - 1] = (-(sig[-1] * D[:, fl[-1]]) - D[:, a]) % 3          # last flip is listed reversed
        P = (V @ S.T) % 3
        if (((P == D).all(axis=0)) | ((P == (-D) % 3).all(axis=0))).all(): good.append(V)
    uniq = {v.tobytes() for v in good}
    return (good[0] if good else None), len(uniq), D


def null3(V):
    R, piv, _ = reduce3(V); n = V.shape[1]; free = [c for c in range(n) if c not in piv]; basis = []
    for f in free:
        v = np.zeros(n, dtype=np.int64); v[f] = 1
        for row, c in enumerate(piv): v[c] = (-R[row, f]) % 3
        basis.append(v)
    return basis


def experiment(name, PIS, folded, seed):
    rng = random.Random(seed); S = table_settings(rng, folded); G = len(S); kept, more = collect(PIS, S)
    print(f"== {name}: {G} listed settings; first primes {[p for p, r in kept]}; {len(more)} held-back primes up to {max(p for p, r in more)}", flush=True)
    alpha = np.array([rng.choice((1, 2)) for _ in range(G)]); beta = np.array([rng.randrange(3) for _ in range(G)]); mask = lambda row: (alpha * np.array(row) + beta) % 3
    M = np.array([mask(r) for p, r in kept]); V, nfit, D = decode(M, S); rk = len(reduce3(D)[1]); print(f"   rank of the ten primes' answers: {rk}; consistent orientations found by the decoder: {nfit}")
    res = {"rank": rk, "nfit": nfit}
    if V is None: return res
    basis = null3(V); vecs = []
    for co in itertools.product(range(3), repeat=len(basis)):
        if any(co): vecs.append(sum(c * b for c, b in zip(co, basis)) % 3)
    wts = sorted(int((v != 0).sum()) for v in vecs); small = sorted({tuple(int(i + 1) if v[i] == 1 else -int(i + 1) for i in np.nonzero(v)[0]) for v in vecs if (v != 0).sum() <= 3 and v[np.nonzero(v)[0][0]] == 1})
    planted = [np.array([1 if i in (0, 1) else 2 if i == 9 else 0 for i in range(D12)]), np.array([1 if i in (2, 3) else 2 if i == 10 else 0 for i in range(D12)]), np.array([1 if i in (4, 5) else 2 if i == 11 else 0 for i in range(D12)])]
    res["relations_ok"] = len(basis) == 3 and all(not ((V @ c) % 3).any() for c in planted); res["minweight"] = wts[0]
    print(f"   relations among switches read off: dimension {len(basis)}; smallest number of switches in a relation: {wts[0]}; relations among at most three switches (+ / - signs): {small}")
    # same-group pairs predicted from the relations, against the truth from exact starting numbers
    Sa = np.array(S); pred = {}
    VS = (V @ Sa.T) % 3
    for g in range(G):
        same = np.nonzero((VS == VS[:, [g]]).all(axis=0))[0]; opp = np.nonzero((VS == (-VS[:, [g]]) % 3).all(axis=0))[0]
        for h in same:
            if h > g: pred[(g, int(h))] = "plain"
        for h in opp:
            if h > g: pred[(g, int(h))] = "twisted"
    Z = [start(PIS, s) for s in S]; neg = lambda z: (-z[0], -z[1]); con = lambda z: (z[0], -z[1]); truth = {}; byz = collections.defaultdict(list)
    for g, z in enumerate(Z): byz[min(z, neg(z), con(z), neg(con(z)))].append(g)
    for v in byz.values():
        for g, h in itertools.combinations(v, 2): truth[(g, h)] = "plain" if Z[g] in (Z[h], neg(Z[h])) else "twisted"
    res["pairs_ok"] = pred == truth
    print(f"   same-group pairs: predicted {len(pred)} ({collections.Counter(pred.values())}), true {len(truth)} ({collections.Counter(truth.values())}); missing {len(set(truth) - set(pred))}, extra {len(set(pred) - set(truth))}, wrong twist {sum(1 for k in pred if k in truth and pred[k] != truth[k])}")
    # a held-back prime from nine answers
    piv = reduce3(D)[1][:rk]; inv = inverse3(D[:, piv]) if rk == D.shape[0] else None; allright = 0; accs = []
    for p, row in more:
        m = mask(row); lam = ((m[piv] - M[0][piv]) % 3) @ inv % 3; guess = (M[0] + lam @ D) % 3; held = [g for g in range(G) if g not in piv]; acc = float(np.mean(guess[held] == m[held])); accs.append(acc); allright += acc == 1.0
    res["allright"] = allright; res["mean"] = float(np.mean(accs)); print(f"   held-back primes predicted from {len(piv)} answers: every other answer right for {allright} of {len(more)} primes; mean share of held-out answers right {np.mean(accs):.3f} (lowest {min(accs):.3f})", flush=True)
    return res


if __name__ == "__main__":
    Q9, _ = bridge.read("primes9.txt"); P9 = [bridge.generator(q) for q in Q9]; folded = P9 + [mul(P9[0], P9[1]), mul(P9[2], P9[3]), mul(P9[4], P9[5])]
    Q41, _ = bridge.read("primes41.txt"); control = [bridge.generator(q) for q in Q41[:12]]
    a = experiment("folded catalogue (nine factors, three tied switches)", folded, True, 11)
    b = experiment("control (twelve independent factors)", control, False, 12)
    print(f"\nF1 one orientation and exactly the three planted relations: {say(a['nfit'] == 1 and a.get('relations_ok', False) and a['rank'] == 9)}")
    print(f"F2 same-group pairs and twists match the truth: {say(a.get('pairs_ok', False))}")
    print(f"F3 folded, held-back primes from nine answers: {a.get('allright')} of 30 fully right: {say(a.get('allright') == 30)}")
    print(f"F4 control: smallest relation involves {b.get('minweight')} switches; {b.get('allright')} of 30 fully right; mean {b.get('mean'):.3f}: {say(b.get('minweight', 0) >= 4 and b.get('allright') == 0 and b.get('mean', 1) < 0.6)}")
