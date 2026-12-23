"""Independent score on the original GS62 integer data."""
from design import catalogue,special
from pathlib import Path
from large import solve
from math import gcd
from itertools import combinations

def ternary_order(x,a):
    if not x:return a
    e=0
    while x%3==0 and e<a:
        x//=3
        e+=1
    return e


def authority():
    root=Path('inputs')
    k=list(map(int,(root/'cofactors.txt').read_text().split()))
    assert len(k)==397
    panels=catalogue(root)
    mod=3**833
    def row(r):
        a,b,c,v,e,f,g=[r>>j&1 for j in special]
        return [sum(x for j,x in enumerate(k) if r>>j&1),e-a-b+v,f-a-c+v,g-b-c+v]
    block=[row(r) for r in panels[-1][-4:]]
    for sub in combinations(block,3):
        try:
            coef=solve([r[1:] for r in sub],[-r[0] for r in sub],mod)
            break
        except StopIteration: pass
    else: raise ValueError('Missing minor')
    def value(r):
        t,*z=row(r)
        return (t+sum(u*v for u,v in zip(z,coef)))%mod
    assert all(value(r)==0 for r in panels[-1])
    for j,p in enumerate(panels):
        assert ternary_order(sum(value(r)<<i for i,r in enumerate(p[-4:])),833)==j
    return value
