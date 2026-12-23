"""The registered run of predictions.md: my decoder (gs59-decoder/decoder.py, unchanged) on the masked tables of
golden-spectrum note 60.   Run: python run60.py"""
import os
import sys
import json
import random
import hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for rel in ("../gs59-decoder", "../gs59-bridge"): sys.path.insert(0, os.path.join(HERE, rel))
import decoder
import smith3
import bridge
say = lambda v: "held" if v else "FAILED"


def data60():
    for rel in ("../../gs60/data", "../../golden-spectrum/gs60/data"):
        d = os.path.normpath(os.path.join(HERE, rel))
        if os.path.isdir(d): return d
    sys.exit("gs60/data not found")


def spectrum(M):
    e = smith3.exponents_pari(M); return sum(x is not None for x in e), sorted(x for x in e if x)


def det_parts(M):
    det = abs(int(smith3.pari.matrix(M.shape[0], M.shape[1], [int(x) for x in M.flatten()]).matdet())); two = three = 0
    while det and det % 2 == 0: det //= 2; two += 1
    while det and det % 3 == 0: det //= 3; three += 1
    return two, three, det


if __name__ == "__main__":
    dd = data60(); Q, rows = bridge.read("primes401.txt"); PIS = [bridge.generator(q) for q in Q]; W = [bridge.word_from_prime(p, PIS)[0] for p, rec in rows]; primes = [p for p, rec in rows]; out = {}
    for name in ("observations.json", "family.json"):
        raw = open(os.path.join(dd, name), "rb").read(); tab = json.loads(raw); print(f"== {name} (sha256 {hashlib.sha256(raw).hexdigest()[:16]}): {len(tab['answers'])} tests, {len(tab['answers'][0])} groups, {len(tab['reference'])} references, {len(tab['panels'])} panels", flush=True)
        try: res = decoder.decode(tab["answers"], tab["reference"], say=lambda *a: print("  ", *a, flush=True))
        except decoder.DecodeError as err: print("   DECODER STOPPED:", err, flush=True); out[name] = None; continue
        specs = []
        for pan in tab["panels"]:
            M = decoder.panel_matrix(res, pan); r, e = spectrum(M); two, three, rest = det_parts(M); line = f"   panel of {len(pan)} groups: rank {r}, positive exponents {e}, |det| = 2^{two} x 3^{three} x {rest}"
            if name == "observations.json":
                own = smith3.exponents_padic(M, P=1000); agree = sorted(x for x in own if x) == e and sum(x is not None for x in own) == r; line += f"; own elimination modulo 3^1000: {[x for x in own if x]}, agrees: {agree}"
            else: agree = True
            specs.append((r, e, (two, three, rest), agree)); print(line, flush=True)
        hits = decoder.match_words(res, W); print(f"   tests in the recovered coordinates against the words from the {len(primes)} primes alone: {len(hits)} matching combinations" + (f"; base prime {sorted({primes[h[2]] for h in hits})}" if hits else ""), flush=True)
        out[name] = (res, tab, specs, hits)
    o = out.get("observations.json"); f1 = o is not None and [(r, e, dt, a) for r, e, dt, a in o[2]] == [(401, [831], (400, 831, 1), True), (401, [234, 318], (400, 552, 1), True), (401, [552], (400, 552, 1), True)]
    print(f"\nF1 observations.json: {[(r, e, dt) for r, e, dt, a in o[2]] if o else None}: {say(f1)}")
    fam = out.get("family.json"); f2 = fam is not None and [(r, e) for r, e, dt, a in fam[2]] == [(401, [831]), (401, [831])]
    print(f"F2 family.json: {[(r, e, dt) for r, e, dt, a in fam[2]] if fam else None}: {say(f2)}")
    f3 = f4 = False
    if fam is not None:
        res, tab, specs, hits = fam; A, B = (list(p) for p in tab["panels"]); common = sorted(set(A) & set(B)); a_only = [g for g in A if g not in common]; b_only = [g for g in B if g not in common]; S = res["signs"]; d = res["d"]
        P = S[:, a_only].T @ S[:, b_only]; near = np.abs(P) == d - 2; pairs = []; axes = set(); one_to_one = near.sum(axis=1).tolist() == [1] * len(a_only) and near.sum(axis=0).tolist() == [1] * len(b_only)
        if one_to_one:
            for i, g in enumerate(a_only):
                j = int(np.argmax(near[i])); h = b_only[j]; sg = 1 if P[i, j] > 0 else -1; diff = np.nonzero(S[:, g] != sg * S[:, h])[0]; axes.add(tuple(diff.tolist())); pairs.append((g, h))
        f3 = len(common) == 2 and len(a_only) == len(b_only) == 399 and one_to_one and len(axes) == 1 and len(next(iter(axes))) == 1
        print(f"F3 the two panels share {len(common)} groups; the others pair off one to one at distance one switch: {one_to_one}; distinct switches used by the pairs: {len(axes)}: {say(f3)}")
        if one_to_one:
            rng = random.Random(60); good = 0; seen = []
            for _ in range(20):
                pick = [rng.choice(pr) for pr in pairs]; r, e = spectrum(decoder.panel_matrix(res, common + pick)); good += (r, e) == (401, [831]); seen.append((sum(g in set(a_only) for g in pick), e))
            f4 = good == 20; print(f"F4 random mixtures with the single exponent 831: {good} of 20 (groups taken from the first panel, exponents): {seen[:6]} ...: {say(f4)}")
    else: print("F3, F4: family.json did not decode: FAILED")
    f5 = all(v is not None and len(v[3]) > 0 for v in (o, fam)); print(f"F5 tests equal the word differences from the primes alone: {[len(v[3]) if v else None for v in (o, fam)]} matching combinations: {say(f5)}")
