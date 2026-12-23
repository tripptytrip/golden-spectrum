"""Ground truth and erased grids from polynomial recurrences with a unit anchor.
Polynomials, output coefficients and quotient coordinates in low-degree-first order."""
from fields import field
from hashlib import sha256
from pathlib import Path
import json,sys

def trim(a):
    while a and a[-1]==0:a.pop()
    return a

def unit(F,u,f):
    a,b=list(f),trim(list(u))
    while b:
        while len(a)>=len(b):
            c=F.neg[F.mul[a[-1]][F.inv[b[-1]]]]
            for i,z in enumerate(reversed(b),1):
                a[-i]=F.add[a[-i]][F.mul[c][z]]
            trim(a)
        a,b=b,a
    return len(a)==1

def model(q,f,l):
    F=field(q)
    k=len(f)-3
    assert len(l)==k+2 and f[-1]==1 and f[0] and l[0]==0 and l[-1]==1
    s=list(l)
    for i in range(k+1):s.append(F.neg[F.dot(s[i:],f[:-1])])
    H=[s[i:i+k+2] for i in range(k+2)]
    assert F.rank(H)==k+2
    basis=[]
    for i in range(1,k+1):
        x=[0]*(k+2)
        x[i]=1
        x[-1]=F.neg[l[i]]
        basis.append(x)
    G=[[F.dot(u,[F.dot(row,v) for row in H]) for v in basis] for u in basis]
    assert F.rank(G)==k
    U=[];miss=[]
    for v in F.points(k):
        x=(0,)+v+(F.neg[F.dot(l[1:-1],v)],)
        assert F.dot(x,l)==0
        possible=[c for c in F.K if unit(F,(c,)+x[1:],f)]
        if possible:U.append(v)
        else:miss.append(v)
    return G,U,miss

def perm(n,tag):
    return sorted(range(n),key=lambda j:sha256(f'gs74/{tag}/{j}'.encode()).digest())

def build(q,f,l):
    G,U,miss=model(q,f,l)
    F=field(q)
    U=[(0,)*len(G)]+U
    V=[F.norm([F.dot(row,u) for row in G]) for u in U]
    label=str([q,f,l])
    a,b=(perm(len(U),label+t) for t in ['row','column'])
    rows=[U[i] for i in a]
    cols=[V[i] for i in b]
    grid=[''.join('1' if F.dot(x,y) else '0' for y in cols) for x in rows]
    assert len(set(grid))==len(set(zip(*grid)))==len(grid)
    truth=dict(q=q,k=len(G),poly=f,output=l,gram=G,rows=rows,cols=cols,match=[b.index(i) for i in a],miss=miss)
    return grid,truth

def records():
    # First comes the order-five example used in the demo.
    # Next come a repeated linear factor and the small quadratic examples.
    inputs=[
        (3,'211101','00111'),
        (3,'220011','00001'),
        (3,'1220211',None),
        (3,'10122021',None),
        (3,'2020101',None),
        (3,'1010101',None),
        (4,'211211','00231'),
        (4,'2303301',None),
        (5,'3040201',None),
        (7,'654321',None),
        (9,'121121',None),
        (2,'1100101',None),
        (2,'1110000111',None),
        (2,'1010101',None),
        (2,'1010101','001001'),
        (3,'20001','0211'),
        (5,'11111',None)]
    for q,f,l in inputs:
        yield q,list(map(int,f)),list(map(int,l or ('0'*(len(f)-2)+'1')))

if __name__=='__main__':
    out=Path(sys.argv[1])
    with (out/'grids.txt').open('w') as g,(out/'truth.jsonl').open('w') as t:
        for config in records():
            bits,truth=build(*config)
            print(*bits,file=g)
            print(json.dumps(truth,separators=(',',':')),file=t)
