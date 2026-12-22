"""Exploratory worked example, chosen after the primary scan.
Check the arithmetic construction, then iterate the recurrence without
using a membership test. A simultaneous sign at the end certifies closure.
"""
from math import gcd, isqrt
from starts import mul, starts, terms

G = [(17,2), (7,8), (19,4), (3,8), (24,7)]
assert [abs(x*x-5*y*y) for x,y in G] == [269,271,281,311,331]
one = (1,0)

def prime(p):
    return p >= 2 and all(p%r for r in range(2,isqrt(p)+1))

def power(z,m,p):
    t = one
    while m:
        if m%2:
            t = tuple(a%p for a in mul(t,z))
        z = tuple(a%p for a in mul(z,z))
        m //= 2
    return t

def construction(p,n,r,s,sign):
    assert prime(p) and p%5 in (1,4) and p == 36*n+1
    assert gcd(n,6) == 1 and n == r*s and r != s and prime(r) and prime(s)
    phi = ((p+1)//2,)*2
    assert power(phi,6*n,p) == one
    c = power(phi,4*n,p)
    assert c != one and power(c,3,p) == one
    assert power(phi,12*n,p) == one
    for q in (r,s):
        assert power(phi,12*(n//q),p) != one
    for (x,y), w in zip(G,[sign,sign,0,0,0]):
        # (x+y sqrt(5))/(x-y sqrt(5)) = (x+y sqrt(5))^2 / norm.
        inv = pow(x*x-5*y*y,-1,p)
        delta = tuple(a*inv%p for a in mul((x,y),(x,y)))
        assert power(delta,6*n,p) == power(c,(-w)%3,p)
    print('p',p,'h',n,'shift',*c,'coefficients',sign,sign,0,0,0)

def expected(sign):
    return [3*x+(sign*(2-2*(x&1)-2*((x>>1)&1)))%3 for x in range(16)]

def direct(p,h,want):
    assert prime(p)
    yes = []
    for i,z in enumerate(starts(5)):
        a,b = terms(z)
        x,y = a%p,b%p
        initial = x,y
        hit = False
        for _ in range(h):
            if not x:
                hit = True
            x,y = y,(18*y-x)%p
        assert (x,y) == initial or ((-x)%p,(-y)%p) == initial
        if hit:
            yes.append(i)
    assert yes == want, (p,yes,want)
    print('p',p,'steps per source',h,'accepted zero-based rows',*yes)

if __name__ == '__main__':
    construction(36937981,1026055,5,205211,1)
    construction(3983869,110663,7,15809,-1)
    direct(36937981,1026055,expected(1))
    direct(3983869,110663,expected(-1))
    direct(514711,28595,expected(1))
    direct(101346499,1876787,[2,3,6,10])
