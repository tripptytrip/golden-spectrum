"""Native linear observations on exactly the GS71 grids. No index-form readings."""
from itertools import combinations
from pathlib import Path
from collections import Counter
import json,sys
from gs71_model import FAMILIES,GRID,prime

def normline(v,p):
    a=next(x for x in v if x)
    return tuple(x*pow(a,-1,p)%p for x in v)

def period(f,p):
    b=f.power(f.beta,6)
    x=f.one
    for j in range(1,p*p+p+2):
        x=tuple(t%p for t in f.mul(x,b))
        if not any(x[1:]):return j
    raise AssertionError((f.name,p))

def measure(f,p,V,starts):
    """At time k take beta^(2k) times the start. Accumulate both outputs."""
    out=[]
    m=f.a
    for z in starts:
        tr,top=[],[]
        if f.kind==2:
            x,y=(t%p for t in z)
            for k in range(V):
                if (2*x+m*y)%p==0:tr.append((k,(x,y)))
                if y==0:top.append((k,(x,y)))
                x,y=(x+m*y)%p,(m*x+(1+m*m)*y)%p
        else:
            x,y,w=(t%p for t in z)
            for k in range(V):
                if (3*x+m*y+(m*m+2)*w)%p==0:tr.append((k,(x,y,w)))
                if w==0:top.append((k,(x,y,w)))
                x,y,w=(y+m*w)%p,(y+(m+1)*w)%p,(x+m*y+(1+m*m)*w)%p
        def compress(values):
            return (len(values),values[0][0],normline(values[0][1],p)) if len(values)==1 else (len(values),-1,None)
        out.append((compress(tr),compress(top)))
    return out

def squares():
    for i,k in combinations(range(8),2):
        for m in range(256):
            if not ((m>>i)&1 or (m>>k)&1):
                yield m,m+2**i,m+2**k,m+2**i+2**k
FACES=list(squares())
assert len(FACES)==1792

def error(a,b,c,d,M):
    x=(a-b-c+d)%M
    return min(x,M-x)

def score(p,f,label,T,rows,examples):
    n=Counter()
    for c,k,v in rows:n['unique' if c==1 else 'multiple' if c else 'empty']+=1
    for face in FACES:
        if not all(rows[h][0]==1 for h in face):continue
        k=[rows[h][1] for h in face]
        states=[rows[h][2] for h in face]
        exact=error(*k,3*T)
        j=[t//3 for t in k]
        coarse=error(*j,T)
        collapsed=states[0] in states[1:3]
        distinct=len(set(states))==4
        assert (exact==0)==collapsed
        if f.kind==2:assert collapsed
        if collapsed:assert coarse<=1
        n['tested']+=1
        n['collapsed']+=collapsed
        n['open']+=not collapsed
        n['coarse_pass']+=coarse<=1
        n['hidden']+=not collapsed and coarse<=1
        n['distinct']+=distinct
        n['distinct_hidden']+=distinct and coarse<=1
        key=None
        if f.name=='plastic' and label=='trace' and p==223 and face==(131,135,195,199):
            key='GS71'
        elif distinct and T>=7 and not collapsed:
            key='rounded' if coarse<=1 else 'visible'
        elif collapsed and T>=7 and len(set(j))==4:
            key='exact'
        elif not collapsed and coarse<=1 and T>=7 and not distinct:
            key='rounded_repeat'
        if key and key not in examples:
            examples[key]=dict(family=f.name,output=label,p=p,T=T,face=face,
                   t=k,j=j,states=states,exact=exact,coarse=coarse)
    return [n[x] for x in FIELDS]
FIELDS='empty unique multiple tested collapsed open coarse_pass hidden distinct distinct_hidden'.split()

def run(dst,extra=False):
    examples={}
    allrows=[]
    summary={}
    primes=[p for p in range(5,80) if prime(p)]+[197,223]
    if extra:primes=[p for p in range(80,1001) if prime(p) and p not in (197,223)]
    for f in FAMILIES[2 if extra else 0:4]:
        starts=[f.start(s) for s in GRID]
        for label in ['trace','top']:summary[f.name,label]=Counter()
        for p in primes:
            if f.disc%p==0 or any(f.norm(b)%p==0 for b in f.factors):continue
            if extra and sum(f.norm(n)%p==0 for n in range(p))!=3:continue
            T=period(f,p)
            measurements=measure(f,p,3*T,starts)
            for i,label in enumerate(('trace','top')):
                counts=score(p,f,label,T,[r[i] for r in measurements],examples)
                assert sum(counts[:3])==256
                allrows.append([f.name,label,p,T]+counts)
                summary[f.name,label].update(dict(zip(FIELDS,counts)))
    with (dst/'faces.txt').open('w') as out:
        print('family output p T',*FIELDS,file=out)
        for v in allrows:print(*v,file=out)
    (dst/'examples.json').write_text(json.dumps(examples,indent=2)+'\n')
    print('family output',*FIELDS)
    for (name,label),counts in summary.items():
        print(name,label,*(counts[k] for k in FIELDS))
    print('Clocks',len(allrows),'face tests',sum(r[7] for r in allrows))
    for key,v in examples.items():print(key,v['family'],v['output'],v['p'],v['T'],v['face'],v['t'],v['j'],v['exact'],v['coarse'])

if __name__=='__main__':run(Path(sys.argv[1]),'--extra' in sys.argv)
