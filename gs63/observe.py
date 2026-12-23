"""Repeat the GS59 masking. Optional full replay checks the original recurrence."""
from hashlib import sha256
from math import isqrt
from pathlib import Path
import json
import sys
from design import panels, catalogue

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

def orbit(p):
    x,y=0,1
    seen=set()
    while True:
        r=line_at(x,y,p)
        if r in seen:
            assert r==0
            return seen
        seen.add(r)
        x,y=(18*x-y)%p,x

def hidden(root,d,panels):
    saved=(root/f'primes{d}.txt').read_text().splitlines()
    qs=list(map(int,saved[0].split()))
    tests=[int(x.split()[0]) for x in saved[1:]]
    assert len(qs)==len(set(qs))==401 and all(prime(q) for q in qs)
    assert len(tests)==len(set(tests))==402 and not set(qs).intersection(tests)
    assert max(tests)==449299
    subset=[(1<<i)-1 for i in range(d)]+[1<<i for i in range(1,d-1)]
    move=sum(1<<i for i in range(1,d-1,2))
    allm=order(d,'more groups',set(subset).union(*([x^move for x in p] for p in panels)))
    idx={x:i for i,x in enumerate(allm)}
    perms=[order(d,f'more-{x}',[0,1,2]) for x in allm]
    table=[]
    for line in order(d,'more tests',saved[1:]):
        p,_,w=line.split()
        assert prime(int(p))
        v=[int(z) for z in w]
        assert len(v)==d and max(v)<=2
        a=sum(1<<j for j,t in enumerate(v) if t==1)
        b=sum(1<<j for j,t in enumerate(v) if t==2)
        table.append(''.join(str(perm[(a.bit_count()-b.bit_count()+(x&a).bit_count()-(x&b).bit_count())%3])
                              for x,perm in zip(allm,perms)))
    listing=order(d,'target list',range(len(panels)))
    return (dict(answers=table,reference=sorted(idx[x] for x in subset),
                 panels=[sorted(idx[x^move] for x in panels[j]) for j in listing]),
            listing,allm,perms,qs)

def verify(root,d,obs,groups,perms,qs):
    tests=order(d,'more tests',(root/f'primes{d}.txt').read_text().splitlines()[1:])
    src=make(qs,groups)
    for row,line in zip(obs['answers'],tests,strict=True):
        p=int(line.split()[0])
        lines=orbit(p)
        for i,x in enumerate(groups):
            want=perms[i].index(int(row[i]))
            for j,(v,w) in enumerate(src[x]):
                assert (line_at(v%p,w%p,p) in lines)==(j==want)
    print(d,len(groups),'groups',3*len(groups)*len(tests),'recurrence answers checked')

def trial(all_panels=False):
    root = Path('inputs')
    return hidden(root, 401, catalogue(root) if all_panels else panels(root))

if __name__ == '__main__':
    all_panels = "--all" in sys.argv
    obs, _, groups, perms, qs = trial(all_panels)
    assert len(groups) == (4533 if all_panels else 1205) and len(obs['reference']) == 800
    Path(sys.argv[1]).write_text(json.dumps(obs, separators=(',', ':'))+'\n')
    if '--full' in sys.argv:
        verify(Path('inputs'), 401, obs, groups, perms, qs)
