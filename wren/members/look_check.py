"""Look after the run: the cross-check line in members.txt said the fast method and the term-by-term recurrence agreed
on only 49 of 75 cases.  My comparison was order-sensitive (the fast method lists members in the order it meets them).
Redone here as sets, on more primes, and also restricted to the covering primes used for the predictions."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from members import answers, brute, isprime, bridge
Q, _ = bridge.read("primes5.txt"); PIS = [bridge.generator(q) for q in Q]; d = len(Q)
groups = [[-1 if (x >> i) & 1 else 1 for i in range(d - 1)] + [1] for x in range(2 ** (d - 1))]
primes = [p for p in range(7, 80000) if p % 5 in (1, 4) and isprime(p) and p not in Q]
same = tot = cov = cov_same = 0; bad = []
for p in primes[:60]:
    for L in (2, 3, 5):
        a = [sorted(x) for x in answers(p, PIS, L, groups)]; b = [sorted(x) for x in brute(p, PIS, L, groups)]; tot += 1; same += a == b
        if a != b: bad.append((p, L))
        if all(len(x) == 1 for x in a): cov += 1; cov_same += a == b
print(f"as sets, 60 smallest split primes x three member counts: {same} of {tot} agree; among covering cases: {cov_same} of {cov}; disagreements: {bad[:10]}")
