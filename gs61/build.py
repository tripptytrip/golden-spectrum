"""Build the self-contained visual explanation with outward-rounded distance bounds."""
from pathlib import Path
import json
import sys
from math import isqrt
from bounds import dot,geometry
from corners import coefficients,limits,N,C,J

k=coefficients()
_,counts,best,hits=limits(k)
S=sum(max(0,x) for x in k)
P=sum(max(0,k[j]) for j in J)
H,Hm,perm,old=geometry()
cases=sorted(hits)
def down(n,d):
    return isqrt(1000000*n)//d
def up(n,d):
    return down(n,d)+1

def distances(slope):
    den=2*S
    v=[9*S if i in C else min(18*S,max(0,9*S+slope*k[i])) for i in range(396)]
    squares=3*S*S+sum(min(v[j],18*S-v[j])**2 for j in J)
    caps=[]
    for digits in cases:
        cost=9*P+sum(k[j]*d for j,d in zip(C,digits))-N//3
        cap=squares+4*S*cost*slope
        caps.append(up(cap,den))
    goal=[a-den*d for a,d in zip(v,old)]
    x=[0]*396
    scale=den
    for _ in range(4):
        lift=[s*(scale//den) for s in goal]
        for i,j in enumerate(perm):
            lift[j]+=H[i][j]*x[i]
        x=[dot(row,lift) for row in H]
        scale*=198
    err=sum((dot(col,x)-2*t*(scale//den))**2 for col,t in zip(zip(*Hm),goal))
    weighted=sum((78 if j<197 else 91)*min(a%scale,-a%scale)**2 for j,a in enumerate(x))
    lower=down(weighted,scale)-up(err,2*scale)
    if slope==5500:
        assert max(caps)<51000 and lower>51400
    return [slope,lower,caps]

payload=dict(patterns=[[list(t),best[t]*10**7//N,counts[t]] for t in sorted(best,key=best.get,reverse=True)],
             digits=cases,dist=[distances(v) for v in range(2500,8501,250)])
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('explore.html')
out.write_text(Path('viewer.in').read_text().replace('@@PROOF@@',json.dumps(payload,separators=(',',':'))))
