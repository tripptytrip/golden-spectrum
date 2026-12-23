"""Small field tables for the experiments. Elements of order p^2 use a + b t,
encoded as a + p*b with t^2 + t + 1 = 0 for p=2 and t^2 + 1 = 0 for p=3."""
from itertools import product
from functools import lru_cache

class Field:
    def __init__(self,q):
        self.q=q
        self.K=range(q)
        if q in (4,9):
            p=2 if q==4 else 3
            def add(i,j):return (i+j)%p+p*((i//p+j//p)%p)
            def mul(i,j):
                b,a=divmod(i,p)
                d,c=divmod(j,p)
                return (a*c-b*d)%p+p*((a*d+b*c-int(p==2)*b*d)%p)
            self.p=p
        else:
            assert q>=2 and all(q%d for d in range(2,q))
            def add(i,j):return (i+j)%q
            def mul(i,j):return i*j%q
            self.p=q
        def tab(f):return tuple(tuple(f(i,j) for j in self.K) for i in self.K)
        self.add=tab(add)
        self.mul=tab(mul)
        self.neg=tuple(self.add[i].index(0) for i in self.K)
        self.inv=(0,)+tuple(self.mul[i].index(1) for i in range(1,q))
        for i,j,k in product(self.K,repeat=3):
            assert mul(i,mul(j,k))==mul(mul(i,j),k)
            assert mul(i,add(j,k))==add(mul(i,j),mul(i,k))
            assert add(i,add(j,k))==add(add(i,j),k)

    def dot(self,u,v):
        t=0
        for x,y in zip(u,v,strict=True):t=self.add[t][self.mul[x][y]]
        return t

    def norm(self,u):
        a=next((x for x in u if x),0)
        return tuple(self.mul[self.inv[a]][x] for x in u)

    def points(self,k):
        for i in reversed(range(k)):
            for t in product(self.K,repeat=k-i-1):yield (0,)*i+(1,)+t

    def rank(self,rows):
        pivots={}
        for x in rows:
            v=list(x)
            for i in range(len(v)):
                c=v[i]
                if not c:continue
                if i not in pivots:
                    pivots[i]=self.norm(v)
                    break
                v=[self.add[a][self.mul[self.neg[c]][b]] for a,b in zip(v,pivots[i])]
        return len(pivots)

    def frob(self,x):
        y=1
        for _ in range(self.p):y=self.mul[y][x]
        return y

@lru_cache(None)
def field(q):return Field(q)
