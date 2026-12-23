"""Recover an incidence representation from an anonymous binary rectangle.
0 is success, 1 failure. No numerical metadata or correspondence between axes."""
from itertools import combinations,permutations,product
from collections import defaultdict
from pathlib import Path
import json,sys
from fields import field

def rank2(words):
    pivots={}
    for x in words:
        while x:
            i=x.bit_length()-1
            if i in pivots:x^=pivots[i]
            else:
                pivots[i]=x
                break
    return len(pivots)

def transpose(words,n):
    return [sum(((x>>i)&1)<<j for j,x in enumerate(words)) for i in range(n)]

def info(cols):
    # Keep the sizes of the largest possible survivors at each depth.
    # Includes the all-success row.
    n=len(cols)
    cur={(1<<n)-1}
    maxima=[]
    while cur:
        maxima.append(max(w.bit_count() for w in cur))
        cur={w & ~x for w in cur for x in cols if w&x}
    k=len(maxima)-1
    q=None
    if k>=2:q=2 if rank2(cols)==k else max(3,maxima[k-2]-2)
    return k,q

def ones(x):
    while x:
        low=x&-x
        yield low.bit_length()-1
        x^=low

def frommask(x,k):return [(x>>i)&1 for i in range(k)]

def binary(rows,cols,k):
    # Select independent columns. Rows become their binary evaluations.
    test=[]
    for i,c in enumerate(cols):
        if rank2([cols[j] for j in test]+[c])>len(test):test.append(i)
    assert len(test)==k
    image={0:0}
    for i,j in enumerate(test):
        image.update({x^cols[j]:y^(1<<i) for x,y in image.items()})
    return [[(r>>j)&1 for j in test] for r in rows],[frommask(image[c],k) for c in cols]

def supports(masks,basis):
    T=defaultdict(list)
    labels=[]
    for i,m in enumerate(masks):
        s=tuple(j for j,t in enumerate(basis) if m>>t&1)
        T[s].append(i)
        labels.append(s)
    return T,labels

def candidates(R,C,k,q):
    # Select row axes that have private columns. Their projective duals are unique.
    pairs=list(combinations(range(k),2))
    triples=list(combinations(range(k),3))
    for rows in combinations([i for i,r in enumerate(R) if r],k):
        private=[]
        for i in rows:
            x=R[i]
            for j in rows:
                if i!=j:x&=~R[j]
            if not x:break
            if x.bit_count()!=1:break
            private.append(x.bit_length()-1)
        if len(private)<k:continue
        X,S=supports(R,private)
        Y,T=supports(C,rows)
        required=1 if q==3 else q-1
        if not all(len(X[p])>=required and len(Y[p])>=required for p in pairs):continue
        if not all(len(X[t])>={3:1,4:6}.get(q,(q-1)**2) for t in triples):continue
        yield rows,private,X,Y,S,T

def ratios(q,R,Y,S):
    # For x with two nonzero entries, record the private two-axis column
    # that annihilates its ratio, or the one omitted level when q=3.
    ans=[]
    for r,s in zip(R,S):
        labels={}
        for p in combinations(s,2):
            hits=[j for j,i in enumerate(Y[p]) if not (r>>i&1)]
            if not hits:
                assert q==3 and len(Y[p])==1
                labels[p]=1
            else:
                assert len(hits)==1
                labels[p]=hits[0]
        ans.append(labels)
    return ans

def propagate(F,triples,first):
    # Assign a=x1/x0. For each j>1, write b=xj/x0 and c=xj/x1.
    # For every observed triple, b = a*c. Normalise the first b level to 1.
    B={0:1};C={}
    while True:
        m=len(B)+len(C)
        for x,y,z in triples:
            if y in B:
                v=F.mul[B[y]][F.inv[first[x]]]
                if z in C and C[z]!=v:return None
                C[z]=v
            if z in C:
                v=F.mul[C[z]][first[x]]
                if y in B and B[y]!=v:return None
                B[y]=v
        if m==len(B)+len(C):break
    return B

