"""A second reconstruction from anonymous binary answer rows.
The input is a list of bit masks. One bit per discovery test.
No prime, switch, member, or catalogue index is input to this module."""
from itertools import combinations


def partition(rows,m):
    ids = {x:i for i,x in enumerate(rows)}
    assert len(ids)==len(rows)
    all_bits = (1<<m)-1
    poss = []
    for i,x in enumerate(rows):
        for j in range(i+1,len(rows)):
            if not (x & rows[j]):
                k = ids.get(all_bits^x^rows[j],-1)
                if k>j:
                    poss.append((i,j,k))
    # Any triple containing the only occurrence of a row is compulsory.
    # Repeat until every row is covered or a genuine choice remains.
    count = len(poss)
    unused = set(range(len(rows)))
    groups = []
    while unused:
        freq = [0]*len(rows)
        for t in poss:
            for i in t:
                freq[i] += 1
        compulsory = [t for t in poss if any(freq[i]==1 for i in t)]
        assert compulsory, 'the forced-cover argument is inconclusive'
        for t in compulsory:
            assert unused.issuperset(t)
            unused.difference_update(t)
        groups.extend(compulsory)
        poss = [t for t in poss if unused.issuperset(t)]
    return sorted(groups),count


def basis(vectors):
    piv = {}
    for r in vectors:
        v = r.copy()
        for j,u in piv.items():
            if v[j]:
                v = [(x-v[j]*y)%3 for x,y in zip(v,u)]
        if any(v):
            j = next(i for i,x in enumerate(v) if x)
            piv[j] = [(x*v[j])%3 for x in v]
    return list(piv.values())


def add(w,t,all_bits):
    # Two bit planes for residues one and two. All other entries are zero.
    a,b = w
    c,d = t
    z,u = all_bits^(a|b),all_bits^(c|d)
    return (a&u)|(z&c)|(b&d), (b&u)|(z&d)|(a&c)


def relative_cuts(axes,n):
    return {min(a^b,((1<<n)-1)^a^b) for a,b in combinations(axes,2)}


def recover(rows,m):
    groups,count = partition(rows,m)
    n = len(groups)
    # Any order within each group is fine.
    F = [[next(k for k,i in enumerate(t) if rows[i]>>j&1)
          for t in groups] for j in range(m)]
    B = basis([[(x-y)%3 for x,y in zip(r,F[0])] for r in F[1:]])
    assert len(B)<=11, 'stop before a needlessly large enumeration'
    all_bits = (1<<n)-1
    words = [(0,0)]
    for v in B:
        a,b = [sum(1<<j for j,x in enumerate(v) if x==k) for k in (1,2)]
        words = words+[add(w,t,all_bits) for w in words for t in ((a,b),(b,a))]
    nowhere = [w for w in words if w[0]|w[1]==all_bits]
    axes = [x for x,y in nowhere if x<y]
    assert len(axes)==len(B) and len(nowhere)==2*len(B)
    projective = {tuple((axis^axes[0])>>j&1 for axis in axes) for j in range(n)}
    assert len(projective)==n==2**(len(B)-1)
    cuts = relative_cuts(axes,n)
    return groups,cuts,dict(candidate_triples=count,forced_triples=n,rank=len(B),
                            nowhere_zero=len(nowhere),axes=len(axes),cuts=len(cuts))
