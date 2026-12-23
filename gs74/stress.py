"""Extra complete check of the effective degree-five cases that can have holes.
Enumerate actual unit hits projectively before quotienting, unlike generate.py."""
from itertools import product
from collections import Counter
from fields import field
from generate import unit,perm
from recover import solve
from check import correspondence

def polys(F):
    for p in product(F.K,repeat=5):
        if not p[0]:continue
        f=p+(1,)
        if F.q==4:
            # A missing direction in degree five needs three linear and one
            # irreducible quadratic factor. Count monic irreducible divisors by roots.
            if not all(divides(F,f,(a,1)) for a in range(1,4)):continue
            if not any(divides(F,f,(a,b,1)) and
                       all(not divides(F,(a,b,1),(c,1)) for c in F.K)
                       for a,b in product(F.K,repeat=2)):continue
        yield f

def divides(F,f,g):
    x=list(f)
    for j in reversed(range(len(g)-1,len(f))):
        c=F.neg[x[j]]
        for h,y in enumerate(reversed(g)):x[j-h]=F.add[x[j-h]][F.mul[c][y]]
    return not any(x)

def stress(q):
    F=field(q)
    hist=Counter()
    np=n=0
    for f in polys(F):
        np+=1
        units=[x for x in F.points(5) if unit(F,x,f)]
        for v in F.points(4):
            ell=(0,)+v
            s=list(ell)
            for i in range(4):s.append(F.neg[F.dot(s[i:],f[:-1])])
            H=[s[i:i+5] for i in range(5)]
            if F.rank(H)!=5:continue
            n+=1
            hits=[x for x in units if not F.dot(ell,x)]
            # Eliminate the identity and one coefficient determined by the output.
            p=ell.index(1)
            B=[i for i in range(1,5) if i!=p]
            def row(x):return F.norm(tuple(x[i] for i in B))
            def col(x):
                z=[F.dot(x,h) for h in H]
                return F.norm(tuple(F.add[z[i]][F.mul[F.neg[ell[i]]][z[p]]] for i in B))
            reps={row(x):x for x in hits}
            size=len(reps)
            holes=q*q+q+2-size
            assert 0<=holes<={2:2,3:1,4:2}[q]
            hist[holes]+=1
            V=list(reps.values())
            U=[V[i] for i in perm(size,str(n)+'-rows')]
            W=[V[i] for i in perm(size,str(n)+'-columns')]
            HW=[[F.dot(h,x) for h in H] for x in W]
            grid=[''.join('1' if F.dot(x,y) else '0' for y in HW) for x in U]
            D=solve(grid)
            assert D['k']==3 and D['q']==q
            T=dict(rows=list(map(row,U)),cols=list(map(col,W)),miss=set(F.points(3))-reps.keys())
            correspondence(F,D,T)
    assert np=={2:16,3:162,4:6}[q]
    print('q',q,'polynomials',np,'full rank grids',n,'by missing points',sorted(hist.items()),flush=True)

if __name__=='__main__':
    for q in (2,3,4):stress(q)
