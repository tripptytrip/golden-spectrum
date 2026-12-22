"""Exact rational probabilities, recovery of the Smith valuations, and finite checks."""
from itertools import combinations_with_replacement, product
from fractions import Fraction as Q
from collections import Counter
from analyse import signs
from witnesses import neighbours

def law(e):
    """Positive-frequency tiers by first appearance, centre first.
    Each pair is (number of assignments, mass per assignment conditional on coverage).
    Nonzero integer Smith entries have 3-adic valuations e in ascending order.
    """
    assert e and e[0]==0 and sorted(e)==list(e)
    counts=[1]
    gaps=[Q(1)]
    # Compute per-point probability added in each run of equal ranks.
    q=Q(1)
    levels=sorted(set(e))
    for j,v in enumerate(levels):
        n=3**sum(a<=v for a in e)
        counts.append(n)
        ratio=Q(1,9*n)
        at_end=q*ratio**(levels[j+1]-v) if j+1<len(levels) else Q(0)
        gaps.append((q-at_end)/(9*n-1))
        q=at_end
    mass=[sum(gaps[i:]) for i in range(len(gaps))]
    size=[1]+[v-u for u,v in zip(counts,counts[1:])]
    Z=sum(a*b for a,b in zip(size,mass))
    return [(n,m/Z) for n,m in zip(size,mass)]

def logpower(n,b):
    r=0
    while n>1:
        n,c=divmod(n,b)
        assert c==0
        r+=1
    assert n==1
    return r

def invert(tiers):
    assert tiers[0][0]==1 and sum(n*p for n,p in tiers)==1
    p=[v for _,v in tiers]+[Q(0)]
    assert 10*p[0]-9*p[1]==9
    weight=p[0]-p[1]
    result=[]
    n=1
    exponent=0
    for j in range(1,len(tiers)):
        n+=tiers[j][0]
        rank=logpower(n,3)
        result.extend([exponent]*(rank-len(result)))
        step=9*n
        next_weight=weight-(step-1)*(p[j]-p[j+1])
        if j+1<len(tiers):
            ratio=weight/next_weight
            assert ratio.denominator==1
            exponent+=logpower(ratio.numerator,step)
        else:
            assert next_weight==0
        weight=next_weight
    return tuple(result)

def finite(panel,e,k):
    # All 5 input residues. No Smith operations are used to count the fibre.
    m=3**k
    seen=Counter()
    for y in product(range(m),repeat=5):
        v=[]
        for i in panel:
            a=sum(t*b for t,b in zip(signs(i),y))%m
            if a%(m//3):break
            v.append(a//(m//3))
        else: seen[tuple(v)]+=1
    assert len(seen)==3**sum(a<k for a in e)
    assert set(seen.values())=={3**(5*k-sum(max(0,k-a) for a in e))}
    return seen

def main():
    e=(0,0,0,0,1)
    p=law(e)
    print('Five neighbours, multiplicity and per-assignment probability')
    for n,v in p:print(n,v)
    assert [t/p[-1][1] for _,t in p]==[1595781,2187,1]
    assert p[-1][1]*162==Q(2,21863)
    assert law((0,)*5)[0][1]==Q(2187,2429)
    print('Direct enumeration of inputs modulo 3 and 9')
    for name,panel,spectrum in [('square',(0,1,2,3),(0,)*3),
                                 ('simplex',(0,1,2,4,8),(0,)*5),
                                 ('neighbours',neighbours(0),e)]:
        for k in (1,2):
            rows=finite(panel,spectrum,k)
            if name=='neighbours' and k==1:
                assert all((sum(u[:-1])-u[-1])%3==0 for u in rows)
            print(name,3**k,len(rows),'assignments,',rows[(0,)*len(panel)],'inputs each')
    # At least four initial unit Smith entries are necessary once rank exceeds four.
    n=0
    for r in range(4,13):
        for tail in combinations_with_replacement(range(6),r-4):
            es=(0,)*4+tail
            assert invert(law(es))==es
            n+=1
    print('Exact inversions on synthetic Smith lists',n)
    for d in (5,8,11,29):
        t=d-2
        e=0
        while t%3==0:
            t//=3
            e+=1
        dist=law((0,)*(d-1)+(e,))
        ratio=dist[1][1]/dist[2][1]
        assert ratio==1+(3**(d+2)-1)*sum(3**((d+1)*i) for i in range(e))
        print('Neighbour panel',d,'last valuation',e,'middle to bottom',ratio)
if __name__=='__main__':
    main()
