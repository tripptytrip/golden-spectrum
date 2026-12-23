"""Use only two sets of point equations. No point coordinates are read here."""
from collections import Counter

def sub(x,y):return tuple(a-b for a,b in zip(x,y,strict=True))

def derive(known,r,i):
    c=(1,1,-1,-1)
    return tuple(-c[r.index(i)]*sum(w*known[h][j] for h,w in zip(r,c) if h!=i)
                 for j in range(len(next(iter(known.values())))))

def peel(common):
    rows=set(common)
    left=set.union(*(set(r) for r in rows))
    steps=[]
    while rows:
        freq=Counter(i for r in rows for i in r)
        # Resolve ties starting at ID 63, then 0, 1, ...
        i=min(freq,key=lambda h:(freq[h],(h+1)%64))
        steps.append((i,min(r for r in rows if i in r)))
        left.remove(i)
        rows={r for r in rows if i not in r}
    steps.reverse()
    return sorted(left),steps

def frame(a,b):
    diff=a^b
    i,=set.intersection(*(set(r) for r in diff))
    common={r for r in a&b if i not in r}
    anchors,steps=peel(common)
    v={h:tuple(int(k==h) for k in anchors) for h in anchors}
    for h,r in steps:v[h]=derive(v,r,h)
    e1,e2=min(a-b),min(b-a)
    old,new=derive(v,e1,i),derive(v,e2,i)
    shift=sub(new,old)
    same=sorted((h,k) for h in v for k in v if sub(v[h],v[k])==shift)
    for rels,z in [(a,old),(b,new)]:
        pts={**v,i:z}
        assert all(derive(pts,r,r[0])==pts[r[0]] for r in rels)
    return dict(index=i,common=len(common),anchors=anchors,steps=steps,
                examples=[e1,e2],old=old,new=new,shift=shift,same=same,
                points=[v.get(h,old) for h in range(len(v)+1)])
