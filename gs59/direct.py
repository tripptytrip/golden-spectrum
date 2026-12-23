"""Independent recurrence replay for all selected joint answers.
Walk the backward orbit of the zero line, without a group order formula.
For the separate large-prime histogram also verify an example per observed word.
"""
from math import isqrt
from pathlib import Path
from hide import sizes,construct
import sys,json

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

def line(x,y,p):
    if not y:
        assert x
        return p
    return x*pow(y,-1,p)%p

def orbit(p):
    x,y=0,1
    seen=set()
    while True:
        r=line(x,y,p)
        if r in seen:
            assert r==0
            return seen
        seen.add(r)
        x,y=(18*x-y)%p,x

def joint(root,d,qs):
    table=json.loads((root/f'blind{d}.json').read_text())
    _,key=construct(root,d)
    assert qs==list(map(int,(root/f'primes{d}.txt').read_text().splitlines()[0].split()))
    starts=make(qs,key['groups'])
    steps=0
    for p,row in zip(key['primes'],table['answers'],strict=True):
        assert prime(p) and p not in qs
        lines=orbit(p)
        steps+=len(lines)
        for i,x in enumerate(key['groups']):
            want=key['labels'][i].index(int(row[i]))
            for j,(a,b) in enumerate(starts[x]):
                assert (line(a%p,b%p,p) in lines)==(j==want)
    n=3*len(starts)*len(key['primes'])
    print(d,len(starts),'groups',len(key['primes']),'primes',steps,'backward steps',n,'answers')
    return n

def scalar(x,y,n,p):
    a,b=1,0
    while n:
        if n%2:
            a,b=(a*x+5*b*y)%p,(a*y+b*x)%p
        x,y=(x*x+5*y*y)%p,(2*x*y)%p
        n//=2
    return b==0

def single(root,qs):
    # Explicit bit masks, with the first coordinate the lowest bit.
    last=[240-(1<<j) for j in range(4,8)]
    panels=[[0,*a,*last] for a in ([1,2,4,8],[30,13,11,7],[16,2,4,8])]
    starts=make(qs,set().union(*panels))
    todo=set()
    for line0 in (root/'single.txt').read_text().splitlines():
        b,u,p,*_=map(int,line0.split())
        todo.add((b,u,p))
    for line0 in (root/'escapes.txt').read_text().splitlines():
        b,p,u=map(int,line0.split())
        todo.add((b,u,p))
    primes=[p for p in range(2,31624) if prime(p)]
    orders={}
    for b,u,p in sorted(todo):
        if p not in orders:
            assert 11<=p<=10**9 and p%5 in (1,4) and p not in qs
            assert all(p%q for q in primes if q*q<=p)
            h=v=p-1
            divs=[]
            for q in primes:
                if q*q>v:break
                if v%q==0:
                    divs.append(q)
                    while v%q==0:v//=q
            if v>1:divs.append(v)
            assert scalar(9,4,h,p)
            for q in divs:
                while h%q==0 and scalar(9,4,h//q,p):h//=q
            orders[p]=h
        for mask in reversed(panels[b]):
            u,want=divmod(u,3)
            for j,(a,c) in enumerate(starts[mask]):
                assert scalar((c-9*a)%p,(-4*a)%p,orders[p],p)==(j==want)
        assert not u
    print('Single-panel witnesses',len(todo),'records',len(orders),'distinct primes',len(todo)*27,'answers')

if __name__=='__main__':
    root=Path(sys.argv[1])
    factors=[q for q in range(920,9000) if q%5 in (1,4) and prime(q)]
    offset=9
    n=0
    for d in sizes:
        n+=joint(root,d,factors[offset:offset+d])
        offset+=d
    print('Joint recurrence answers',n)
    single(root,factors[:9])
