"""GS66. All labels start at 1. Digits are sums of subsets of the free set G."""
from itertools import combinations
from collections import Counter
from doubling import seed, Block, represent

F8 = frozenset((3,5,6,7))
G8 = frozenset((1,2,4,8))
PAIRS = tuple(combinations(range(1,5),2))


def total(n):
    assert n >= 8 and n%4 == 0
    return n*(n+1)//4


def other(n,G):
    return frozenset(range(1,n+1))-set(G)


def complete(G):
    capacity = 0
    for x in sorted(G):
        if x>capacity+1:
            return False
        capacity += x
    return True


def sums(items):
    bits = 1
    for i in items:
        bits |= bits<<i
    return bits


def status(n,G):
    """Exact cut test even for sets whose digits have holes."""
    F = other(n,G)
    g = total(n)-sum(G)
    assert len(F)==len(G)==n//2 and g>0
    required = sums(F) ^ (1 | 1<<sum(F))
    digits = sums(G)
    return g,(required & ~(digits<<g))==0,digits+1==1<<(sum(G)+1)


def witness(n,g):
    """Produce free labels. For a new maximum take the middle interval
    of fixed labels and move 2r to 3r+1. Later steps keep the gap."""
    r = n//4
    assert n%4==0 and r>=2 and (g==3 or (r>=3 and 1<=g<=r+1))
    if g in (1,2):
        G = set(G8)|{12,12-g}
        start = 12
    else:
        t = g-1
        G = set(range(1,t+1))|{2*t}|set(range(3*t+2,4*t+1))
        start = 4*t
    for m in range(start,n,4):
        G.update((m+2,m+3))
    return frozenset(G)


def extend(b):
    """One basis for every inherited sequence of choices of two new fixed rows."""
    n = len(b.weights)
    T = total(n)
    q = {n+1,n+4}
    old = [c|q for c in b.columns]
    free = sorted(other(n,F8))
    # D is the positive part among the four original fixed labels.
    # Leave out index i from the reversal set, or reverse all four if i is 0.
    for i,D,L in [(0,{3,5},T),(1,{3},T-n-1),(2,{3,5,6},T+n+2),(3,{3,5,7},T+n+3)]:
        negated = {n+j for j in range(1,5) if j!=i}
        positive = D | represent(L-sum(D),free) | (q^negated)
        old.append(frozenset(positive))
    # Store one valid projection as a default. Tests change the projection only.
    return Block(tuple(range(1,n+5)), (*b.fixed,n+1,n+4), tuple(old))


def basis(n):
    assert n>=8 and n%4==0
    b = seed()
    for _ in range(8,n,4):
        b = extend(b)
    return b


def inherit(n,strict=True):
    """Generate all histories that have a valid gap at every prefix.
    With strict=False, use all histories, including invalid projections.
    """
    if n==8:
        yield F8,3
        return
    for F,g in inherit(n-4,strict):
        for i,j in PAIRS:
            gap = g+i+j-5
            if not strict or 1<=gap<=3:
                yield F | {n-4+i,n-4+j}, gap


def census(n):
    """Visit all oriented projections with positive gap. The singleton bound
    immediately discards those with g above the smallest fixed weight."""
    T = total(n)
    found = Counter()
    for fixed in combinations(range(1,n+1),n//2):
        g = sum(fixed)-T
        if g<=0 or g>fixed[0]:
            continue
        G = other(n,fixed)
        _,valid,full = status(n,G)
        assert full==complete(G)
        assert not full or valid
        found[g,valid,full]+=1
    return found


def partitions(k):
    p = [1]+[0]*k
    for i in range(1,k+1):
        for j in range(i,k+1):
            p[j] += p[j-i]
    return p[k]
