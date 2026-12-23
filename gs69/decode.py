"""Direct calculation from anonymous agreements and unordered panel lists.
No sign coordinates, sign masks, reference indices or previous certificates.
"""
import json
from pathlib import Path
from itertools import permutations,product,combinations
from collections import Counter
import sys
from relations import from_parts,entries


def reduce_common(relations,common,n):
    """Eliminate the common zero equations on observed group values.
    Retain only four independent solutions, with a shared denominator.
    """
    m=n-4
    assert len(common)==m
    cols=list(range(n))
    rows=[]
    for j in common:
        row=[0]*n
        for k,t in entries(relations[j]):
            row[k]=t
        rows.append(row)
    prev=1
    for i,a in enumerate(rows):
        h=next(k for k in range(i,n) if a[k]%3)
        if i!=h:
            cols[i],cols[h]=cols[h],cols[i]
            for r in rows:r[i],r[h]=r[h],r[i]
        p=a[i]
        suffix=a[i+1:]
        for b in rows[i+1:]:
            u=b[i]
            b[i]=0
            b[i+1:]=[(p*x-u*y)//prev for x,y in zip(b[i+1:],suffix)]
        prev=p
    delta=prev
    assert delta%3
    basis=[]
    for k in range(m,n):
        v=[0]*n
        v[k]=delta
        for i in range(m-1,-1,-1):
            s=-sum(x*y for x,y in zip(rows[i][i+1:],v[i+1:]))
            v[i],rem=divmod(s,rows[i][i])
            assert rem==0
        u=[0]*n
        for j,l in enumerate(cols):u[l]=v[j]
        basis.append(u)
    def apply(r):
        terms=entries(r)
        return [sum(u[j]*t for j,t in terms) for u in basis]
    residuals=[apply(r) for r in relations]
    assert all(residuals[j]==[0]*4 for j in common)
    return residuals,abs(delta)


def triple(a,b,c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])
            +a[2]*(b[0]*c[1]-b[1]*c[0]))


def cross(rows):
    for a,b,c in combinations(rows,3):
        z=[(-1)**i*triple(*(r[:i]+r[i+1:] for r in (a,b,c))) for i in range(4)]
        if any(x%3 for x in z):return z
    raise ValueError("More than one missing direction")


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def order(t):
    if t==0:raise ValueError("Unbounded at a singular panel")
    k=0
    while t%3==0:
        k+=1
        t//=3
    return k


def depths(res,tails,delta):
    stats=[]
    scale=delta**3
    for ids in tails:
        rows=[res[i] for i in ids]
        z=cross(rows)
        # Three rows give zero. The fourth gives the determinant up to sign.
        vals=[abs(dot(r,z)) for r in rows]
        det=sum(vals)
        index,rem=divmod(det,scale)
        assert rem==0
        e=order(index)
        assert index==3**e
        stats.append((e,z))
    ds=[e for e,_ in stats]
    largest=max(ds)
    last=ds.index(largest)
    q=3**largest
    v=[dot(x,stats[last][1])%q for x in res]
    assert all(v[i]==0 for i in tails[last]) and any(t%3 for t in v)
    return ds,v


def calibration(first,second,q):
    # Try every coefficient in the box, including zeros and repetitions.
    def table(xs,radius):
        out={}
        for w in product(range(-radius,radius+1),repeat=4):
            y=dot(xs,w)%q
            assert y not in out
            out[y]=w
        return out
    radius=0
    solutions=[]
    while not solutions:
        radius+=1
        u,v=table(first,radius),table(second,radius)
        solutions=[a for a in u if a%3 and 3*a%q in v]
        print("Radius",radius,"vectors per quartet",len(u),"matches",len(solutions))
    if len(solutions)!=2 or sum(solutions)!=q:
        raise ValueError("Ambiguous calibration")
    unit=min(solutions)
    profile=sorted(map(abs,u[unit]))
    assert sorted(map(abs,v[3*unit%q]))==profile
    print("Recovered magnitudes",*profile)
    return unit,profile


def weighted(values,tails,d):
    top=max(d)
    q=3**top
    t=[[values[i] for i in ids] for ids in tails]
    unit,profile=calibration(t[d.index(0)],t[d.index(1)],q)
    inv=pow(unit,-1,q)
    x=[v*inv%q for v in values]
    # Fix the remaining overall sign by the first nonzero value.
    first=next(t for t in x if t)
    if first>q//2:x=[-t%q for t in x]
    candidates=[tuple(a*b for a,b in zip(w,sg)) for w in permutations(profile)
                for sg in product((-1,1),repeat=4)]
    wanted={3**i:i for i in range(top)}
    records=[]
    for ids in tails:
        xs=[x[i] for i in ids]
        if not any(xs):
            records.append((top,[]))
            continue
        good=[]
        for w in candidates:
            y=dot(xs,w)%q
            if y in wanted:good.append((wanted[y],w))
        assert len(good)==1
        records.append(good[0])
    assert [e for e,_ in records]==d and sorted(d)==list(range(top+1))
    hist=Counter(order(t) if t else top for t in x)
    print("Individual group counts by height",sorted(hist.items()))
    print(top,"unique signed sums at one scale. Terminal quartet all zero.")
    return x,records


def decode(doc,binary):
    assert set(doc)=={'groups','panels'}
    panels=doc['panels']
    n=len(panels[0])
    assert all(len(p)==len(set(p))==n for p in panels)
    fixed=set.intersection(*map(set,panels))
    tails=[sorted(set(p)-fixed) for p in panels]
    rel=from_parts(doc['groups'],n,binary)
    res,delta=reduce_common(rel,sorted(fixed),n)
    print("Common groups",len(fixed),"remaining expressions per group",len(res[0]))
    ds,y=depths(res,tails,delta)
    print(len(ds),"panels, depths from",min(ds),"to",max(ds))
    x,records=weighted(y,tails,ds)
    # Recheck every group expression and panel zero at the final power.
    q=3**max(ds)
    piv={a.bit_length()-1:x[i] for i,(a,b) in enumerate(rel) if b==0 and a.bit_count()==1}
    assert len(piv)==n
    assert all((sum(piv[i]*t for i,t in entries(r))-v)%q==0 for r,v in zip(rel,x,strict=True))
    assert all(x[j]==0 for j in panels[ds.index(max(ds))])
    return dict(values=list(map(str,x)),results=records)


if __name__=='__main__':
    doc=json.loads(Path(sys.argv[1]).read_text())
    out=decode(doc,sys.argv[2])
    Path(sys.argv[3]).write_text(json.dumps(out,separators=(',',':'))+'\n')
