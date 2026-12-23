"""Exact, dependency-free checks of GS65. Run with assertions enabled."""
from collections import Counter
from pathlib import Path
from doubling import make, by_fours, wide, ordinary, signs, sign_rows, subsets, represent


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


def certify(b,direct=False):
    n = len(b.weights)
    assert len(b.columns) == len(b.cuts()) == n-1
    assert b.weights[0] == 1 and min(b.weights) >= 1
    for c in b.columns:
        assert 3 in c and c <= set(range(1,n+1))
        assert b.weight(c)*2 == sum(b.weights)
        assert not c.issuperset(b.fixed)
    if direct:
        H = signs(b)
        # Recover the normal by cofactors. Its first entry sets the scale.
        scale = determinant(H[1:])
        assert abs(scale) == 2**(n-2)
        if n <= 32:
            cof = [(-1)**i*determinant(H[:i]+H[i+1:]) for i in range(n)]
            assert cof == [w*scale for w in b.weights]


def all_cuts(n, exhaustive):
    fixed,other = wide(n),ordinary(n)
    T = n*(n+1)//4
    assert len(fixed)==len(other)==n//2
    assert min(fixed)==3 and sum(fixed)==T+3
    assert sum(other)==T-3
    # Every free sum from 0 to T-3 is possible, including both ends.
    reachable = 1
    for j in other:
        reachable |= reachable<<j
    assert reachable == (1<<(T-2))-1
    if exhaustive:
        count = 0
        for D in subsets(fixed):
            if 3 not in D or len(D) == len(fixed):
                continue
            pos = D | represent(T-sum(D),other)
            assert sum(pos)==T and pos.intersection(fixed)==D
            count += 1
        assert count==2**(n//2-1)-1
        print("Wide projection",n,"rows",count,"nonconstant cuts filled")


def extension(b,old):
    n = len(old.weights)
    m = len(b.weights)-n
    prefix = b.columns[:n-1]
    tail = set(range(n+1,n+m+1))
    q = prefix[0] & tail
    assert all(c == (p|q) for p,c in zip(old.columns,prefix,strict=True))
    flips = [c.intersection(tail)^q for c in b.columns[n-1:]]
    # Find an ordering in which each new flip set introduces exactly one index.
    known = set()
    for _ in range(m):
        item = next(f for f in flips if len(f-known)==1)
        known.update(item)
        flips.remove(item)
    assert known == tail


def count_divisions(n):
    t = n*(n+1)//4
    counts = [1]+[0]*t
    for value in range(1,n+1):
        for i in range(t,value-1,-1):
            counts[i] += counts[i-value]
    assert counts[-1]%2==0
    return counts[-1]//2


def report():
    for n in range(8,69,4):
        b = by_fours(n)
        certify(b,True)
        if n > 8:
            extension(b,by_fours(n-4))
        assert {3,*ordinary(n)} in b.columns
        all_cuts(n,n<=32)
    print("Bases growing by four, all multiples from 8 through 68 passed")
    for n in (8,16,32,64,128,256,512):
        t = n*(n+1)//4
        all_cuts(n,False)
        for variant in (["standard"] if n==8 else ["standard","repeat","larger"]):
            b = make(n,variant)
            certify(b,n<=64)
            if n>8:
                old = make(n//2)
                extension(b,old)
            assert len(b.fixed)==n.bit_length()
            assert set(b.cuts())=={s for s in subsets(b.fixed) if 3 in s and len(s)<len(b.fixed)}
            assert b.weight(ordinary(n)) == t-3
            assert sum(b.weights)==2*t+(n//2 if variant=="larger" else 0)
            if variant!="larger":
                assert {3,*ordinary(n)} in b.columns
            if variant=="repeat":
                assert len(set(b.weights))==n-2
            else:
                assert len(set(b.weights))==n
            if n<=16:
                name = f"data/{variant}{n}.txt"
                assert Path(name).read_text()=="\n".join(sign_rows(b))+"\n"
        print("Nested",n,"rows",n-1,"columns. Half",t,"compact fixed sum",sum(make(n).fixed),
              "wide fixed sum",t+3)
    for n in (8,16,32,64,128,256):
        print("All unordered equal divisions",n,count_divisions(n))
    for n in (8,16):
        t = n*(n+1)//4
        good = [s for s in subsets(range(1,n+1)) if 3 in s and sum(s)==t]
        assert len(good)==count_divisions(n)
        for f in (make(n).fixed,wide(n)):
            hits = Counter(s.intersection(f) for s in good)
            assert all(s in hits for s in subsets(f) if 3 in s and len(s)<len(f))
            print(n,"fixed",*f,"patterns",len(hits),"constant",hits[frozenset(f)])
    print("All exact checks passed.")


if __name__ == "__main__":
    report()
