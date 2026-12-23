"""Exact local checks. Run from the GS66 directory with assertions enabled."""
from collections import Counter
from doubling import signs, make
from gaps import (total, other, basis, census, witness, status, complete, partitions,
                  inherit, G8, F8, sums)
from panels import FREE


def determinant(rows):
    # Fraction-free elimination on a copy. No floating point operations.
    a = [row[:] for row in rows]
    n = len(a)
    assert all(len(row)==n for row in a)
    divisor = sign = 1
    for k in range(n-1):
        p = next(i for i in range(k,n) if a[i][k])
        if p != k:
            a[k],a[p] = a[p],a[k]
            sign = -sign
        pivot = a[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                a[i][j],rem = divmod(a[i][j]*pivot-a[i][k]*a[k][j],divisor)
                assert rem == 0
        divisor = pivot
    return a[-1][-1]*sign

def det_check(b,F,g):
    n = len(b.weights)
    h = signs(b)
    a = [row+[1 if i in F else -1] for i,row in enumerate(h,1)]
    assert abs(determinant(a))==g*2**(n-1)


def threshold():
    for n,g,start in [(8,1,{2,3,4,8}),(12,2,{1,3,4,6,11,12})]:
        G = set(start)
        for m in range(n,129,4):
            B = sum(G)
            assert status(m,G)==(g,True,False)
            assert sums(G)==(1<<(B+1))-1-(1<<g)-(1<<(B-g))
            G.update((m+2,m+3))
        print("Gap",g,"holes",g,"and B minus",g,"through 128 weights")
    # Independently test all sign projections, without the equal-size restriction.
    passed = missing = 0
    for n in range(4,17,4):
        for mask in range(1<<n):
            G = {j for j in range(1,n+1) if mask>>(j-1)&1}
            F = sorted(other(n,G))
            g = n*(n+1)//4-sum(G)
            if g<3 or not F or len(F)<3 or min(F)<g:
                continue
            digits = sums(G)
            if all(digits>>(x+y-g)&1 for i,x in enumerate(F) for y in F[i+1:]):
                assert digits==(1<<(sum(G)+1))-1
                passed += 1
            else:
                missing += 1
    print("Pair test with singleton bound, all set sizes at 4,8,12,16",passed,"passed",missing,"failed")


def fresh():
    assert status(8,G8)==(3,True,True)
    assert status(8,{2,3,4,8})==(1,True,False)
    for n in (8,12,16,20,24):
        hits = census(n)
        print("Fresh",n,"gap / all cuts / all cuts and all digits")
        for g in range(1,n//4+2):
            full = hits[g,True,True]
            legal = full+hits[g,True,False]
            print(g,legal,full)
            assert (full>0)==(n>=12 or g==3)
            assert (legal>0)==(n>=12 or g in (1,3))
        assert max(k[0] for k,v in hits.items() if k[1] and v)==n//4+1
        if n>=16:
            assert full==partitions(n//4+1)-1
    for n in range(8,129,4):
        for g in range(1,n//4+2):
            if n==8 and g!=3:
                continue
            G = witness(n,g)
            assert status(n,G)==(g,True,True)
            assert complete(G) and g<=min(other(n,G))
    print("Every complete gap constructed through 128 weights.")
    for e in range(1,7):
        g = 3**e
        n = 4*(g-1)
        G = witness(n,g)
        assert len(G)==n//2 and complete(G) and total(n)-sum(G)==g==min(other(n,G))
        print("First possible gap",g,"at",n,"weights")


def inherited():
    for n in range(8,33,4):
        b = basis(n)
        assert all(sum(c)==total(n) and 3 in c for c in b.columns)
        assert abs(determinant(signs(b)[1:]))==2**(n-2)
        if n>8:
            prior = basis(n-4)
            assert all(p==c.intersection(range(1,n-3))
                       for p,c in zip(prior.columns,b.columns[:n-5],strict=True))
        count = Counter()
        for F,g in inherit(n):
            assert g==sum(F)-total(n) and F8<=F and 1<=g<=3
            assert status(n,other(n,F))==(g,True,True)
            cuts = {c&F for c in b.columns}
            assert len(cuts)==n-1 and F not in cuts
            if count[g]==0:
                det_check(b,F,g)
            count[g]+=1
        m = (n-8)//4
        assert [count[i] for i in (1,2,3)]==[(4**m-1)//3]*2+[(4**m+2)//3]
        print("Inherited",n,"gaps 1, 2, 3",count[1],count[2],count[3])
    b = make(16)
    assert abs(determinant(signs(b)[1:]))==2**14
    for g,G in FREE.items():
        F = other(16,G)
        det_check(b,F,g)
        assert status(16,G)==(g,True,True)
    print("Five completions of the same GS65 matrix agree.")


if __name__=="__main__":
    threshold()
    fresh()
    inherited()
    print("GS66 local checks passed.")
