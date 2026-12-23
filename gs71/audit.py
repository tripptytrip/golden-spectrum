"""Independent scalar starts and predictions, including the finer tribonacci clock."""
from pathlib import Path
from model import *
from views import raw
import sys

THETA=(0,-1,1)  # tau^2 - tau

def finer_coeffs():
    # Pairwise products of powers. The six roots are 64*(tau_i/tau_j)^2.
    def ps(a,b):
        v=[3,a,a*a+2*b]
        for _ in range(3,13):v.append(a*v[-1]+b*v[-2]+v[-3])
        return v
    f=ps(1,1)
    g=ps(-1,-1)
    s=[64**k*(f[2*k]*g[2*k]-3) for k in range(7)]
    c=[1]
    for j in range(1,7):
        n=-sum(c[j-h]*s[h] for h in range(1,j+1))
        assert n%j==0
        c.append(n//j)
    return [-h for h in c[1:]]

def initial(f,fine,ids):
    beta=THETA if fine else f.beta
    if fine:
        assert f.name=='tribonacci' and f.power(beta,3)==(0,2,0)
    coeff=finer_coeffs() if fine else f.recurrence
    d=len(coeff)
    step=f.power(beta,6)
    advance=f.power(beta,2)
    out=[]
    for i in ids:
        x=f.start(ALL[i])
        if fine:
            # Form theta^3 Z^6 directly, in the original integral basis.
            z=f.one
            for t,h in zip(f.factors,ALL[i],strict=True):
                z=f.mul(z,f.power(f.factor(t,h>0),abs(h)))
            x=f.mul(f.power(beta,3),f.power(z,6))
        data=[]
        for _ in range(3):
            v=x
            terms=[]
            for j in range(2*d+2):
                terms.append(f.read(v))
                if j>=d:
                    assert terms[j]==sum(a*terms[j-i-1] for i,a in enumerate(coeff))
                v=f.mul(v,step)
            data.extend(terms[:d])
            x=f.mul(x,advance)
        out.append(data)
    return coeff,out

def stream(src,quick):
    readings=raw(src)
    ids=[0,256+MOVED,320] if quick else range(len(ALL))
    for f in FAMILIES:
        for fine in range(1+(f.name=='tribonacci')):
            coeff,out=initial(f,fine,ids)
            for p,T,ks in readings[f.name]:
                H=T*(3 if fine else 1)
                print('theta' if fine else f.name,p,H,len(coeff),len(ids))
                print(*(c%p for c in coeff))
                for i,data in zip(ids,out,strict=True):
                    k=ks[i]
                    if fine:k=3*((k+1)%H)
                    print(k,*(v%p for v in data))

if __name__=='__main__':stream(Path(sys.argv[1]),'--quick' in sys.argv)
