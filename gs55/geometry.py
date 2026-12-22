"""Recover groups and directions from anonymous sets. Python 3.10+.
No catalogue, row key, primes or completed responses are read here.
"""
from itertools import combinations
from collections import Counter


def positions(mask):
    while mask:
        low=mask & -mask
        yield low.bit_length()-1
        mask-=low


def project(groups,sets):
    owner={v:g for g,triple in enumerate(groups) for v in triple}
    assert len(owner)==len(groups)*3
    out=[]
    for col in sets:
        support={}
        for v in positions(col):
            g=owner[v]
            support[g]=None if g in support else v
        if None in support.values():
            assert len(support)*3==col.bit_count()
        else:
            assert len(support)==col.bit_count()
        out.append(support)
    return out


def half_method(n,sets):
    """The n groups have three rows each. Find binary coordinates."""
    size=3*n
    words=[0]*size
    tests=[]
    k=1
    for t,col in enumerate(sets):
        if col.bit_count()*2!=size:continue
        new=[a | (((col>>i)&1)*k) for i,a in enumerate(words)]
        m=len(set(new))
        assert m in (k,2*k)
        if m==k:continue
        words=new
        k=m
        tests.append(t)
        if k==n:break
    assert k==n and set(Counter(words).values())=={3}, 'half tests do not separate the groups'
    groups=[[] for _ in range(n)]
    for i,x in enumerate(words):groups[x].append(i)
    # A genuine sign flip either preserves or separates every support.
    left=list(range(1,n))
    trace=[]
    for t,S in enumerate(project(groups,sets)):
        if len(left)==n.bit_length():break
        new=[]
        for v in left:
            # Does membership of x+v stay constant on the whole support?
            it=iter(S)
            ans=(next(it)^v) in S
            if all(((x^v) in S)==ans for x in it):
                new.append(v)
        if len(left)>len(new):trace.append([t,len(new)])
        left=new
    assert len(left)==n.bit_length(), 'more directions than expected'
    graph=[{x^v for v in left} for x in range(n)]
    return groups,graph,dict(half_basis=tests,translation_steps=trace)


def missing(m,sets):
    """The neighbours of a row here never appear together with it."""
    full=(1<<m)-1
    graph=[full^(1<<i) for i in range(m)]
    for col in sets:
        rest=full^col
        for i in positions(col):graph[i]&=rest
    return graph


def forced_triangles(graph):
    candidates=[]
    for i,row in enumerate(graph):
        tail=row&(-2<<i)
        for j in positions(tail):
            tail^=1<<j
            for k in positions(tail&graph[j]):
                candidates.append((i,j,k))
    total=len(candidates)
    groups=[]
    left=set(range(len(graph)))
    rounds=[]
    while left:
        degree=Counter(y for t in candidates for y in t)
        forced=[t for t in candidates if any(degree[x]==1 for x in t)]
        assert forced, 'the missing pairs did not force a unique cover by this test'
        for t in forced:
            assert left.issuperset(t)
            left.difference_update(t)
        groups.extend(forced)
        rounds.append(len(forced))
        candidates=[t for t in candidates if left.issuperset(t)]
    return sorted(groups),total,rounds


def sparse_method(n,sets):
    assert all(0<c.bit_count()*2<n and c.bit_count()%3 for c in sets)
    absent=missing(n*3,sets)
    groups,total,rounds=forced_triangles(absent)
    lookup=[S for S in project(groups,sets) if len(S)%2]
    G=missing(n,[sum(1<<i for i in S) for S in lookup])
    graph=[set(positions(x)) for x in G]
    info=dict(missing_pairs=sum(z.bit_count() for z in absent)//2,
              candidate_triples=total,forced_rounds=rounds,odd_tests=len(lookup),
              graph_edges=sum(map(len,graph))//2,degree_histogram=dict(sorted(Counter(map(len,graph)).items())))
    return groups,graph,info


def frame(groups,graph):
    """Recover coordinates using only a graph on the triples, d >= 5.
    Choose the first vertex as origin and order its neighbours arbitrarily.
    The last neighbour is the simultaneous flip of the other bits."""
    n=len(groups)
    d=n.bit_length()
    assert n==1<<(d-1) and d>=5
    assert all(len(S)==d for S in graph), 'incorrect degree'
    A=sorted(graph[0])
    index=[0]*n
    for x in range(1,n):
        j=x&-x
        if j==x:index[x]=A[j.bit_length()-1]
        else:
            k=(x^j)&-(x^j)
            common=graph[index[x^j]]&graph[index[x^k]]
            other=common-{index[x^j^k]}
            assert len(common)==2 and len(other)==1
            index[x]=next(iter(other))
    assert len(set(index))==n
    for x,g in enumerate(index):
        assert graph[g]=={index[x^v] for v in moves(n)}
    return [groups[g] for g in index]


def moves(n):
    return [1<<i for i in range(n.bit_length()-1)]+[n-1]


def pairs(groups):
    """All the recovered axis-pair cuts as unordered halves."""
    n=len(groups)
    masks=[sum(((x>>i)&1)<<x for x in range(n)) for i in range(n.bit_length())]
    return {min(a^b,((1<<n)-1)^a^b) for a,b in combinations(masks,2)}
