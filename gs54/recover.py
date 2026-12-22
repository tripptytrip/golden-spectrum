"""Recover a ternary coordinate system from intersection counts alone.

The public entry point reconstruct takes a square table of joint counts in the
one-third model. None of the functions here reads the catalogue or the primes.
Python 3.10+ standard library. All comparisons are exact.
"""
from fractions import Fraction as Q
from itertools import product


def intersections(d):
    """Map intersection size to number of coordinates that differ."""
    return {((1 << d)+2*(-1)**k*(1 << (d-k)))//6:k for k in range(d+1)}


def inverse(A):
    n = len(A)
    M = [list(map(Q,row))+[Q(i==j) for j in range(n)] for i,row in enumerate(A)]
    det = Q(1)
    for i in range(n):
        j = next(j for j in range(i,n) if M[j][i])
        if i != j:
            M[i],M[j] = M[j],M[i]
            det *= -1
        det *= M[i][i]
        M[i] = [a/M[i][i] for a in M[i]]
        for j in range(n):
            if i != j and M[j][i]:
                M[j] = [x-M[j][i]*y for x,y in zip(M[j],M[i])]
    assert det > 0 and det.denominator == 1
    D = int(det)
    adj = [[int(x*D) for x in r[n:]] for r in M]
    assert all(sum(A[i][k]*adj[k][j] for k in range(n)) == D*(i==j)
               for i in range(n) for j in range(n))
    return D,adj


def subset_sums(coef):
    s = [0]
    for v in coef:
        s += [x+v for x in s]
    return s


def forms(M):
    """v^T M v for all binary vectors v, in mask order."""
    values = [0]
    for j,r in enumerate(M):
        dot = subset_sums(r[:j])
        values += [x + r[j] + 2*d for x,d in zip(values,dot)]
    return values


def indicators(D,A,d):
    # Evaluate the quadratic form on every mask, splitting into two halves.
    n = len(A)
    a = n//2
    left = forms([r[:a] for r in A[:a]])
    right = forms([r[a:] for r in A[a:]])
    cross = [subset_sums(r[:a]) for r in A[a:]]
    target,rem = divmod((2*d+1)*D,3*d)
    assert rem == 0
    for x,l in enumerate(left):
        v = subset_sums([col[x] for col in cross])
        for y,(r,w) in enumerate(zip(right,v)):
            if l+r+2*w == target:
                yield x+(y<<a)


def gram(words):
    return [[sum(a==b for a,b in zip(u,v)) for v in words] for u in words]


def reconstruct(counts):
    """The first 2d+1 tests must span the model. Reconstruct other tests too."""
    n = counts[0][0]
    assert n > 1 and n & (n-1) == 0
    d = n.bit_length()
    code = intersections(d)
    assert len(code) == d+1
    m = 2*d+1
    assert len(counts) >= m
    G = [[d-code[c] for c in line] for line in counts]
    D,A = inverse([r[:m] for r in G[:m]])
    masks = list(indicators(D,A,d))
    assert len(masks) == 3*d
    # The metric on pairs of symbols is negative exactly on a common axis
    # for two distinct symbols. Sort only for a deterministic choice of names.
    def pairing(x,y):
        v = sum(A[i][j] for i in range(m) if x>>i&1
                for j in range(m) if y>>j&1)
        numerator,r = divmod(3*d*v,D)
        assert r == 0 and numerator in (2*d+1,1-d,1)
        return numerator
    classes = sorted({tuple(sorted([x]+[y for y in masks if pairing(x,y)<0]))
                      for x in masks})
    assert len(classes) == d and all(len(t)==3 for t in classes)
    assert sorted(sum(classes,())) == sorted(masks)
    columns = []
    for group in classes:
        bits = []
        for x in group:
            v = [sum(r[k] for k in range(m) if x>>k&1) for r in A]
            z = [sum(a*b for a,b in zip(r[:m],v)) for r in G]
            assert all(t in (0,D) for t in z)
            bits.append([t//D for t in z])
        assert all(sum(t)==1 for t in zip(*bits))
        columns.append(tuple(t.index(1) for t in zip(*bits)))
    words = list(zip(*columns))
    assert gram(words) == G
    return words,dict(dimension=d,rank=m,determinant=D,binary_checked=2**m,
                      survivors=len(masks),directions=len(classes))


def rows_from_words(words):
    """A source equals a sign vector and a member, modulo simultaneous negation."""
    d = len(words[0])
    rows = []
    for signs in product((1,-1), repeat=d-1):
        s = (1,)+signs
        outcomes = [sum(a*b for a,b in zip(s,w))%3 for w in words]
        rows.extend(sum((z==u)<<k for k,z in enumerate(outcomes)) for u in range(3))
    return rows


def response_word(w):
    d = len(w)
    ans = 0
    for j,signs in enumerate(product((1,-1),repeat=d-1)):
        u = sum(a*b for a,b in zip((1,)+signs,w))%3
        ans |= 1 << (3*j+u)
    return ans


def lookup(words,ix):
    """Ask for the joint counts with just these references, on the full model."""
    d = len(words[0])
    overlaps = {r:n for n,r in intersections(d).items()}
    table = {}
    for w in product(range(3),repeat=d):
        key = tuple(overlaps[sum(x!=y for x,y in zip(words[j],w))] for j in ix)
        if key in table:
            raise ValueError((w,table[key],key))
        table[key] = w
    return table
