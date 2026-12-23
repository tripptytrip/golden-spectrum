"""Definitions and reference arithmetic for GS71. Python standard library only."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import count, product
from math import isqrt

def prime(p):
    return p >= 2 and all(p % k for k in range(2,isqrt(p)+1))

def ordered(label,items):
    return sorted(items,key=lambda x: sha256(f'gs71/{label}/{x}'.encode()).digest())

def row(m):
    return tuple(1-2*((m>>i)&1) for i in range(9))

GRID=[row(m) for m in range(256)]
CLOUD=[r+(1,)*5 for r in ordered('cloud',product((-3,-1,1,3),repeat=4))[:64]]
MOVED=next(i for i,r in enumerate(CLOUD) if r[0]==3)
EXTRA=(5,)+CLOUD[MOVED][1:]
ALTERED=CLOUD.copy()
ALTERED[MOVED]=EXTRA
ALL=GRID+CLOUD+[EXTRA]

@dataclass(frozen=True)
class Family:
    name: str
    kind: int  # 1 rational pair, 2 quadratic trace, 3 cubic index form
    a: int
    b: int
    disc: int

    def norm(self,t):
        if self.kind==1: return t
        if self.kind==2: return t*t-self.a*t-self.b
        return t**3-self.a*t*t-self.b*t-1

    @property
    def factors(self):
        v=[]
        for t in count(2):
            q=self.norm(t)
            if q>5 and prime(q) and self.disc%q and (self.kind!=1 or self.a*self.b%q):
                v.append(t)
                if len(v)==9: return v

    def mul(self,x,y):
        if self.kind==1: return x[0]*y[0],x[1]*y[1]
        d=self.kind
        z=[0]*(2*d-1)
        for i,h in enumerate(x):
            for j,k in enumerate(y):
                z[i+j]+=h*k
        for i in range(2*d-2,d-1,-1):
            z[i-1]+=z[i]*self.a
            z[i-2]+=z[i]*self.b
            if d==3: z[i-3]+=z[i]
        return tuple(z[:d])

    @property
    def beta(self):
        return ((self.a,self.b),(0,1),(0,1,0))[self.kind-1]

    @property
    def one(self):
        return ((1,1),(1,0),(1,0,0))[self.kind-1]

    def factor(self,t,positive):
        if self.kind==1: return (t,1) if positive else (1,t)
        if self.kind==2: return (t,-1) if positive else (t-self.a,1)
        if positive: return (t,-1,0)
        return t*t-self.a*t-self.b,t-self.a,1

    def start(self,s):
        z=self.one
        for t,h in zip(self.factors,s,strict=True):
            for _ in range(abs(h)):
                z=self.mul(z,self.factor(t,h>0))
        return self.power(self.mul(self.beta,self.mul(z,z)),3)

    def power(self,b,e):
        x=self.one
        for _ in range(e): x=self.mul(x,b)
        return x

    def read(self,x):
        if self.kind==1: return x[0]-x[1]
        if self.kind==2: return 2*x[0]+self.a*x[1]
        y=self.mul(x,x)
        return x[1]*y[2]-x[2]*y[1]

    @property
    def recurrence(self):
        """Signed coefficients, newest term first. Cubic uses Newton sums."""
        if self.kind==1: return [self.a**6+self.b**6,-(self.a*self.b)**6]
        if self.kind==2:
            if self.a==0: return [self.b**3]
            return [(self.a**3+3*self.a)**2+2,-1]
        def traces(a,b):
            # Power sums of roots of x^3-a*x^2-b*x-1.
            v=[3,a,a*a+2*b]
            for _ in range(3,37): v.append(a*v[-1]+b*v[-2]+v[-3])
            return v
        f=traces(self.a,self.b)
        g=traces(-self.b,-self.a)
        sums=[f[6*k]*g[6*k]-3 for k in range(7)]
        c=[1]
        for j in range(1,7):
            r=-sum(c[j-h]*sums[h] for h in range(1,j+1))
            assert r%j==0
            c.append(r//j)
        return [-k for k in c[1:]]

FAMILIES=[Family(*params) for params in [
    ('golden',2,1,1,5),('silver',2,2,1,8),
    ('plastic',3,0,1,-23),('tribonacci',3,1,1,-44),
    ('two',1,2,1,1),('ten',1,10,1,1),('threehalves',1,3,2,1)]]
ROOT2=Family('sqrt2',2,0,2,8)

if __name__=='__main__':
    print(len(ALL),len(FAMILIES))
    for r in ALL: print(*r)
    for f in FAMILIES:
        print(f.name,f.kind,f.a,f.b,f.disc,*f.factors,*map(f.norm,f.factors))
