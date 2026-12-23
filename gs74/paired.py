"""Optional row-to-column correspondence, supplied AFTER the blind reconstruction.
Solve for the polarity up to scalar and check explicit non-identifiability examples."""
from pathlib import Path
from itertools import combinations,combinations_with_replacement,product
import json,sys
from fields import field

def solve_form(F,A,B,match):
    k=len(A[0])
    pairs=list(combinations_with_replacement(range(k),2))
    n=len(pairs)
    pivots={}
    # Rows of Gx are proportional to y. Eliminate the unknown scalar by a minor.
    for i,x in enumerate(A):
        y=B[match[i]]
        if not any(y):continue
        h=next(j for j,v in enumerate(y) if v)
        def row(a):
            return [x[v] if u==a else x[u] if v==a else 0 for u,v in pairs]
        for j in range(k):
            v=[F.add[F.mul[y[h]][a]][F.neg[F.mul[y[j]][b]]] for a,b in zip(row(j),row(h))]
            for t in range(n):
                if not v[t]:continue
                if t in pivots:
                    v=[F.add[a][F.mul[F.neg[v[t]]][b]] for a,b in zip(v,pivots[t])]
                else:
                    pivots[t]=F.norm(v)
                    break
    assert len(pivots)==n-1
    free,=set(range(n))-pivots.keys()
    z=[int(i==free) for i in range(n)]
    for t in sorted(pivots,reverse=True):z[t]=F.neg[F.dot(z,pivots[t])]
    G=[[0]*k for _ in range(k)]
    for (i,j),v in zip(pairs,z):G[i][j]=G[j][i]=v
    assert F.rank(G)==k
    for i,x in enumerate(A):
        assert F.norm(tuple(F.dot(u,x) for u in G))==tuple(B[match[i]])
    return G

def example():
    F=field(3)
    base=[(0,0,1),(0,1,0),(1,0,2)]
    for fourth in [(1,1,0),(1,1,2)]:
        # In K[t]/(t^5) with beta=1+t and output [t^4], lifts are 1+x1*t+x2*t^2+x3*t^3.
        V=base+[fourth]
        assert F.rank(V)==3
        grid=[''.join('1' if F.dot(u,v[::-1]) else '0' for v in V) for u in V]
        assert grid==['0011','0101','1011','1111']
        collinear=[s for s in combinations(range(4),3) if F.rank([V[i] for i in s])==2]
        print('Partial',fourth,grid,'collinear triples',collinear)
        assert collinear==([] if fourth[-1]==0 else [(1,2,3)])

def main(predicted):
    truth=list(map(json.loads,Path('data/truth.jsonl').read_text().splitlines()))
    results=list(map(json.loads,Path(predicted).read_text().splitlines()))
    print('id q k isotropic_seen isotropic_total symmetric_form_up_to_scale')
    forms=[]
    for i,(P,T) in enumerate(zip(results,truth,strict=True),1):
        q=P['q'];k=P['k']
        if k<3:continue
        F=field(q)
        G=solve_form(F,P['rows'],P['cols'],T['match'])
        def iso(x):return F.dot(x,tuple(F.dot(row,x) for row in G))==0
        n=sum(any(x) and iso(x) for x in P['rows'])
        m=sum(iso(x) for x in F.points(k))
        assert n==sum(any(x) and not F.dot(x,T['cols'][T['match'][j]]) for j,x in enumerate(T['rows']))
        assert m==sum(not F.dot(x,[F.dot(u,x) for u in T['gram']]) for x in F.points(k))
        print(i,q,k,n,m,*(''.join(map(str,row)) for row in G))
        forms.append(m)
    # Two unpaired tables both reduce to the complete point/dual dot product.
    for P in results[13:15]:
        assert set(map(tuple,P['rows']))==set(map(tuple,P['cols']))==set(product(range(2),repeat=4))
    assert forms[13:15]==[15,7]
    example()

if __name__=='__main__':main(sys.argv[1])
