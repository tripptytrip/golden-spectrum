"""Small exact group and ternary routines reused from GS55."""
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


def plus(x,y):
    a,b=x; c,d=y
    # Coordinates of +1 and -1 in separate bit planes.
    return (a&~(c|d))|(c&~(a|b))|(b&d), (b&~(c|d))|(d&~(a|b))|(a&c)


def negate(x):
    return x[1],x[0]


class Kernel:
    """Map each variable to a form in the parameters still free."""
    def __init__(self,groups):
        self.values=[None]*(3*len(groups))
        for i,(a,b,c) in enumerate(groups):
            t=1<<(2*i)
            self.values[a]=(t,0)
            self.values[b]=(t<<1,0)
            self.values[c]=(0,t*3)
        self.free=(1<<(2*len(groups)))-1

    def impose(self,i,j,k,l):
        # y_i + y_j = y_k + y_l
        r=self.values
        z=plus(plus(r[i],r[j]),negate(plus(r[k],r[l])))
        t=z[0]|z[1]
        if not t:return False
        h=t&-t
        assert h&self.free
        self.free^=h
        m=z if z[1]&h else negate(z)
        q=negate(m)
        for a,v in enumerate(r):
            if v[0]&h:r[a]=plus(v,m)
            elif v[1]&h:r[a]=plus(v,q)
        return True

    def labels(self,groups):
        # Any nonconstant component suffices when the bound is sharp.
        for k in positions(self.free):
            v=[((x>>k)&1)-((y>>k)&1) for x,y in self.values]
            if len({v[i] for i in groups[0]})>1:
                assert all({v[i] for i in g}=={-1,0,1} for g in groups)
                return [a%3 for a in v]
        raise ValueError('no member coordinate')


