"""Two recurrence witnesses and small cases of the line-intersection argument."""
from itertools import product, combinations
from plane import L,bits
from symmetry import V, norm

def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))%3

def example(poly,output,expected):
    f=list(map(int,poly))
    ell=list(map(int,output))
    base=list(product(range(3),repeat=5))
    def advance(x):
        return tuple((a-x[-1]*b)%3 for a,b in zip((0,)+x[:-1],f))
    def mul(u,v):
        result=(0,)*5
        for a in u:
            result=tuple((b+a*c)%3 for b,c in zip(result,v))
            v=advance(v)
        return result
    e=(1,0,0,0,0)
    assert ell[-1]==1 and ell[0]==0 and f[-1]==1 and f[0]!=0
    assert all(any(dot(ell,mul(x,y)) for y in base) for x in base[1:])
    units={x for x in base if dot(x,ell)==0 and any(mul(x,y)==e for y in base)}
    rows={norm(x[1:4]) for x in units}
    hole,=set(V)-rows
    assert len(rows)==13
    rep={a:(0,)+a+((-dot(a,ell[1:4]))%3,) for a in V}
    full=[bits(i for i,a in enumerate(V) if dot(ell,mul(rep[a],rep[b]))==0) for b in V]
    assert set(full)==set(L)
    i=V.index(hole)
    assert ((full[i]>>i)&1)==expected
    print(poly,output,len(units),"unit hits, hole",hole,"on omitted line",bool(expected))

def incidence(q):
    points=[v for v in product(range(q),repeat=3) if next((x for x in v if x),0)==1]
    plane=[bits(i for i,x in enumerate(points) if sum(a*b for a,b in zip(x,v))%q==0) for v in points]
    n=q*q+q+1
    assert len(set(plane))==len(points)==n
    assert all((b&c).bit_count()==1 for b,c in combinations(plane,2))
    pairs={}
    for i,j in combinations(range(n),2):
        pair=(1<<i)|(1<<j)
        affected=bits(t for t,b in enumerate(plane) if (b&pair).bit_count()==1)
        assert affected.bit_count()==2*q
        if q>2:assert affected not in pairs
        pairs[affected]=pair
    seen=tight=0
    for x in combinations(range(n),q+1):
        d=bits(x)
        if d in plane:continue
        sec=miss=total=widest=0
        for h in plane:
            r=(d&h).bit_count()
            if r>=2:
                sec+=1
                total+=r
                widest=max(widest,r)
            elif not r:
                miss+=1
        assert sec+miss==total-q>=2*q
        assert (sec+miss==2*q)==(widest==q)
        tight+=widest==q
        seen+=1
    print("Order",q,"nonlines",seen,"tight",tight,"distinct changes",len(pairs))

if __name__=="__main__":
    example("211101","00111",0)
    example("220011","00001",1)
    for q in (2,3,5):
        incidence(q)
