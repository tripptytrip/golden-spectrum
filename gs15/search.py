"""Find candidate prime questions by sampling ten sign choices.
Only the independent full-catalogue verification is used as a certificate.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'gs14'))
from families import catalog, first_terms, Q, FIRST,FIXED
from itertools import permutations
from math import isqrt
from collections import defaultdict
from functools import reduce
from operator import xor

def small_primes(y):
    comp=bytearray(y+1)
    for p in range(2,isqrt(y)+1):
        if not comp[p]:
            comp[p*p::p]=bytes([1])*((y-p*p)//p+1)
    return (p for p in range(7,y+1,2) if not comp[p] and p%5 in (1,4) and p not in Q)

def factors(v):
    k=2
    while k*k<=v:
        if v%k==0:
            yield k
            while v%k==0:v//=k
        k=3 if k==2 else k+2
    if v>1:yield v

def power(x,y,d,p):
    # (x+y sqrt(5))^d in the quadratic ring
    a,b=1,0
    while d:
        if d&1:a,b=(a*x+5*b*y)%p,(a*y+b*x)%p
        x,y=(x*x+5*y*y)%p,(2*x*y)%p
        d//=2
    return a,b

def order_ok(d,p):
    return (power(9,4,d,p)[1]==0 and
            all(power(9,4,d//q,p)[1]!=0 for q in factors(d)))

def samples(y):
    sign,unit=defaultdict(list),defaultdict(list)
    starts=[first_terms(pair[0]) for m,u,pair in catalog() if m.bit_count()<=1]
    for p in small_primes(y):
        def flag(i):
            a,b=starts[i]
            return int(not power((b-9*a)%p,4*a%p,d,p)[1])
        if p%36==19:
            d=(p-1)//18
            if not order_ok(d,p):continue
            h=[next((j for j in range(3) if flag(3*k+j)),-1) for k in range(10)]
            if -1 in h or sum(flag(j) for j in range(3))!=1:continue
            z=[(v-h[0])%3 for v in h[1:]]
            unit[tuple(z+[(h[0]-sum(z))%3])].append((p,d))
        if p%8==1:
            for index in [24,8]:
                if (p-1)%index:continue
                d=(p-1)//index
                if not order_ok(d,p):continue
                h=[flag(3*k) for k in range(10)]
                if len(set(h))==1 or not flag(3*h.index(1)+1) or not flag(3*h.index(1)+2):continue
                mask=sum((v^h[0])<<j for j,v in enumerate(h[1:]))
                sign[mask].append((p,d,h[0]))
    return sign,unit

def step(x,i,b=1):
    return x[:i]+((x[i]+b)%3,)+x[i+1:]

def groups(units):
    """Two pairs centered one coordinate apart and one further selector."""
    pairs=defaultdict(set)
    for z in units:
        for a in range(10):
            if step(z,a) in units:
                pairs[step(z,a,-1)].add(a)
    for x,aa in pairs.items():
        for a in aa:
            for b in range(10):
                if a==b:continue
                for u in (1,2):
                    y=step(x,b,u)
                    for c in pairs.get(y,()):
                        if c in (a,b):continue
                        for d in range(10):
                            if d in (a,b,c):continue
                            for v in (1,2):
                                z=step(step(x,b,-u),d,v)
                                if z in units:
                                    t=(step(x,a),step(x,a,-1),step(y,c),step(y,c,-1),z)
                                    yield (a,b,c,d),t

def invert(rows):
    a=[v|(1<<(9+i)) for i,v in enumerate(rows)]
    for i in range(9):
        bit=1<<i
        j=next((j for j in range(i,9) if a[j]&bit),None)
        if j is None:return
        a[i],a[j]=a[j],a[i]
        for j in range(9):
            if i!=j and a[j]&bit:a[j]^=a[i]
    return [v>>9 for v in a]

def parity(v):return v.bit_count()%2

def sign_design(q,sign,tries=30000):
    import random
    a,b,c,d=q
    v=[((1<<i)^(1<<b))&511 for i in (a,c,d)]
    bucket=defaultdict(list)
    for k in range(512):
        bucket[sum(parity(w&k)<<i for i,w in enumerate(v))].append(k)
    best=None
    rng=random.Random(15)
    for _ in range(tries):
        cols=[rng.choice(bucket[j]) for j in (3,5,6,3,5,6,3,5,rng.choice([1,2,4,7]))]
        inv=invert(cols)
        if not inv:continue
        x=[sum(((m>>j)&1)<<i for i,m in enumerate(inv)) for j in range(9)]
        f=x[:3]+[x[0]^x[1]^x[2]^x[8]]+x[3:6]+[x[3]^x[4]^x[5]^x[8]]+x[6:8]+[x[6]^x[7]^x[8]]
        if not all(z in sign for z in f):continue
        ps=[min(sign[z],key=lambda item:item[1]) for z in f]
        score=(max(x[1] for x in ps),sum(x[1] for x in ps))
        if best is None or score<best[0]:best=(score,f,ps)
    return best

def extension(sign,units):
    # Choose two further unit tests varying along the same coordinate as
    # the two old selectors. Pair equal parity-check columns using a matching.
    base=[next(k for k in sign if any(y[0]==p for y in sign[k])) for p,d in FIRST]
    inv=invert(base)
    vals=[sum(((m>>i)&1)<<j for j,m in enumerate(inv)) for i in range(9)]
    norm=[x^1023 if x>>3&1 else x for x in vals]+[0]*3
    f=next(k for k in units if units[k][0]==FIXED[-2])
    assert units[step(f,3,2)][0]==FIXED[-1]
    def match(edges,k):
        if k==0:return []
        if len(set(a for edge in edges for a in edge))<2*k:return None
        for i,e in enumerate(edges):
            rest=match([b for b in edges[i+1:] if not set(b)&set(e)],k-1)
            if rest is not None:return [e]+rest
        return None
    possible=[]
    for z in units:
        b=step(z,3)
        if b not in units:continue
        supp=sum(1<<i for i in range(10) if z[i]!=f[i] and i!=3)
        edges=[(i,j) for i in range(9) for j in range(i+1,12)
               if ((norm[i]^norm[j])&supp).bit_count()==1]
        layout=match(edges,5)
        if layout:
            possible.append((max(units[z][0][0],units[b][0][0]),z,b,layout))
    _,z,b,layout=min(possible)
    free=[i for i in range(9) if all(i not in e for e in layout)]
    best=None
    for labels in permutations((3,5,6,7)):
        row=[0]*9
        it=iter(labels)
        for i,j in layout:
            if j>=9:row[i]=1<<(j-9)
            else:row[i]=row[j]=next(it)
        for i in free:row[i]=next(it)
        masks=[reduce(xor,[m for i,m in enumerate(base) if row[i]>>j&1]) for j in range(3)]
        ps=[min(sign[m],key=lambda x:x[1])[:2] for m in masks]
        score=(sum(d for p,d in ps),row,ps)
        if best is None or score<best:best=score
    h=step(f,3)
    starts=[first_terms(pair[0]) for mask,u,pair in catalog() if mask.bit_count()<=1]
    target=[starts[3*k+(sum(h)+(h[k-1] if k else 0))%3] for k in range(10)]
    nonhit=starts[(sum(h)+1)%3]
    for p in small_primes(20000000):
        if p%36!=19:continue
        d=(p-1)//18
        if power(9,4,d,p)[1]:continue
        if all(power((y-9*x)%p,4*x%p,d,p)[1]==0 for x,y in target) and order_ok(d,p):
            if power((nonhit[1]-9*nonhit[0])%p,4*nonhit[0]%p,d,p)[1]:break
    else:raise ValueError('Third selector not found')
    return (sign[reduce(xor,base)][0][:2],(p,d)), (*best[-1],(p,d),units[z][0],units[b][0])

def find():
    from codes import P18,ADD13,ADD17
    sign,units=samples(14000000)
    choices=[]
    for q,u in groups(units):
        v=step(u[-1],q[-1],u[-1][q[-1]]-u[0][q[-1]])
        if v in units:choices.append((max(units[z][0][0] for z in u+(v,)),q,u+(v,)))
    _,q,forms=min(choices)
    _,masks,tests=sign_design(q,sign)
    extra=sign[reduce(xor,masks)][0][:2]
    found=tuple(z[:2] for z in tests)+tuple(units[z][0] for z in forms[:5])+(extra,units[forms[-1]][0])
    assert found==P18
    print('Nested 16 and 18 tests',*[p for p,d in found])
    e13,e17=extension(sign,units)
    assert FIXED+e13==ADD13 and FIXED+e17==ADD17
    print('Two new primes',*[p for p,d in e13])
    print('Six new primes',*[p for p,d in e17])

if __name__=='__main__':find()
