"""Exact ternary equations on pairs of parallel edges.
Each variable stands for the unknown value on ONE anonymous source.
"""
from geometry import moves, positions, project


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


def constraints(n,S):
    """A hit pair along a free sign has constant difference.
    A hit pair along the last (folded) direction has constant sum."""
    if None in S.values():return
    for v in moves(n):
        ref=None
        for x,a in S.items():
            y=x^v
            if x>=y or y not in S:continue
            b=S[y]
            if ref is None:
                ref=(a,b)
            else:
                c,d=ref
                yield (a,b,c,d) if v==n-1 else (a,d,c,b)


def align(groups,sets):
    n=len(groups)
    d=n.bit_length()
    K=Kernel(groups)
    steps=[]
    tested=0
    for t,S in enumerate(project(groups,sets)):
        start=K.free.bit_count()
        for equation in constraints(n,S):
            K.impose(*equation)
            tested+=1
        end=K.free.bit_count()
        assert end>=d+1
        if start!=end:steps.append([t,end])
        if end==d+1:break
    return (K.labels(groups) if end==d+1 else None),dict(
        dimension=end,edges_examined=tested,rank_steps=steps)


def evaluate(values,x):
    # Affine on the free bits. x=0 and the singletons determine the rest.
    c=values[0]
    return (c+sum(values[1<<k]-c for k in positions(x)))%3


def is_word(y):
    return all(evaluate(y,x)==v for x,v in enumerate(y))


def read_labels(groups,labels,column):
    out=[]
    for g in groups:
        z=[labels[i] for i in g if (column>>i)&1]
        if len(z)!=1:return None
        out.append(z[0])
    return out


def contains(groups,labels,column):
    z=read_labels(groups,labels,column)
    return z is not None and is_word(z)
