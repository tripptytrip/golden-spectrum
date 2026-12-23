"""Independent scalar walks for the saved four-corner examples and full grid counts."""
from collections import Counter
from pathlib import Path
import json,sys
from faces import FAMILIES,FIELDS,GRID,FACES,normline

def initial(f,x,top,p):
    d=f.kind
    if top:q=[0]*(d-1)+[1]
    else:q=[d,f.a]+([f.a*f.a+2] if d==3 else [])
    while len(q)<2*d-1:q.append(f.a*q[-1]+q[-2]+(q[-3] if d==3 else 0))
    return [sum(u*v for u,v in zip(x,q[i:]))%p for i in range(d)]

def scalar(start,m,n,p):
    # The ordinary scalar terms at even indices are the full tick readings.
    a,b=start[:2]
    out=[]
    if len(start)==2:
        for _ in range(n):
            out.append(a)
            a,b=b,(a+m*b)%p
            a,b=b,(a+m*b)%p
    else:
        c=start[2]
        for _ in range(n):
            out.append(a)
            a,b,c=b,c,(a+b+m*c)%p
            a,b,c=b,c,(a+b+m*c)%p
    return out

def verify_faces(f,starts,p,T,top):
    counts=Counter()
    hits={}
    for i,x in enumerate(starts):
        v=initial(f,x,top,p)
        k=scalar(v,f.a,3*T,p)
        if k.count(0)==1:
            n=k.index(0)
            # The next d consecutive ordinary outputs give an equivalent state.
            # Compute the scalar window afresh using the original recurrence.
            for _ in range(2*n):
                v.append((f.a*v[-1]+v[-2]+(v[-3] if f.kind==3 else 0))%p)
            hits[i]=(n,normline(v[-f.kind:],p))
            counts['unique']+=1
        else:counts['multiple' if 0 in k else 'empty']+=1
    for a,b,c,d in FACES:
        if any(i not in hits for i in (a,b,c,d)):continue
        (k,l,m,n),states=zip(*(hits[i] for i in (a,b,c,d)))
        closed=(k+n-l-m)%(3*T)==0
        assert closed==(states[0]==states[1] or states[0]==states[2])
        ok=(k//3+n//3-l//3-m//3)%T in (0,1,T-1)
        distinct=len(set(states))==4
        counts.update(tested=1,collapsed=closed,open=not closed,coarse_pass=ok,
                      hidden=ok and not closed,distinct=distinct,distinct_hidden=distinct and ok)
    return [counts[s] for s in FIELDS]

def main(full):
    families={f.name:f for f in FAMILIES[:4]}
    starts={name:[f.start(s) for s in GRID] for name,f in families.items()}
    alltests=0
    for sub in ('','extra'):
        src=Path('data')/sub
        for key,E in json.loads((src/'examples.json').read_text()).items():
            f=families[E['family']]
            top=E['output']=='top'
            p,T=E['p'],E['T']
            for i,k in zip(E['face'],E['t']):
                initial_terms=initial(f,starts[f.name][i],top,p)
                values=scalar(initial_terms,f.a,6*T,p)
                assert [n for n,h in enumerate(values) if not h]==[k,k+3*T]
            a,b,c,d=E['t']
            pred=(b+c-a)%(3*T)
            assert (values[pred]==0)==(d==pred)
            print(key,f.name,E['output'],p,'predicted',pred,'value',values[pred],'actual',d)
        if full:
            for line in (src/'faces.txt').read_text().splitlines()[1:]:
                name,output,*fields=line.split()
                p,T,*expected=map(int,fields)
                f=families[name]
                assert verify_faces(f,starts[name],p,T,output=='top')==expected
                alltests+=1
    if full:print('All',alltests,'grid tables reproduced by scalar recurrence windows.')

if __name__=='__main__':main('--full' in sys.argv)