def laws(F,k,tokens):
    # The first pair's colours are abstract. Try the possible field names.
    # For orders 3 and 4 we can enumerate the remaining small choices outright.
    q=F.q
    allperms=[(1,)+s for s in permutations(range(2,q))]
    for first in allperms:
        rest=[]
        for j in range(2,k):
            links=[(t[0,1],t[0,j],t[1,j]) for t in tokens if (0,1) in t and (0,j) in t]
            if q<=4:
                rest.append(allperms)
            else:
                B=propagate(F,links,first)
                if B is None or set(B.values())!=set(range(1,q)):break
                rest.append([tuple(B[h] for h in range(q-1))])
        if len(rest)!=k-2:continue
        for more in product(*rest):
            law={(0,j):dict(enumerate(s)) for j,s in enumerate((first,)+more,1)}
            possible=True
            for i,j in combinations(range(1,k),2):
                L={}
                for t in tokens:
                    if (0,i) not in t or (0,j) not in t:continue
                    v=F.mul[law[0,j][t[0,j]]][F.inv[law[0,i][t[0,i]]]]
                    h=t[i,j]
                    if h in L and L[h]!=v:
                        possible=False;break
                    L[h]=v
                if not possible or len(set(L.values()))!=len(L):
                    possible=False;break
                if len(L)==q-2:
                    a,=set(range(q-1))-L.keys()
                    b,=set(range(1,q))-set(L.values())
                    L[a]=b
                if not possible or set(L.values())!=set(range(1,q)):
                    possible=False;break
                law[i,j]=L
            if possible:yield law

def vector(F,k,s,weights):
    v=[0]*k
    if s:v[s[0]]=1
    for j in s[1:]:v[j]=weights[s[0],j]
    if any(F.mul[v[i]][a]!=v[j] for (i,j),a in weights.items()):return None
    return v

def fit(F,R,C,k,tokens,S,T,X,law):
    A=[];B=[]
    for s,t in zip(S,tokens):
        v=vector(F,k,s,{p:law[p][h] for p,h in t.items()})
        if v is None:return None
        A.append(v)
    for s,c in zip(T,C):
        weights={}
        for p in combinations(s,2):
            options=[y for y in range(1,F.q)
                     if all(bool(F.add[1][F.mul[y][law[p][tokens[i][p]]]])==bool(c>>i&1) for i in X[p])]
            if len(options)!=1:return None
            weights[p]=options[0]
        v=vector(F,k,s,weights)
        if v is None:return None
        B.append(v)
    for i,x in enumerate(A):
        for j,y in enumerate(B):
            if bool(F.dot(x,y))!=bool(R[i]>>j&1):return None
    return A,B

def solve(grid):
    n=len(grid)
    assert len(set(grid))==n and all(len(s)==n and set(s)<={'0','1'} for s in grid)
    R=[int(s[::-1],2) for s in grid]
    C=transpose(R,n)
    assert len(set(C))==n and 0 in R and 0 in C
    k,q=info(C)
    out=dict(k=k,q=q)
    if k<3:return out
    F=field(q)
    if q==2:
        A,B=binary(R,C,k)
    else:
        axes,dual,X,Y,S,T=next(candidates(R,C,k,q))
        out.update(axes=axes,dual=dual)
        tokens=ratios(q,R,Y,S)
        for law in laws(F,k,tokens):
            result=fit(F,R,C,k,tokens,S,T,X,law)
            if result:
                A,B=result
                break
        else:raise ValueError('No compatible labelling')
    out.update(rows=A,cols=B)
    return out

if __name__=='__main__':
    with Path(sys.argv[1]).open() as grids, Path(sys.argv[2]).open('w') as out:
        for line in grids:
            print(json.dumps(solve(line.split()),separators=(',',':')),file=out,flush=True)
