"""Incidence-only repair for a projective plane with up to two points and
two lines erased in equal counts. No zero direction. Bit 1 is incidence internally."""
from itertools import combinations
from fields import field
from math import isqrt
import sys

def repair(R):
    n=len(R)
    q=isqrt(n-1)
    t=q*q+q+1-n
    assert q>=2 and 0<=t<=2
    if not t:return q,[],[]
    # Rows and columns packed using local positions.
    C=[sum(1<<i for i,r in enumerate(R) if r>>j&1) for j in range(n)]
    def missing(A):
        counts=[q+1-x.bit_count() for x in A]
        if t==1:return [sum(1<<j for j,a in enumerate(counts) if a)],counts
        both=sum(1<<j for j,a in enumerate(counts) if a==2)
        group=[j for j,a in enumerate(counts) if a==1]
        first=group[0] if group else None
        V=[both,both]
        for j in group:
            same=first==j or not A[first]&A[j]
            V[0 if same else 1]|=1<<j
        return V,counts
    mc,loss=missing(R)
    mr,_=missing(C)
    for j,line in enumerate(mc):
        if line.bit_count()+t==q+1:
            incident=range(t)
        elif t==1:
            incident=[0] if line.bit_count()==q else []
        else:
            i=next(i for i in range(n) if (line>>i)&1 and loss[i]==1)
            incident=[a for a,r in enumerate(mr) if not R[i]&r]
        for a in incident:mr[a]|=1<<(j+n)
    return q,mc,mr

def plane(q):
    F=field(q);P=list(F.points(3))
    return [sum(1<<j for j,y in enumerate(P) if not F.dot(x,y)) for x in P]

def verify(q,t):
    whole=plane(q)
    N=len(whole)
    n=N-t
    # For each deletion, keep the other indices in increasing order.
    cases=[]
    for lost in combinations(range(N),t):
        keep=[j for j in range(N) if j not in lost]
        compact=[sum(((r>>j)&1)<<i for i,j in enumerate(keep)) for r in whole]
        cases.append((lost,keep,compact))
    count=0
    for a,R,U in cases:
        for b,C,V in cases:
            reported,mc,mr=repair([V[i] for i in R])
            assert reported==q
            # Projective dot product gives a symmetric full plane.
            assert len(set(mc))==t and set(mc)=={U[j] for j in b}
            order=[next(j for j in b if U[j]==line) for line in mc]
            target={V[i]+sum(((whole[i]>>j)&1)<<(n+h) for h,j in enumerate(order)) for i in a}
            assert len(mr)==t and set(mr)==target
            count+=1
    return count

if __name__=='__main__':
    total=0
    for q in [2,3,4,5] if '--full' in sys.argv else [2,3,4]:
        counts=[verify(q,t) for t in range(3)]
        total+=sum(counts)
        print('q',q,'deletions 0,1,2',*counts,flush=True)
    print('Total',total)
