"""The follow-up of predictions-layers.md.   Run: python layers.py"""
import os, sys, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for rel in ("../gs59-bridge", "../gs59-decoder", "../members", "../folds"): sys.path.insert(0, os.path.join(HERE, rel))
import bridge
import best as B
import kinds as K
import rotation as R
import cypari2
pari = cypari2.Pari()
say = lambda v: "held" if v else "FAILED"
M3 = [[2, 2, 1], [-2, 1, 2], [1, -2, 2]]


def survey(logs, E, label):
    W = collections.defaultdict(list); U = collections.defaultdict(list)
    for p, lg in logs.items():
        r = R.resp(p, lg, E, 3)
        if all(len(a) == 1 for a in r):
            k = K.layer(p, lg[0]); u = [a[0] for a in r]; W[k].append(R.word_of(u, 3)); U[k].append(u)
    counts = {k: len(v) for k, v in sorted(W.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))}
    low = [w for k in (0, 1) for w in W.get(k, [])]; mid = low + W.get(2, []); allw = [w for v in W.values() for w in v]
    Ulow = np.array([u for k in (0, 1) for u in U.get(k, [])]); cls = collections.defaultdict(list)
    for g in range(len(R.GROUPS)): cls[Ulow[:, g].tobytes()].append(g)
    out = dict(counts=counts, rank_low=B.rank_mod(low, 3), rank_mid=B.rank_mod(mid, 3), rank_all=B.rank_mod(allw, 3), classes=sorted(len(v) for v in cls.values()), n2=len(W.get(2, [])), n3=sum(len(v) for k, v in W.items() if k is not None and 3 <= k < 99))
    print(f"   {label}: covering primes by layer {counts}; directions seen by layers 0-1: {out['rank_low']}; with layer 2: {out['rank_mid']}; with all: {out['rank_all']}; classes of groups for layers 0-1: {out['classes']}", flush=True)
    return out


if __name__ == "__main__":
    Q9, _ = bridge.read("primes9.txt"); base = [bridge.generator(q) for q in Q9[:4]]; E3 = R.embed(M3); E0 = R.embed([[1]])
    snf = sorted(abs(int(x)) for x in pari.matrix(3, 3, [v for row in M3 for v in row]).matsnf()); print(f"Smith form of the rotation matrix: {snf}; determinant {int(pari.matrix(3, 3, [v for row in M3 for v in row]).matdet())}")
    allp = [p for p in B.sieve(3000000) if p > 5 and p % 5 in (1, 4) and p not in Q9]; old = {}; new = {}
    for p in allp:
        lg = B.logs_full(p, base)
        if lg is None: continue
        (old if p < 600000 else new)[p] = lg
    print(f"split primes: {len(old):,} below 600,000 (already seen), {len(new):,} from 600,000 to 3,000,000 (fresh)", flush=True)
    print("Look, primes below 600,000:"); survey(old, E3, "rotated  "); survey(old, E0, "unrotated")
    print("Registered, fresh primes:"); a = survey(new, E3, "rotated  "); b = survey(new, E0, "unrotated")
    print(f"\nL1 layers 0-1 see exactly 2 directions and classes 3, 2, 3: {say(a['rank_low'] == 2 and a['classes'] == [2, 3, 3])}")
    print(f"L2 layer-2 covering primes: {a['n2']}; directions with them: {a['rank_mid']}: {say(a['n2'] >= 20 and a['rank_mid'] == 3)}")
    ratio = a['n2'] / b['n2'] if b['n2'] else float('inf'); print(f"L3 layer-2 covering primes, rotated {a['n2']} against unrotated {b['n2']}: ratio {ratio:.1f}: {say(5 <= ratio <= 15)}")
    print(f"L4 covering primes at layer 3 or deeper in the rotated catalogue: {a['n3']}; directions with all primes: {a['rank_all']}: {say((a['rank_all'] == 4) == (a['n3'] > 0) or (a['rank_all'] == 3 and a['n3'] == 0))}" + ("  (no such prime in range: the fourth direction is untested)" if a['n3'] == 0 else ""))
