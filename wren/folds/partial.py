"""The follow-up of predictions-partial.md.   Run: python partial.py"""
import os, sys, math, collections
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for rel in ("../gs59-bridge", "../gs59-decoder", "../members"): sys.path.insert(0, os.path.join(HERE, rel))
import bridge
import best as B
import kinds as K
say = lambda v: "held" if v else "FAILED"

if __name__ == "__main__":
    Q9, _ = bridge.read("primes9.txt"); base3 = [bridge.generator(q) for q in Q9[:3]]; G4 = K.groups_of(4); ga, gb = G4.index([1, -1, 1, 1]), G4.index([1, -1, -1, 1])
    primes = [p for p in B.sieve(2000000) if p > 5 and p % 5 in (1, 4) and p not in Q9]; logs3 = {}
    for p in primes:
        lg = B.logs_full(p, base3)
        if lg is not None: logs3[p] = lg
    print(f"split primes with logarithms below 2,000,000: {len(logs3):,}", flush=True); res = {}
    for e1, status in ((2, "look"), (8, "look"), (29, "registered"), (1259, "registered")):
        e = (e1, 1, 0); D = 2 * (e1 + 1); E = np.array([[int(i == j) for j in range(3)] for i in range(3)] + [list(e)], dtype=object)
        if status == "registered":
            els = base3 + [K.element(base3, e)]; agree = tot = 0
            for p in [p for p in logs3 if p < 10000]:
                tot += 1; agree += K.responses(p, logs3[p], E, G4) == [sorted(a) for a in bridge.answers_from_recurrence(p, els, G4)[0]]
            v0 = agree == tot
        else: v0 = None
        sep = rule_ok = cov = cov_sep = 0; cause = collections.Counter()
        for p, lg in logs3.items():
            resp = K.responses(p, lg, E, G4); ra, rb = resp[ga], resp[gb]; separated = sorted((-u) % 3 for u in ra) != rb; covering = all(len(a) == 1 for a in resp); cov += covering; cov_sep += covering and separated
            N = (p - 1) // 2; Gd = math.gcd(N, 6 * lg[0]); T = 3 * D * lg[1]; predicted = bool(ra or rb) and T % Gd != 0; rule_ok += predicted == separated; sep += separated
            if separated:
                g = Gd // math.gcd(Gd, T) if T else Gd; r = next(q for q in range(2, g + 1) if g % q == 0); cause["2" if r == 2 else "3" if r == 3 else "5 or more"] += 1
        res[e1] = dict(D=D, sep=sep, rule=rule_ok, n=len(logs3), cov=cov, cov_sep=cov_sep, v0=v0)
        print(f"exponent {e1:5d}, gap D = {D:5d} ({status}): separating primes {sep:5d} of {len(logs3):,}; rule right for {rule_ok:,} of {len(logs3):,}; smallest prime through which the gap is seen: {dict(sorted(cause.items()))}; covering primes {cov:,}, of which separate {cov_sep}" + (f"; criterion against the recurrence below 10,000: {agree} of {tot}" if v0 is not None else ""), flush=True)
    n = len(logs3)
    print(f"\nR0 (look) rule holds for every prime at D = 6 and D = 18: {res[2]['rule'] == n and res[8]['rule'] == n}")
    print(f"V0 criterion agrees with the recurrence for the two new versions: {say(res[29]['v0'] and res[1259]['v0'])}")
    print(f"R1 rule holds for every prime at D = 60 and D = 2520: {say(res[29]['rule'] == n and res[1259]['rule'] == n)}")
    print(f"R2 separating primes: D = 18: {res[8]['sep']}, D = 60: {res[29]['sep']}, D = 2520: {res[1259]['sep']}: {say(res[29]['sep'] < res[8]['sep'] and 2 * res[1259]['sep'] < res[29]['sep'])}")
    print(f"R3 no covering prime separates in the new versions: {say(res[29]['cov_sep'] == 0 and res[1259]['cov_sep'] == 0)}")
