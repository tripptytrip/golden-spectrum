"""Generate reflected starts independently of the observation program."""
from math import gcd, prod, isqrt
import sys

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

def starts(book):
    idx='ABCD'.index(book)
    sizes=[5,5,6,7]
    d=sizes[idx]
    Q=[p for p in range(600,950) if p%5 in (1,4) and all(p%i for i in range(2,isqrt(p)+1))]
    shift=sum(sizes[:idx])
    Q=Q[shift:shift+d]
    assert len(Q)==d
    G=[next((x,y) for y in range(1,100) for x in range(1,250) if abs(x*x-5*y*y)==p) for p in Q]
    for i in range(16):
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
    book=sys.argv[1]
    S=list(starts(book))
    assert len(set(S))==len(S)==48
    print(len(S))
    for v in S:
        print(*terms(v))
