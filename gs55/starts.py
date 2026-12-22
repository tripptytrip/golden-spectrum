"""Generate reflected starts independently of the observation program."""
from pathlib import Path
from math import gcd, prod, isqrt
import sys,csv

def mul(v,w):
    t,r=v
    x,y=w
    return t*x+5*r*y,t*y+x*r

def reduce_pair(t,r):
    while t*r<0:
        t,r=mul((2,1),(t,r))
    t,r=abs(t),abs(r)
    while 2*r<t and 2*t<5*r:
        t,r=5*r-2*t,t-2*r
    return abs(2*t-5*r),abs(t-2*r)

def starts(d):
    if d==10:
        with Path(__file__).with_name('inputs').joinpath('catalog.csv').open() as f:
            for i,r in enumerate(csv.DictReader(f)):
                assert int(r['id'])==i+1 and (int(r['mask']),int(r['unit']))==divmod(i,3)
                yield int(r['reflected_t']),int(r['reflected_w'])
        return
    if d==8:
        Q=[p for p in range(90,200) if p%5 in (1,4) and all(p%i for i in range(2,isqrt(p)+1))][:8]
        assert Q==[101,109,131,139,149,151,179,181]
    else:
        assert d in (5,6)
        Q=[11,19,29,31,41,59][:d]
    G=[next((x,y) for y in range(1,100) for x in range(1,250) if abs(x*x-5*y*y)==p) for p in Q]
    if d in (5,6):
        G=[(3,2),(1,2),(7,2),(6,1),(11,4),(8,1)][:d]
    for i in range(1<<(d-1)):
        v=(1,0)
        for k,(a,b) in enumerate(G):
            v=mul(v,(a,-b if i>>k&1 else b))
        v=mul(mul(v,v),v)
        for j,h in enumerate(((1,0),(1,1),(3,1))):
            t,r=reduce_pair(*mul(v,h))
            assert t>0 and r>0 and gcd(t,r)==1 and abs(t*t-5*r*r)==prod(Q)**3*(4 if j else 1)
            yield t,r

def terms(v):
    def u(t,r):
        return t*t+5*r*t+5*r*r
    return u(*v),u(*mul((2,1),v))

if __name__=='__main__':
    d=int(sys.argv[1])
    S=list(starts(d))
    assert len(set(S))==len(S)==3<<(d-1)
    print(len(S))
    for v in S:
        print(*terms(v))
