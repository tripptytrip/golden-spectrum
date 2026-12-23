"""Explore changing the cubic readout. Compare complete periods at genuine squares."""
from model import *

def reduce(x,p):return tuple(v%p for v in x)

def projective(f,p):
    step=f.power(f.beta,6)
    x=f.one
    for j in range(1,p*p+1):
        x=reduce(f.mul(x,step),p)
        if x[1:]==(0,0):return j
    raise ValueError(p)

def trace(f,x):
    return 3*x[0]+f.a*x[1]+(f.a*f.a+2*f.b)*x[2]

def zeros(f,p,x,L,rule):
    step=f.power(f.beta,2)
    hits=[]
    x=reduce(x,p)
    for k in range(3*L):
        if not rule(f,x)%p:hits.append(k)
        x=reduce(f.mul(x,step),p)
    return hits

def seek(f,roots,rule,primes):
    starts=[f.start(r) for r in GRID]
    for p in primes:
        if not prime(p) or not f.disc%p or any(f.norm(t)%p==0 for t in f.factors):continue
        if sum(f.norm(t)%p==0 for t in range(p))!=roots:continue
        L=projective(f,p)
        if L<6:continue
        seen={}
        for i in range(8):
            for k in range(i+1,8):
                for m in range(256):
                    if (m>>i)&1 or (m>>k)&1:continue
                    square=[m,m+(1<<i),m+(1<<k),m+(1<<i)+(1<<k)]
                    for h in square:
                        if h not in seen:seen[h]=zeros(f,p,starts[h],L,rule)
                        if len(seen[h])!=1:break
                    else:
                        vals=[seen[h][0] for h in square]
                        a,b,c,d=[h//3 for h in vals]
                        v=(a-b-c+d)%L
                        if min(v,L-v)>1:
                            return p,L,square,vals,min(v,L-v)
    return None

if __name__=='__main__':
    for f in FAMILIES[2:4]:
        for number,test,limit in [(1,trace,70),(3,trace,300),(3,Family.read,350)]:
            print(f.name,number,test.__name__,seek(f,number,test,range(5,limit)),flush=True)
