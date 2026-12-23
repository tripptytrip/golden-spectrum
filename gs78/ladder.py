"""Follow-up after freezing the two layers. Parity families with a single extra row."""
from itertools import product
from pathlib import Path
from collections import defaultdict
import json,sys,gc
from model import graph,forward,actions
from panels import prior,view_of,trade,sweep,reveal,signed
from reference import reference

def two_sides(v,d):
    """Exact compression of pair-compatible tables for this family. Only pair values enter."""
    k=v[()]
    def size(i):return (k-v[i,])//2
    def joint(i,j):
        a,b=sorted((i,j))
        if i==j:return size(i)
        return (k-v[i,]-v[j,]+v[a,b])//4
    marker=next(j for j in range(d) if size(j)==1)
    odd=tuple(joint(i,marker) for i in range(d))
    assert all(x in (0,1) for x in odd)
    special=''.join(map(str,odd))
    groups=[]
    for i in range(d):
        if size(i)==odd[i]:continue
        for group in groups:
            j=group[0]
            if size(i)+size(j)-2*joint(i,j)==(odd[i]^odd[j]):
                group.append(i)
                break
        else:groups.append([i])
    r=len(groups)
    assert 2**(r-1)==k-1 and max(map(len,groups))<=2
    # A clean row uses one bit per group, all other columns are zero.
    # Half an r-cube with no adjacent pair is exactly one parity class.
    tables=[]
    for side in (0,1):
        rows=[special]
        for bits in product("01",repeat=r):
            if bits.count("1")%2==side:
                x=["0"]*d
                for b,g in zip(bits,groups):
                    for i in g:x[i]=b
                rows.append(''.join(x))
        candidate=tuple(sorted(rows))
        if prior(candidate) and view_of(candidate,2)==v:tables.append(candidate)
    assert len(tables)==2
    return tables,tuple(g[0] for g in groups)

def experiment(t,P,full):
    d=2*t+1
    A,B=trade((1,)+(2,)*(t-1),2,((1<<(d-2))+3,))
    a,b=sweep(A),sweep(B)
    pair=reveal(a,2)
    assert pair==reveal(b,2)
    worlds,cols=two_sides(pair,d)
    assert set(worlds)=={A,B}
    scores={}
    for w in worlds:
        levels=graph(w)
        nodes=sum(map(len,levels))
        scores[w]=forward(levels,P["message"])
        del levels
        gc.collect()
    print("Order family",t,"patterns",len(A),"questions",d,"reports",len(a))
    for idx,(w,obs) in enumerate(((A,a),(B,b))):
        current=worlds[:]
        path=[]
        for r in range(2,t+1):
            shortlist=actions([scores[x] for x in current],(1,2),P['head'])
            path.append([r,[x+1 for x in shortlist]])
            if shortlist:break
            if r<t:
                if full:
                    v=reveal(obs,r+1)
                    current=[x for x in current if view_of(x,r+1)==v]
                else:
                    # The two completions agree below t by parity. At order t one projection suffices.
                    if r+1==t:
                        observed=signed(obs,cols)
                        current=[x for x in current if (d+1-2*t)*signed(x,cols)==observed]
        assert shortlist
        costs=reference(w)[0]
        learned=[-v for v,attr in scores[w]]
        assert costs==learned
        assert set(shortlist)=={i for i in (1,2) if costs[i]==min(costs[1:3])}
        print(" Side",idx,"2 vs 3",*costs[1:3],"gap",abs(costs[1]-costs[2]),"path",path,"optimal openers",*[j+1 for j,v in enumerate(costs) if v==min(costs)])
        if t==3:assert len(path)==1 and len(shortlist)==2
        else:assert len(path)==t-1 and len(shortlist)==1
    assert [scores[A][i][0] for i in (1,2)]==[scores[B][i][0] for i in (2,1)]
    print(" Signed count at order",t,"on columns",*[i+1 for i in cols],"is",signed(a,cols),"or",signed(b,cols))
if __name__=="__main__":
    p=json.loads(Path(sys.argv[1]).read_text())
    for t in range(3,7):experiment(t,p,"--full" in sys.argv)
