"""Independent local consistency calculation once groups and adjacency
are known. Discard the inferred member labels, sort each triple by row ID,
and solve using a list of the allowed six-face cube relations."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
from math import prod
import sys,json
from basics import moves
from recover import read

# A rule is a dot product equal to its last entry, all modulo 3.
# Use 1 or 2 for a nonzero coefficient and normalise the first to one.
LAWS=[(1,)+a+(b,) for a in product((1,2),repeat=3) for b in range(3)]
FACES=[tuple(x for x in range(8) if x>>i&1==v) for i in range(3) for v in (0,1)]
ALL=(1<<24)-1

def norm(s,b):
    return tuple(v*s[0]%3 for v in s)+(s[0]*b%3,)

def template(f,a,b):
    co=[a[x]*sgn for x,sgn in zip(f,(1,-1,-1,1))]
    c=-sum(b[x]*sgn for x,sgn in zip(f,(1,-1,-1,1)))
    return LAWS.index(norm(co,c))

@lru_cache(None)
def coherent():
    # All independent renamings of an ordinary cube. Fix global sign and
    # remove an arbitrary affine shift at 0,1,2,4 to avoid duplication.
    by_face=[[0]*24 for _ in range(6)]
    seen=set()
    for signals in product((1,2),repeat=7):
        a=(1,)+signals
        for t,u,v,w in product(range(3),repeat=4):
            b=[0,0,0,t,0,u,v,w]
            codes=tuple(template(f,a,b) for f in FACES)
            assert codes not in seen
            mask=1<<len(seen)
            seen.add(codes)
            for i,r in enumerate(codes):by_face[i][r]|=mask
    assert len(seen)==10368
    return by_face,(1<<len(seen))-1

def square_data(groups,rows):
    inv={x:(g,k) for g,t in enumerate(groups) for k,x in enumerate(sorted(t))}
    valid={}
    for vals in product(range(3),repeat=4):
        valid[vals]={j for j,t in enumerate(LAWS) if sum(a*b for a,b in zip(t,vals))%3==t[4]}
    n=len(groups)
    laws={tuple(sorted((x,x^a,x^b,x^a^b))):set(range(24))
          for a,b in combinations(moves(n),2) for x in range(n)}
    for row in rows:
        A=sorted(inv[v] for v in row)
        f=tuple(x for x,y in A)
        if f in laws:laws[f].intersection_update(valid[tuple(y for x,y in A)])
    assert all(laws.values())
    return laws

def linear_outputs(a,b,c):
    return {tuple((u*i+v*j+w*k)%3 for i,j,k in zip(a,b,c)):(u,v,w)
            for u,v,w in product((1,2),repeat=3)}

def possibilities():
    # Each map on a square determines vertex 3 from vertices 0,1,2.
    def eq(co):return norm((*co,-1),0)[:4]
    A,B,C,D=[tuple(int(i==j) for i in range(4)) for j in range(4)]
    ab,ac,bc=(linear_outputs(A,x,y) for x,y in ((B,C),(B,D),(C,D)))
    for E,F,G in product(ab,ac,bc):
        U=linear_outputs(B,E,F)
        V=linear_outputs(C,E,G)
        W=linear_outputs(D,F,G)
        for z in sorted(U.keys()&V.keys()&W.keys()):
            yield tuple(map(eq,(bc[G],U[z],ac[F],V[z],ab[E],W[z])))

@lru_cache(None)
def catalog():
    # Match the three possible paths to the opposite corner explicitly.
    # Translations at 3,5,6,7 specify all constants once the seeds are zero.
    by_face=[[0]*24 for _ in range(6)]
    seen=set()
    for normal in possibilities():
        for t,u,v,w in product(range(3),repeat=4):
            b=[0,0,0,t,0,u,v,w]
            codes=tuple(LAWS.index(co+(sum(c*b[i] for c,i in zip(co,f))%3,))
                        for co,f in zip(normal,FACES))
            assert codes not in seen
            mask=1<<len(seen)
            seen.add(codes)
            for i,r in enumerate(codes):by_face[i][r]|=mask
    assert len(seen)==41472
    return by_face,(1<<len(seen))-1

@lru_cache(None)
def translate(order):
    return [LAWS.index(norm([t[i] for i in order],t[4])) for t in LAWS]

def cubes(n):
    for axes in combinations(moves(n),3):
        for base in range(n):
            x=[base]
            for i in axes:x+=[v^i for v in x]
            if min(x)!=base:continue
            table=[]
            for f in FACES:
                sub=tuple(x[i] for i in f)
                key=tuple(sorted(sub))
                table.append((key,translate(tuple(key.index(y) for y in sub))))
            yield table

def possible(C,laws,strict):
    index,mask=coherent() if strict else catalog()
    for j,(key,tr) in enumerate(C):
        allowed=0
        for a in laws[key]:allowed|=index[j][tr[a]]
        mask&=allowed
        if not mask:break
    return mask

def propagate(n,laws,strict=False):
    index,_=coherent() if strict else catalog()
    systems=list(cubes(n))
    rounds=[]
    while True:
        sizes=Counter(map(len,laws.values()))
        nxt={f:opts.copy() for f,opts in laws.items()}
        counts=[]
        for C in systems:
            mask=possible(C,laws,strict)
            counts.append(mask.bit_count())
            assert mask,'incompatible faces'
            for j,(key,tr) in enumerate(C):
                keep=nxt[key]
                keep.difference_update(a for a in list(keep) if not mask&index[j][tr[a]])
        assert all(nxt.values())
        rounds.append(dict(remaining=prod(map(len,laws.values())),
                           sizes=dict(sorted(sizes.items())),unique_cubes=counts.count(1),
                           cubes=len(counts)))
        if nxt==laws:break
        laws=nxt
    return laws,rounds

def transport(n,laws):
    # Extract the invariant on edges directly from singleton face rules.
    edge={}
    for f,A in laws.items():
        assert len(A)==1
        t=LAWS[next(iter(A))]
        for i,j in combinations(range(4),2):
            a,b=f[i],f[j]
            if a^b not in moves(n):continue
            v=-1 if t[i]==t[j] else 1
            assert edge.setdefault((a,b),v)==v
    assert len(edge)==n*n.bit_length()//2
    path=[0]
    for direction in moves(n):path.append(path[-1]^direction)
    assert path[-1]==0
    sign=[edge[tuple(sorted((a,b)))] for a,b in zip(path,path[1:])]
    return path,sign

def section_test(n,laws,groups,words):
    # Check the resolved tables against all predicted global words.
    inv={v:(i,k) for i,g in enumerate(groups) for k,v in enumerate(sorted(g))}
    Y=[dict(inv[v] for v in row) for row in words]
    assert all(len(w)==n for w in Y)
    for f,options in laws.items():
        rule=LAWS[next(iter(options))]
        expected={w for w in product(range(3),repeat=4) if
                  sum(a*b for a,b in zip(rule,w))%3==rule[-1]}
        assert len(expected)==27
        assert {tuple(row[i] for i in f) for row in Y}==expected

def run(data,fitted,strict=False):
    records={}
    for d in (5,6,7):
        n=1<<(d-1)
        for stage in ('first','early'):
            name=stage+str(d)
            groups=read(fitted/(name+'.map'))
            # Use only the underlying triples in graph order, never the stored
            # permutation of the three members.
            groups=list(map(sorted,groups))
            laws=square_data(groups,read(data/(name+'.txt')))
            resolved,rounds=propagate(n,laws,strict)
            print(name,rounds,flush=True)
            record=dict(passes=rounds)
            if rounds[-1]['remaining']==1:
                path,signs=transport(n,resolved)
                record.update(loop=path,signs=signs,product=prod(signs))
                assert prod(signs)==-1
                section_test(n,resolved,groups,read(fitted/('predicted'+str(d)+'.txt')))
            records[name]=record
    return records

if __name__=='__main__':
    assert __debug__
    info=run(Path(sys.argv[1]),Path(sys.argv[2]),"--strict" in sys.argv)
    Path(sys.argv[3]).write_text(json.dumps(info,indent=2)+'\n')
