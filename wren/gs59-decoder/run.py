"""The registered run of predictions.md: my decoder on the note's masked tables.   Run: python run.py"""
import os
import sys
import json
import math
import collections
import numpy as np
sys.path.insert(0, "../gs59-bridge"); sys.path.insert(0, "../gs59-look")
import decoder
import smith3
import bridge
say_held = lambda v: "held" if v else "FAILED"


def spectrum(M):
    M = np.asarray(M); n = max(M.shape); S = np.zeros((n, n), dtype=np.int64); S[:M.shape[0], :M.shape[1]] = M; e = smith3.exponents_pari(S)
    return sum(x is not None for x in e), sorted(x for x in e if x)


def words_from_primes(name):
    Q, rows = bridge.read(name); PIS = [bridge.generator(q) for q in Q]; W = []
    for p, rec in rows:
        w, k = bridge.word_from_prime(p, PIS); assert isinstance(w, list); W.append(w)
    return W, [p for p, rec in rows]


if __name__ == "__main__":
    dd = bridge.data_dir(); results = {}; e4 = {}
    for name, pfile in (("blind5.json", "primes5.txt"), ("blind9.json", "primes9.txt"), ("extra9.json", "primes9.txt"), ("blind41.json", "primes41.txt"), ("extra401.json", "primes401.txt"), ("blind401.json", "primes401.txt")):
        tab = json.load(open(os.path.join(dd, name))); print(f"== {name}: {len(tab['answers'])} tests, {len(tab['answers'][0])} groups, {len(tab['reference'])} references, {len(tab['panels'])} panels", flush=True)
        try: res = decoder.decode(tab["answers"], tab["reference"], say=lambda *a: print("  ", *a, flush=True))
        except decoder.DecodeError as err: print("   DECODER STOPPED:", err); results[name] = None; e4[name] = False; continue
        specs = [spectrum(decoder.panel_matrix(res, pan)) for pan in tab["panels"]]; results[name] = specs
        print(f"   panel sizes {sorted(set(len(p) for p in tab['panels']))}; (rank; positive exponents): " + ", ".join(f"({r}; {e})" for r, e in specs[:8]) + (" ..." if len(specs) > 8 else ""), flush=True)
        W, primes = words_from_primes(pfile); hits = decoder.match_words(res, W) if len(W) == res["T"] and len(res["tests_used"]) == res["d"] else []
        e4[name] = len(hits) > 0; print(f"   E4 tests in the recovered coordinates against the words from the {len(primes)} primes alone: {len(hits)} matching combinations" + (f"; base prime {sorted({primes[h[2]] for h in hits})}, overall sign {sorted({'+' if h[1] == 1 else '-' for h in hits})}" if hits else ""), flush=True)
        if name == "extra401.json":
            extra = res; etab = tab; ehits = hits
            for pan, (r, e) in zip(tab["panels"], specs):
                M = decoder.panel_matrix(res, pan); own = smith3.exponents_padic(M); det = abs(int(smith3.pari.matrix(M.shape[0], M.shape[1], [int(x) for x in M.flatten()]).matdet())); two = three = 0
                while det % 2 == 0: det //= 2; two += 1
                while det % 3 == 0: det //= 3; three += 1
                print(f"   panel with exponents {e}: |det| = 2^{two} x 3^{three} x {det}; own elimination gives {[x for x in own if x]} with {own.count(0)} zeros; the two routines agree: {sorted(x for x in own if x) == e and sum(x is not None for x in own) == r}", flush=True)
                results.setdefault("det", []).append((two, three, det, sorted(x for x in own if x) == e))
    r = results; ok1 = r.get("extra401.json") is not None and sorted(map(str, r["extra401.json"])) == sorted(map(str, [(401, [512]), (401, [74, 78, 360])])) and all(x == (400, 512, 1, True) for x in r.get("det", [None]))
    print(f"\nE1 extra401: {r.get('extra401.json')}, determinants {[(a, b, c) for a, b, c, _ in r.get('det', [])]}: {say_held(ok1)}")
    ok2 = r.get("extra9.json") is not None and sorted(map(str, r["extra9.json"])) == sorted(map(str, [(5, [1]), (6, [1]), (7, [2]), (8, [2]), (9, [3])]))
    print(f"E2 extra9: {r.get('extra9.json')}: {say_held(ok2)}")
    blind = [r.get(f"blind{d}.json") for d in (5, 9, 41, 401)]; ok3 = all(b is not None for b in blind)
    if ok3:
        counts = [len(b) for b in blind]; largest = [max([max(e) for rk, e in b if e] or [0]) for b in blind]; singles = sorted(e[0] for rk, e in blind[3] if len(e) == 1); every = set(range(1, 101)) <= set(singles)
        kinds = collections.Counter("one exponent" if len(e) == 1 and rk == 401 else "several exponents" if len(e) > 1 and rk == 401 else "full rank, no factor of three" if rk == 401 else "a missing direction" for rk, e in blind[3])
        ok3 = counts == [2, 5, 16, 106] and largest == [1, 2, 10, 100] and every
        print(f"E3 blind files: panels {counts}; largest exponent {largest}; every depth 1 to 100 as a single exponent in blind401: {every}; kinds of panel in blind401: {dict(kinds)}: {say_held(ok3)}")
    else: print("E3 blind files: a table did not decode: FAILED")
    print(f"E4 tests equal the word differences from the primes alone: {e4}: {say_held(all(e4.values()) and len(e4) == 6)}")
    # not a prediction: the recovered panels against my own rebuilt panels
    try:
        import selftest
        P = selftest.panels(); canon = lambda s: tuple(int(x) for x in s) if s[-1] == 1 else tuple(-int(x) for x in s); mine = [frozenset(canon(row) for row in S.tolist()) for S in P]
        seen = set()
        for ai, sg, p0 in ehits:
            pos = decoder.alignments(extra)[ai]
            for pan in etab["panels"]:
                M = decoder.panel_matrix(extra, pan); A = np.zeros_like(M); A[:, pos] = M; rec = frozenset(canon(row) for row in A.tolist())
                seen.add(tuple(len(rec & m) for m in mine))
        print(f"look (not a prediction): rows of each recovered 401-group panel that are rows of my rebuilt (separate, linked) panels, under the matching alignments: {sorted(seen)}")
    except Exception as err: print("look: comparison with my rebuilt panels not made:", repr(err)[:200])
