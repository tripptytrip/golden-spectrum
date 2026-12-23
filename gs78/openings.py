"""Selected follow-ups where every column is an eligible opening. Frozen weights only."""
from pathlib import Path
from itertools import product
import json,sys,gc
from panels import trade,sweep,reveal,view_of,possible,prior,signed
from model import graph,forward,actions,compare
from reference import reference

def instances():
    # These examples were found by searching for disjoint optimal opening sets.
    yield 4,trade((1,2,2,3),1,(166,485,431,107,137,83))
    yield 5,trade((1,2,2,2,2),1,(717,559,327,177,283,951,881))
    yield 6,trade((1,2,2,2,2,2),1,(421,351,3575,885,2539,2331,1831))

def compressed(v,d):
    """Condition clean moments on the last column. No access to any order above three."""
    j=d-1
    def restricted(side):
        return {S:(m+(-1)**side*v[S+(j,)])//2 for S,m in v.items() if len(S)<=2 and j not in S}
    a,b=restricted(0),restricted(1)
    small=list(possible(b,j))
    assert len(small)==1
    # The zero slice is supported on a cube of equal-column blocks.
    k=a[()]
    groups=[]
    for i in range(j):
        for g in groups:
            if a[g[0],i]==k:
                g.append(i)
                break
        else:groups.append([i])
    assert len(groups)>1 and 2*k==1<<len(groups) and max(map(len,groups))==2
    # Disjoint radius-one balls exclude adjacent compressed vertices.
    # Equality in the independent-set bound leaves the two parity classes.
    out=[]
    for side in (0,1):
        rows=[w+"1" for w in small[0]]
        for u in product("01",repeat=len(groups)):
            if u.count("1")%2!=side:continue
            w=["0"]*d
            for bit,cols in zip(u,groups):
                for i in cols:w[i]=bit
            rows.append(''.join(w))
        rows=tuple(sorted(rows))
        if prior(rows) and view_of(rows,3)==v:out.append(rows)
    return out

def run(t,pair,p):
    A,B=pair
    d=len(A[0])
    obs=[sweep(x) for x in pair]
    menu=tuple(range(d))
    start=2 if t==4 else 3
    v=reveal(obs[0],start)
    assert v==reveal(obs[1],start)
    hypotheses=list(possible(v,d)) if start==2 else compressed(v,d)
    assert A in hypotheses and B in hypotheses
    scores={}
    for rows in hypotheses:
        levels=graph(rows)
        scores[rows]=forward(levels,p['message'])
        del levels
        gc.collect()
    trace=[]
    for side,history in enumerate(obs):
        current=hypotheses[:]
        path=[]
        for r in range(start,t+1):
            if r>start:
                seen=reveal(history,r)
                current=[w for w in current if view_of(w,r)==seen]
            assert current
            active=[scores[w] for w in current]
            vote=actions(active,menu,p["head"])
            path.append([r,len(current),[x+1 for x in vote]])
            if vote:break
        assert len(path)==t-start+1 and len(current)==1 and current[0]==pair[side] and vote
        trace.append(path)
    # Independent check after both predictions are complete.
    costs=[reference(w)[0] for w in pair]
    winners=[[j+1 for j,c in enumerate(row) if c==min(row)] for row in costs]
    assert not set(winners[0])&set(winners[1])
    assert all(y[-1][2]==x for x,y in zip(winners,trace))
    assert all([-value for value,_ in scores[w]]==c for w,c in zip(pair,costs))
    assert reveal(obs[0],t-1)==reveal(obs[1],t-1)
    views=[reveal(h,t) for h in obs]
    cols=next(k for k in views[0] if views[0][k]!=views[1][k])
    stats=[signed(h,cols) for h in obs]
    print("Order",t,"questions",d,"patterns",len(A),"reports",len(obs[0]),"revealed from",start)
    print(" First differing product",*[i+1 for i in cols],"observed",*stats)
    for i in range(2):
        print(" Side",i,"costs",*costs[i],"path",trace[i])
    return dict(order=t,d=d,k=len(A),n=len(obs[0]),rows=pair,costs=costs,winners=winners,
                trace=trace,cols=[i+1 for i in cols],counts=stats)

if __name__=='__main__':
    params=json.loads(Path(sys.argv[1]).read_text())
    data=[run(t,pair,params) for t,pair in instances()]
    Path(sys.argv[2]).write_text(json.dumps(data,separators=(',',':'))+'\n')
