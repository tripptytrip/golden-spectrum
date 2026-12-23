"""Look after scoring: prediction C(3) failed.  Are the two settings of each pair answered with members 1 and 2
exchanged (answer of one = minus the answer of the other modulo 3)?  That is what the model's own reversal rule
[s, u] = [-s, -u] would give if the two starting numbers are conjugates, not equal."""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
for rel in ("../gs59-bridge", "../gs59-decoder"): sys.path.insert(0, os.path.join(HERE, rel))
import bridge
from folds import groups, mul
Q, rows = bridge.read("primes9.txt"); PIS = [bridge.generator(q) for q in Q]; PIS10 = PIS + [mul(PIS[0], PIS[1])]; G10 = groups(10)
def start(s):
    z = (1, 0)
    for (t, r), si in zip(PIS10, s): z = mul(z, (t, r if si == 1 else -r))
    return z
canon = lambda z: min([(z[0], z[1]), (-z[0], -z[1]), (z[0], -z[1]), (-z[0], z[1])]); cls = collections.defaultdict(list)
for gi, s in enumerate(G10): cls[canon(start(s))].append(gi)
pairs = [v for v in cls.values() if len(v) == 2]; kinds = collections.Counter()
for a, b in pairs:
    za, zb = start(G10[a]), start(G10[b]); kinds["equal up to sign" if (za == zb or za == (-zb[0], -zb[1])) else "conjugate up to sign"] += 1
print("the 64 pairs: starting numbers are", dict(kinds))
isprime = lambda n: n > 1 and all(n % q for q in range(2, int(n ** .5) + 1)); same = neg = other = primes = 0
for p in range(7, 9000):
    if not (p % 5 in (1, 4) and (p - 1) % 3 == 0 and isprime(p)) or p in Q: continue
    ans, deg = bridge.answers_from_recurrence(p, PIS10, G10)
    if deg or any(len(a) != 1 for a in ans): continue
    primes += 1
    for a, b in pairs:
        ua, ub = ans[a][0], ans[b][0]
        if ua == ub == 0: same += 1; neg += 1
        elif ua == ub: same += 1
        elif (ua + ub) % 3 == 0: neg += 1
        else: other += 1
print(f"{primes} primes x 64 pairs = {primes * 64} comparisons: answers equal in {same}; answers swapped (1 <-> 2, 0 stays) in {neg}; neither in {other}")
