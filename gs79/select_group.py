"""Frozen inference. No report rows, keys, order, search over subsets or higher statistics."""
import json,sys
from pathlib import Path

def activation(weights,k,x,y,z):
    # Two orientations have shared parameters. Zero means compatible.
    return max([0]+[a*u+b*v+c*z+e*k for a,b,c,e in weights for u,v in ((x,y),(y,x))])

def propose(view,weights,erase=None):
    d,n=view['d'],view['n']
    assert d>=4 and n%(d+1)==0
    k=n//(d+1)
    trace=[]
    def clean(i,j):
        # Index of the ordered pair i<j in a triangular array. Index 0 is constant.
        assert 0<=i<j<=d
        q=1 if i==0 else 2
        index=i*(2*d+1-i)//2+j-i-1
        value=view['sums'][index]
        trace.append([i,j,value])
        den=d+1-2*q
        assert value%den==0
        return 0 if q==erase else value//den
    singles=[k]
    groups=[[0]]
    for j in range(1,d+1):
        y=clean(0,j)
        singles.append(y)
        for group in groups:
            i=group[0]
            z=clean(i,j) if i else y
            if activation(weights,k,singles[i],y,z)>0:
                group.append(j)
                break
        else:
            groups.append([j])
    return dict(skip=groups[0][1:],blocks=groups[1:],pick=[g[0] for g in groups[1:]],trace=trace)

if __name__=='__main__':
    w=json.loads(Path(sys.argv[1]).read_text())
    for line in sys.stdin:
        print(json.dumps(propose(json.loads(line),w),separators=(',',':')),flush=True)
