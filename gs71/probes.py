"""Five-step measurements, carry decoder and comparison against hidden information."""
import json,sys
from itertools import product
from collections import Counter,defaultdict
from pathlib import Path
from model import FAMILIES,CLOUD
from views import raw

def dot(x,y):return sum(a*b for a,b in zip(x,y,strict=True))

def probe_points(ids):
    return [tuple(5*v-4*u for u,v in zip(CLOUD[ids[0]],CLOUD[h])) for h in ids[1:]]

def starts(f,s):
    x=f.start(s)
    step=f.power(f.beta,6)
    terms=[]
    for u in range(3):
        w=x
        v=[]
        for _ in f.recurrence:
            v.append(f.read(w))
            w=f.mul(w,step)
        terms.append(v)
        x=f.mul(x,f.power(f.beta,2))
    return terms

def measure(coeff,v,p,T):
    zeros=[]
    c=[a%p for a in coeff]
    for u,part in enumerate(v):
        x=[a%p for a in part]
        if len(c)==2:
            a,b=c
            for j in range(2,2*T):x.append((a*x[-1]+b*x[-2])%p)
        else:
            a,b,c1,d,e,f=c
            for j in range(6,2*T):
                x.append((a*x[-1]+b*x[-2]+c1*x[-3]+d*x[-4]+e*x[-5]+f*x[-6])%p)
        zeros.extend(3*j+u for j,h in enumerate(x) if not h)
    assert len(zeros)==2 and zeros[1]==zeros[0]+3*T
    return zeros[0]

def generate(src,dst,ids):
    with dst.open('w') as out:
        for f in FAMILIES:
            initial=[starts(f,s) for s in probe_points(ids)]
            for sub in ('','repeat'):
                for p,T,_ in raw(src/sub)[f.name]:
                    print(f.name,p,T,*(measure(f.recurrence,x,p,T) for x in initial),file=out)

def five(T,base,extra):
    # The pair list and all subsequent choices use only j, never u.
    assert T>=7
    lut=defaultdict(list)
    for u,v in product(range(3),repeat=2):
        lut[((5*v-4*u)//3)%T].append((u,v))
    assert len(lut)==7 and len(lut[0])==3
    tags=[(y-5*x+4*base[0])%T for x,y in zip(base[1:],extra,strict=True)]
    out=[]
    for u in range(3):
        labels=[u]
        for tag in tags:
            possible=[w for h,w in lut[tag] if h==u]
            if not possible:break
            v,=possible
            labels.append(v)
        if len(labels)==len(base):
            out.append(tuple(3*j+v for j,v in zip(base,labels,strict=True)))
    return out

def options(T,frame,old):
    # Independent exhaustive check using only the 64 previously measured positions.
    for u in product(range(3),repeat=5):
        k=tuple(3*old[i]+v for i,v in zip(frame['anchors'],u))
        if all((dot(x,k)%(3*T))//3==j for x,j in zip(frame['points'],old)):
            yield k

def check(src,path,frame):
    ids=frame['anchors']
    lines=path.read_text().splitlines()
    data={}
    for r in lines:
        name,p,T,*k=r.split()
        data[name,int(p),int(T)]=list(map(int,k))
    assert len(data)==len(lines)==84
    print('IDs',ids,'and four extra probes on these coordinates')
    for s in probe_points(ids):print(*s[:4])
    # Exact, unwrapped signatures. Any T greater than the width is sufficient.
    U=list(product(range(3),repeat=5))
    W=[tuple(dot(x,u)//3 for x in frame['points']) for u in U]
    span=max(max(c)-min(c) for c in zip(*W))
    multiplicities=Counter(Counter(W).values())
    assert multiplicities=={1:240,3:1}
    print('Integer carry signatures. Width',span,'singletons',multiplicities[1],'triple',multiplicities[3])
    for sub in ('','repeat'):
        counts=Counter()
        for name,batch in raw(src/sub).items():
            for p,T,k in batch:
                assert T>span
                probes=data.pop((name,p,T))
                J=[v//3 for v in k[256:320]]
                found=five(T,[J[i] for i in ids],[x//3 for x in probes])
                assert set(found)==set(options(T,frame,J))
                # All predictions in the measured affine frame, including the moved point.
                rows=frame['points']+[frame['new']]
                guessed={tuple(dot(x,a)%(3*T) for x in rows) for a in found}
                assert len(guessed)==len(found)
                assert len({tuple(v//3 for v in g) for g in guessed})==1
                targets=tuple(k[256:])
                assert targets in guessed
                assert all((5*k[256+h]-4*k[256+ids[0]]-z)%(3*T)==0
                           for h,z in zip(ids[1:],probes,strict=True))
                varying=len({v%3 for v in targets})>1
                assert len(guessed)==(1 if varying else 3)
                counts[varying]+=1
        print(sub or 'first','nonconstant',counts[True],'constant',counts[False],
              'positions',sum(counts.values())*65,'unique ordered',counts[True]*65)
    assert not data

if __name__=='__main__':
    src=Path('data')
    fr=json.loads((src/'frame.json').read_text())
    path=Path(sys.argv[1])
    if '--generate' in sys.argv:generate(src,path,fr['anchors'])
    check(src,path,fr)
