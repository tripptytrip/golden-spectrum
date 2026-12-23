"""All seven-column corners, up to row permutations and complements."""
from collections import Counter
from itertools import combinations, product
from math import gcd
from pathlib import Path
from certificate import z,det,patterns
from design import special

C = special[:4]                           # three selected columns and majority
J = tuple(j for j in range(396) if j not in C)
N = 3**832
survivor = (6,6,6,9)

def coefficients():
    k = [int(x) for x in Path('inputs/cofactors.txt').read_text().splitlines()]
    assert len(k)==397 and sum(k)==0
    return k

def limits(k):
    S = sum(abs(a) for a in k)//2
    P = sum(max(0,k[j]) for j in J)
    expected = {w for w in patterns() if sum(w)*S >= N and N % gcd(*w) == 0}
    assert len(expected)==18 and 19*S < N < 20*S and 32*S < 2*N

    # Normalize the first special bit to 0 by complementing the entire row.
    bits = [(0,)+r for r in product((0,1),repeat=6)]
    residual = [z(*r) for r in bits]
    minors = {(i,j,l):det(residual[i],residual[j],residual[l])
              for i,j,l in combinations(range(64),3)}
    # A repeated corner has at most two nonzero minors, each at most nine.
    assert max(map(abs,minors.values()))==9 and 18*S < N
    best = {}
    counts = Counter()
    hits = Counter()
    total = 0
    for i,j,l,m in combinations(range(64),4):
        total += 1
        w = (minors[j,l,m],-minors[i,l,m],minors[i,j,m],-minors[i,j,l])
        W = sum(map(abs,w))
        if W < 20 or gcd(*w) not in (1,3,9):
            continue
        key = tuple(sorted(map(abs,w)))
        assert key in expected
        counts[key] += 1
        # Sum the original bits with signed weights and shift all digits
        # by the same constant. This shift has zero dot product with k.
        shift = -sum(t for t in w if t<0)
        a,b,c,d = w
        s = tuple(shift+a*x+b*y+c*r+d*t
                  for x,y,r,t in zip(bits[i],bits[j],bits[l],bits[m]))
        # To bound the two determinant signs, use digits D and W-D.
        for digits in (s,tuple(W-t for t in s)):
            upper = W*P+sum(t*k[h] for t,h in zip(digits,C))
            best[key] = max(best.get(key,0),upper)
            if upper >= N:
                assert key==survivor and all(t%3==0 for t in digits)
                hits[tuple(t//3 for t in digits)] += 1
    assert total == 635376 and best.keys()==expected
    assert {pat for pat in best if best[pat]>=N} == {survivor}
    assert set(hits)=={(4,4,4,3,5,5,5),(4,5,5,4,5,5,6),
                       (5,4,5,4,5,6,5),(5,5,4,4,6,5,5)}
    return total,counts,best,hits

def fixed(num,den,places=9):
    q = num*10**places//den
    whole,frac = divmod(q,10**places)
    return f'{whole}.{frac:0{places}d}'

if __name__=='__main__':
    k=coefficients()
    total,counts,best,hits=limits(k)
    print('Distinct normalized corner sets',total)
    print('weights / corner sets / exact maximum divided by 3^832 (truncated)')
    for p in sorted(best,key=best.get,reverse=True):
        print(*p,' / ',counts[p],' / ',fixed(best[p],N))
    print('Patterns excluded by the corner bound',sum(u<N for u in best.values()))
    print('Surviving seven digits, divided by three / counts')
    for digits,count in sorted(hits.items()):
        print(*digits,' / ',count)
