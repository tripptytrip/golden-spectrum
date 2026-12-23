from hashlib import sha256
from math import isqrt
from pathlib import Path

def order(d,label,items):
    def key(x):
        return sha256(f'gs59/{d}/{label}/{x}'.encode('ascii')).digest()
    return sorted(items,key=key)

def prime(p):
    return p>=2 and all(p%k for k in range(2,isqrt(p)+1))

def gen(q):
    for y in range(1,400):
        for square in (5*y*y-q,5*y*y+q):
            if square>0 and isqrt(square)**2==square:return isqrt(square),y
    raise ValueError(q)

def mul(v,w):
    x,y=v
    a,b=w
    return x*a+5*y*b,x*b+y*a

def make(qs,masks):
    gens=list(map(gen,qs))
    start={}
    for mask in masks:
        v=1,0
        for j,(a,b) in enumerate(gens):
            v=mul(v,(a,-b if (mask>>j)&1 else b))
        z=mul(v,mul(v,v))
        triples=[]
        for h in ((1,0),(1,1),(3,1)):
            x,y=mul(z,h)
            w=x*x+5*x*y+5*y*y
            a,b=2*x+5*y,x+2*y
            triples.append((w,a*a+5*a*b+5*b*b))
        start[mask]=triples
    return start

def line_at(x,y,p):
    if not y:
        assert x
        return p
    return x*pow(y,-1,p)%p


# The projective start whose term j is zero is obtained by stepping
# backward j times from (0,1). The initial line returns after T steps.
def clock(p):
    assert prime(p)
    x,y=0,1
    times={}
    while True:
        r=line_at(x,y,p)
        if r in times:
            assert r==0
            return times
        times[r]=len(times)
        x,y=(18*x-y)%p,x


def hits(row,p,times):
    result=[]
    for u,(a,b) in enumerate(row):
        t=times.get(line_at(a%p,b%p,p))
        if t is not None:result.append((u,t))
    return result


def forward(row,p,T):
    # Independent forward check. Include one complete repeat.
    result=[]
    for u,(a,b) in enumerate(row):
        x,y=a%p,b%p
        js=[]
        for j in range(2*T):
            if not x:js.append(j)
            x,y=y,(18*y-x)%p
        if js:
            assert len(js)==2 and js[1]==js[0]+T
            result.append((u,js[0]))
    return result


def saved(n):
    lines=Path(f'inputs/primes{n}.txt').read_text().splitlines()
    qs=list(map(int,lines[0].split()))
    tests={int(p):list(map(int,w)) for p,_,w in map(str.split,lines[1:])}
    assert len(qs)==len(set(qs))==n and len(tests)==n+1
    assert all(prime(q) for q in qs) and not set(qs).intersection(tests)
    return qs,tests


def groups(n):
    if n==9:return order(n,'groups',range(256))
    assert n==401
    from design import catalogue
    refs=[(1<<i)-1 for i in range(n)]+[1<<i for i in range(1,n-1)]
    move=sum(1<<i for i in range(1,n-1,2))
    return order(n,'more groups',set(refs).union(*([x^move for x in p] for p in catalogue(Path('inputs')))))


def known(v,r):
    return (sum(v)+sum(t for j,t in enumerate(v) if r>>j&1))%3
