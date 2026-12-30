"""Reconstruct the two lists of prime tests, in the search order used here."""
from math import isqrt
from families import *

def columns(p,seeds):
    # The projective backwards orbit of the zero line is finite and periodic.
    x,y=0,1
    seen=set()
    while True:
        seen.add(p if x==0 else y*pow(x,-1,p)%p)
        x,y=(18*x-y)%p,x
        if not x:break
    return (p,len(seen)),[int((p if a%p==0 else b*pow(a,-1,p)%p) in seen)
                         for a,b in seeds]

def discover():
    seeds=[first_terms(pair[0]) for m,u,pair in catalog()]
    pivots={}
    first=[]
    odd=None
    remaining=set(range(512))
    adaptive=[]
    unit_rows=[]
    for p in range(3,52000,2):
        if len(first)==9 and p%9!=1:continue
        if p%5 not in (1,4) or p in Q or any(p%q==0 for q in range(3,isqrt(p)+1,2)):continue
        test,h=columns(p,seeds)
        if sum(h)==768 and h[::3]==h[1::3]==h[2::3]:
            v=sum((h[3<<i]^h[0])<<i for i in range(9))
            if any(h[3*k]!=(((v&k).bit_count()&1)^h[0]) for k in range(512)):continue
            for j in sorted(pivots,reverse=True):v=min(v,v^pivots[j])
            if v:
                first.append(test)
                pivots[v.bit_length()-1]=v
        if sum(h)!=512 or any(sum(h[i:i+3])!=1 for i in range(0,1536,3)):continue
        winners=[h[i:i+3].index(1) for i in range(0,1536,3)]
        if not any(winners) and odd is None:odd=test
        if any(winners) and remaining:
            adaptive.append(test)
            remaining={m for m in remaining if winners[m]==0}
        for old,pattern in unit_rows:
            if all(a!=b for a,b in zip(pattern,winners)):
                assert tuple(first)+(old,test)==FIXED
                assert odd==ODD and not remaining
                assert sorted(adaptive)==sorted(CHOICES)
                print('Fixed primes',*[p for p,d in FIXED])
                print('Adaptive alternatives after the first nine',ODD[0],*[p for p,d in CHOICES])
                return
        unit_rows.append((test,winners))
    raise AssertionError('No suitable test set found')

if __name__=='__main__':discover()
