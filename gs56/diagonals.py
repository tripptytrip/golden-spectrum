"""Check how paired bit flips distinguish local cube laws.
Verify the eight-group checks on all four-block partitions for d = 5,6,7.
Also test a complete anonymous four-hit family and a counterfeit."""
from itertools import product,combinations
from collections import Counter,defaultdict
from random import Random
from math import comb
import json
from cubes import FACES,possibilities,norm,LAWS
from shapes import rule,accepts,counts
from recover import solve


def diagonal_check():
    # Express all eight corners in the four free seed values.
    def derived(face,co,Y):
        z=face[-1]
        Y[z]=tuple(-co[-1]*sum(c*Y[i][k] for i,c in zip(face[:3],co))%3
                    for k in range(4))
    hist=Counter()
    for laws in possibilities():
        Y={j:tuple(int(i==k) for k in range(4)) for i,j in enumerate([0,1,2,4])}
        for j in [0,2,4,1]:derived(FACES[j],laws[j],Y)
        assert all(sum(c*Y[i][k] for c,i in zip(co,f))%3==0
                   for co,f in zip(laws,FACES) for k in range(4))
        passes=0
        for i,j in combinations([1,2,4],2):
            r=7^i^j
            for v in [0,i]:
                f=[v,v^i^j,v^r,v^r^i^j]
                passes+=any(all(sum(a*Y[x][k] for a,x in zip(t,f))%3==0
                                for k in range(4)) for t in LAWS if t[-1]==0)
        hist[passes]+=1
    assert hist=={6:128,4:384}
    return dict(sorted(hist.items()))


def partitions(d):
    def visit(blocks,i):
        if i==d:
            if len(blocks)==4:yield blocks
            return
        for j in range(len(blocks)):
            q=blocks.copy()
            q[j]|=1<<i
            yield from visit(q,i+1)
        if len(blocks)<4:yield from visit(blocks+[1<<i],i+1)
    yield from visit([],0)


def cosets(blocks,d):
    n=1<<(d-1)
    visited=set()
    for a in range(n):
        if a in visited:continue
        V=[a]
        for b in blocks[:3]:V+=[x^b for x in V]
        visited.update(min(x,x^(2*n-1)) for x in V)
        yield a


def through_chart(base,free,d,h):
    # Each block packs a disjoint nonempty set of sign coordinates.
    # Enumerate the six faces and six diagonal squares in one chart.
    n=1<<(d-1)
    x=[base]
    for b in free:x+=[t^b for t in x]
    C=[(x[i] if x[i]<n else x[i]^(2*n-1),1 if x[i]<n else h) for i in range(8)]
    extra=[]
    for i,j in combinations((1,2,4),2):
        k=7^i^j
        for v in (0,i):extra.append((v,v^i^j,v^k,v^k^i^j))
    result={}
    for f in FACES+extra:
        raw=sorted((C[u][0],C[u][1]*sig) for u,sig in zip(f,(1,-1,-1,1)))
        key=tuple(x for x,y in raw)
        co=norm([s for x,s in raw],0)
        result[key]=co
    assert len(result)==12
    return result


def test_charts(d):
    seen=set()
    charts=0
    for blocks in partitions(d):
        for base in cosets(blocks,d):
            charts+=1
            choices=[list(t) for t in combinations(blocks,3)]
            good=[through_chart(base,C,d,-1) for C in choices]
            false=[through_chart(base,C,d,1) for C in choices]
            assert all(t==good[0] for t in good)
            assert all(set(t)==set(good[0]) for t in false)
            assert any(t!=false[0] for t in false)
            for F,v in good[0].items():
                k=rule(F)
                assert k>=2
                assert tuple(1 if i in (0,k-1) else 2 for i in range(4))==v[:4]
                seen.add(F)
    assert len(seen)==counts(d)[0]
    return dict(eight_group_sets=charts,rectangles=len(seen))


def family(d):
    for t in combinations(range(1<<(d-1)),4):
        k=rule(t)
        if k:
            for v in product(range(3),repeat=4):
                if accepts(k,v):yield tuple(3*i+j for i,j in zip(t,v))


def eligible(rows):
    results,B,z,W=solve(rows)
    d=len(B).bit_length()
    assert len(rows)==counts(d)[3]
    return True


def check_example():
    rng=Random(5602)
    perm=list(range(48))
    rng.shuffle(perm)
    allrows=[tuple(sorted(perm[i] for i in t)) for t in family(5)]
    assert len(set(allrows))==12420 and eligible(allrows)
    # Swap one admissible row set for an illegal one at the same support.
    real=tuple(sorted(perm[i] for i in (0,3,6,9)))
    false=tuple(sorted(perm[i] for i in (0,3,6,10)))
    assert false not in allrows
    allrows[allrows.index(real)]=false
    try:eligible(allrows)
    except AssertionError:return 'complete shuffled family passed, replaced set rejected'
    raise AssertionError('wrongly accepted')


if __name__=='__main__':
    assert __debug__
    stats={'diagonals_passed_of_six':diagonal_check(),'complete':check_example()}
    for d in [5,6,7]:stats[d]=test_charts(d)
    print(json.dumps(stats,indent=2))
