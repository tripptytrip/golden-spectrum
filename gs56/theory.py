"""Small independent checks of the local law, quotient classification,
global dimension and minimal number of changed squares. No prime data."""
from itertools import combinations,permutations,product
from collections import Counter
from functools import lru_cache
from math import comb
from basics import plus,negate
from cubes import LAWS,catalog
from recover import faces
import json


def count_laws():
    permutations3=list(permutations(range(3)))
    latin=[a+b+c for a,b,c in product(permutations3,repeat=3)
           if all(len({a[i],b[i],c[i]})==3 for i in range(3))]
    arrays={tuple(t[z][3*x+y] for x,y,z in product(range(3),repeat=3))
            for t in product(latin,repeat=3)
            if all(len({row[k] for row in t})==3 for k in range(9))}
    affine={tuple((c-x-a*y-b*z)*e%3 for x,y,z in product(range(3),repeat=3))
            for _,a,b,e,c in LAWS}
    assert arrays==affine and len(arrays)==24
    return len(latin),len(arrays)


def count_cubes():
    # Compare all 24^3 ways to fill the bottom three faces.
    # Express the opposite corner as an affine form in four seeds.
    unit=[tuple(int(i==j) for i in range(5)) for j in range(4)]
    def possible(a,b,c):
        return {tuple((u*i+v*j+w*k+(z if t==4 else 0))%3
                 for t,(i,j,k) in enumerate(zip(a,b,c))): (u,v,w,z)
                 for u,v,w in product((1,2),repeat=3) for z in range(3)}
    A,B,C,D=unit
    data=[list(possible(A,m,n)) for m,n in combinations((B,C,D),2)]
    pos=0
    @lru_cache(None)
    def reachable(a,b,c):return set(possible(a,b,c))
    for E,F,G in product(*data):
        pos+=len(reachable(B,E,F)&reachable(C,E,G)&reachable(D,F,G))
    assert pos==catalog()[1].bit_count()==41472,pos
    return pos


def min_changed():
    # Fix the positive return system. Try all relative sign gauges on
    # the five-factor folded cube. Offsets cannot rescue a changed normal.
    tests=[]
    for t,fold in faces(16):
        allbits=sum(1<<i for i in t)
        contract=(1<<t[2])+(1<<t[3]) if fold else 0
        tests.append((allbits,contract))
    hist=Counter()
    for signs in range(1<<16):
        n=sum(((signs^mask)&a) not in (0,a) for a,mask in tests)
        hist[n]+=1
    assert min(hist)==16 and hist[16]==10
    return dict(sorted(hist.items()))


def quotient(d,r,t,H):
    N=1<<d
    s=d-r-2*t
    def T(x):
        y=x^((1<<r)-1)
        for j in range(r+s,d,2):
            if x>>j&1!=x>>(j+1)&1:y^=3<<j
        return y
    reps=[x for x in range(N) if x<T(x)]
    n=len(reps)
    assert n*2==N and min((x^T(x)).bit_count() for x in reps)==r
    q=[None]*N
    phase=[1]*N
    for i,x in enumerate(reps):
        assert T(T(x))==x
        q[x]=q[T(x)]=i
        phase[T(x)]=H
    axes=[1<<i for i in range(d)]
    graph=[{q[x^i] for i in axes} for x in reps]
    assert all(len(g)==d for g in graph)
    laws={}
    for x in reps:
        for i,j in combinations(axes,2):
            u,v=q[x^i],q[x^j]
            assert v not in graph[u]
            assert graph[u]&graph[v]=={q[x],q[x^i^j]}
            quartet=sorted((q[y],phase[y]*sign)
                            for y,sign in ((x,1),(x^i,-1),(x^j,-1),(x^i^j,1)))
            key=tuple(z for z,w in quartet)
            co=tuple(w*quartet[0][1] for z,w in quartet)
            assert laws.setdefault(key,co)==co
    assert len(laws)==n*comb(d,2)//4
    # Ternary elimination, one unknown per vertex.
    rows={}
    for key,co in laws.items():
        v=tuple(sum(1<<i for i,a in zip(key,co) if a==b) for b in (1,-1))
        while (z:=v[0]|v[1]):
            bit=z&-z
            if v[1]&bit:v=negate(v)
            if bit not in rows:
                rows[bit]=v
                break
            v=plus(v,negate(rows[bit]))
    dim=n-len(rows)
    assert dim==(r+t if H==-1 else 1+s+t)
    return dict(flipped=r,unchanged=s,swapped_pairs=t,sign=H,
                dimension=dim,sections=3**dim)


def run():
    result={'order_three':count_laws(),'cubes':count_cubes(),'five_changes':min_changed()}
    for d in range(5,11):
        charts=[quotient(d,r,t,h) for r in range(5,d+1)
                for t in range((d-r)//2+1) for h in [-1,1]]
        assert sum(m['dimension']==d for m in charts)==1
        result[d]=charts
    return result


if __name__=='__main__':
    assert __debug__
    print(json.dumps(run(),indent=2))
