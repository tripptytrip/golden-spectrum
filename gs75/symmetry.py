"""Canonical instances for the point-side lower bound."""
from itertools import product
from plane import L, bits, indices, letters, subsets
# The coordinate assignment printed in GS74.
V=[tuple(map(int,t)) for t in '100 010 001 112 111 110 120 121 122 102 011 012 101'.split()]

def norm(a):
    c=next((z for z in a if z),0)
    return tuple((z*c)%3 for z in a)

def mapmask(s,g):return bits(g[i] for i in indices(s))

def group():
    lookup={a:i for i,a in enumerate(V)}
    for x,y,z in product(V,repeat=3):
        if x==y or z in (x,y):continue
        if any(norm(tuple((a+t*b)%3 for a,b in zip(x,y)))==z for t in (1,2)):continue
        for r,s in product([1,2],repeat=2):
            g=tuple(lookup[norm(tuple((a*i+b*r*j+c*s*k)%3 for a,b,c in zip(x,y,z)))] for i,j,k in V)
            assert len(set(g))==13 and {mapmask(h,g) for h in L}==set(L)
            yield g

def reps(G):
    for n in [6,7]:
        done=set()
        for h in subsets(n):
            for i in indices(h):
                if (h,i) in done:continue
                orbit={(mapmask(h,g),g[i]) for g in G}
                assert not done.intersection(orbit)
                done.update(orbit)
                yield h,i,len(orbit)
        assert len(done)==len(list(subsets(n)))*n
if __name__=='__main__':
    G=list(group())
    assert len(set(G))==len(G)==5616
    assert all(sum(a==b for a,b in enumerate(g))<=5 or tuple(range(13))==g for g in G)
    for h,z,n in reps(G):print(letters(h),chr(65+z),n)
