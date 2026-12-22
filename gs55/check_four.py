"""Check only the listed finite witnesses. Uses the characteristic
polynomial of u[j+2] = 18 u[j+1] - u[j] and the reflected starts."""
from pathlib import Path
from math import isqrt
import sys
from starts import starts,terms


def power(b,c,h,p):
    # (b + c T)^h modulo T^2 - 18 T + 1, with coefficients mod p.
    x,y=1,0
    while h:
        if h&1:
            x,y=(x*b-y*c)%p,(x*c+y*(b+18*c))%p
        b,c=(b*b-c*c)%p,(2*b*c+18*c*c)%p
        h//=2
    return x,y


def period(p):
    assert p>89 and p%5 in (1,4)
    assert all(p%i for i in range(2,isqrt(p)+1))
    h=q=p-1
    assert power(0,1,h,p)==(1,0)
    for k in range(2,isqrt(q)+1):
        if q%k==0:
            while q%k==0:q//=k
            while h%k==0 and power(0,1,h//k,p)[1]==0:h//=k
    if q>1 and power(0,1,h//q,p)[1]==0:h//=q
    return h


def verify(d,path):
    raw=[terms(s) for s in starts(d)]
    assert len(raw)==len(set(raw))==3<<(d-1)
    P=list(map(int,(Path(__file__).parent/'inputs'/f'four{d}.txt').read_text().split()))
    assert P==sorted(set(P))
    with path.open('w') as f:
        for p in P:
            h=period(p)
            hits=[i for i,(a,b) in enumerate(raw) if power(b%p,(-a)%p,h,p)[1]==0]
            assert len(hits)==4
            f.write(f'{p} {sum(1<<i for i in hits):0{len(raw)//4}x}\n')
    print(d,'factors,',len(P),'primes checked,',len(P)*len(raw),'recurrence answers.')

if __name__=='__main__':
    assert __debug__
    for d in (5,6):
        verify(d,Path(sys.argv[1])/f'witness{d}')
