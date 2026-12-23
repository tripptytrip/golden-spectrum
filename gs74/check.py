"""Score predictions only after the decoder exits. Check a single semilinear
change of coordinates on BOTH axes against the hidden recurrence and all holes."""
from pathlib import Path
from collections import Counter
from itertools import combinations,product
import sys,json
from fields import field

def lines(p):return Path(p).read_text().splitlines()

def maprow(F,x,M):
    return tuple(F.dot(x,v) for v in zip(*M))

def mapcol(F,M,y):
    return tuple(F.dot(u,y) for u in M)

def correspondence(F,P,T):
    k=P['k']
    A=list(map(tuple,P['rows']))
    B=list(map(tuple,P['cols']))
    X=list(map(tuple,T['rows']))
    Y=list(map(tuple,T['cols']))
    E=[tuple(int(i==j) for i in range(k)) for j in range(k)]
    if F.q==2:
        relations={(0,)*k:(0,)*k}
        for v,u in zip(A,X):
            if v not in relations:
                relations.update({tuple(a^b for a,b in zip(r,v)):tuple(a^b for a,b in zip(s,u))
                                  for r,s in relations.items()})
        M=[relations[e] for e in E]
        options=[(M,False)]
    else:
        base=[X[A.index(e)] for e in E]
        options=[]
        for twist in ([False,True] if F.q!=F.p else [False]):
            M=[base[0]]
            for i in range(1,k):
                j=next(j for j,a in enumerate(A) if a[0] and a[i] and sum(bool(t) for t in a)==2)
                v=tuple(map(F.frob,A[j])) if twist else A[j]
                d,=[d for d in range(1,F.q)
                    if F.norm(tuple(F.add[z][F.mul[F.mul[d][v[i]]][w]] for z,w in zip(base[0],base[i])))==X[j]]
                M.append(tuple(F.mul[d][x] for x in base[i]))
            options.append((M,twist))
    for M,twist in options:
        tau=lambda v:tuple(map(F.frob,v)) if twist else tuple(v)
        act=lambda v:F.norm(maprow(F,tau(v),M))
        if not all(act(a)==x for a,x in zip(A,X,strict=True)):continue
        if not all(F.norm(mapcol(F,M,y))==tau(b) for b,y in zip(B,Y,strict=True)):continue
        assert F.rank(M)==k
        complete=set(F.points(k))
        assert {act(a) for a in complete}==complete
        assert {act(a) for a in complete-set(A)}==set(map(tuple,T['miss']))
        assert {F.norm(mapcol(F,M,y)) for y in complete-set(Y)}=={tau(b) for b in complete-set(B)}
        return act,twist
    raise AssertionError("No simultaneous coordinate change")

def flats(F,k,t):
    # All t-dimensional vector subspaces, each once, via reduced row echelon bases.
    for piv in combinations(range(k),t):
        free=[(i,j) for i,u in enumerate(piv) for j in range(u+1,k) if j not in piv]
        for entries in product(F.K,repeat=len(free)):
            M=[[int(j==p) for j in range(k)] for p in piv]
            for (i,j),v in zip(free,entries):M[i][j]=v
            yield frozenset(F.norm(maprow(F,c,M)) for c in F.points(t))

def exact_flats(F,k,action,t):
    original=set(flats(F,k,t))
    transform={v:action(v) for v in F.points(k)}
    assert {frozenset(transform[x] for x in s) for s in original}==original
    return original

def incidence(grid,P,T):
    k=P['k'];F=field(P['q'])
    assert k==T['k'] and F.q==T['q']
    action,twist=correspondence(F,P,T)
    for i,x in enumerate(P['rows']):
        for j,y in enumerate(P['cols']):
            assert bool(F.dot(x,y))==(grid[i][j]=='1')
    for i,x in enumerate(T['rows']):
        assert F.norm(mapcol(F,T['gram'],x))==tuple(T['cols'][T['match'][i]])
    L=exact_flats(F,k,action,2)
    planes=exact_flats(F,k,action,3)
    def index(points,lines):
        lut={tuple(v):j for j,v in enumerate(points)}
        return {tuple(sorted(pair)):sum(1<<i for i in pts) for l in lines
                for pts in [[lut[v] for v in l if v in lut]] for pair in combinations(pts,2)}
    D=index(P['rows'],L)
    assert D==index(T['rows'],L)
    hits=[int(row[::-1],2) for row in grid]
    fail=0;wrong=0
    for (i,j),mask in D.items():
        closure=sum(1<<a for a,r in enumerate(hits) if r and not r&~(hits[i]|hits[j]))
        assert closure&mask==mask
        if closure!=mask:fail+=1
        wrong+=(closure^mask).bit_count()
    n=len(grid)-1
    assert len(D)==n*(n-1)//2
    return F.q,k,n,len(T['miss']),len(L),len(planes),len(D),fail,wrong,int(twist)

def census(pred):
    n=fields=geometries=0
    orders=Counter()
    for line,key,record in zip(lines('data/bits.txt'),lines('data/key.txt'),lines(pred),strict=True):
        R=line.split()
        q,d,r,n0=map(int,key.split())
        x=json.loads(record)
        assert x['k']==r-2
        orders[r-2]+=1
        if r>=4:
            assert q==x['q']
            fields+=1
        else:assert x['q'] is None
        if r>=5:
            assert q==2
            F=field(q)
            assert F.rank(x['rows'])==F.rank(x['cols'])==r-2
            assert [''.join(str(F.dot(a,b)) for b in x['cols']) for a in x['rows']]==R
            geometries+=1
        n+=1
    print('GS73 records',n,'orders',sorted(orders.items()),'fields',fields,'coordinate fits',geometries)

def main(pred,extra):
    census(pred)
    print('id q k seen missing lines planes pairs naive_wrong_pairs extra_memberships frobenius')
    sums=Counter()
    for i,(l,t,p) in enumerate(zip(lines('data/grids.txt'),lines('data/truth.jsonl'),lines(extra),strict=True),1):
        P=json.loads(p);T=json.loads(t)
        assert (P['q'],P['k'])==(T['q'],T['k'])
        if T['k']<3:
            print('field only',i,T['q'],T['k']);continue
        a=incidence(l.split(),P,T)
        print(i,*a)
        sums.update(grids=1,seen=a[2],missing=a[3],lines=a[4],planes=a[5],pairs=a[6],
                    naive_wrong_pairs=a[7],extra_memberships=a[8],cells=(a[2]+1)**2,twists=a[9])
    print('Totals',dict(sums))

if __name__=='__main__':main(*sys.argv[1:])
