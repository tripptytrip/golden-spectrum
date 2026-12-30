"""Golden recurrence catalogue for a single ten-prime example. Python 3.10+."""
from math import gcd,prod

Q=(11,19,29,31,41,59,61,71,79,89)
G=((3,2),(1,2),(7,2),(6,1),(11,4),(8,1),(9,2),(3,4),(1,4),(13,4))
M=prod(Q)**3
# Prime and a certified number of terms sufficient to decide occurrence.
FIRST=((401,50),(761,95),(809,101),(1049,131),(1361,170),(1721,215),
       (3121,130),(4001,500),(6761,845))
FIXED=FIRST+((40519,2251),(50311,2795))
ODD=(109,9)
CHOICES=((541,15),(829,23),(811,45),(1279,71),(1999,111),(2251,125),(3331,185))
ALL=FIXED+(ODD,)+CHOICES

def mul(v,w):
    a,b=v
    c,d=w
    return a*c+5*b*d,a*d+b*c

def reduce_start(t,w):
    """Move along the orbit into the positive reduced cone, then reflect."""
    assert t*w!=0
    while t*w<0:
        t,w=2*t+5*w,t+2*w
    t,w=abs(t),abs(w)
    while 2*w<t and 2*t<5*w:
        t,w=5*w-2*t,t-2*w
    return (t,w),(abs(2*t-5*w),abs(t-2*w))

def first_terms(v):
    def U(t,w):return t*t+5*t*w+5*w*w
    return U(*v),U(*mul((2,1),v))

def catalog():
    """Mask bit i selects the conjugate of generator i. Hold the last sign positive."""
    assert all(abs(t*t-5*w*w)==p and (t+w)%2 for p,(t,w) in zip(Q,G))
    for mask in range(512):
        v=(1,0)
        for i,(x,y) in enumerate(G):
            v=mul(v,(x,-y if mask>>i&1 else y))
        v=mul(mul(v,v),v)
        for unit,z in enumerate(((1,0),(1,1),(3,1))):
            pair=reduce_start(*mul(v,z))
            for t,w in pair:
                assert min(t,w)>0 and gcd(t,w)==1 and t%5 and (t<=2*w or 2*t>=5*w)
                assert abs(t*t-5*w*w)==(4 if unit else 1)*M
            yield mask,unit,pair

def occurs(a,b,test):
    """Return one bit. The scalar return time is checked in verify.py."""
    p,d=test
    a,b=a%p,b%p
    for _ in range(d):
        if a==0:return '1'
        a,b=b,(18*b-a)%p
    return '0'

def bits(a,b,tests=FIXED):
    return ''.join(occurs(a,b,t) for t in tests)

def certify_terms(a,b,pair):
    """Independent exact check against both forward recurrences."""
    for j,start in enumerate(pair):
        x,y=first_terms(start)
        n=0
        while x<a:
            x,y=y,18*y-x
            n+=1
        if (x,y)==(a,b):return j,n
    return None
