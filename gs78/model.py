"""A recurrent max-pooling network on possible transcripts. Inference only."""
from functools import lru_cache
from itertools import combinations
from panels import sweep,possible,reveal

def graph(rows,copies=1):
    """Make the graph without any cost calculation. Node zero denotes a finished branch."""
    d=len(rows[0])
    width=d+copies if copies else 1
    # Consistent records of one group occupy a contiguous interval.
    blocks=[sweep([r],copies) for r in rows]
    words=[w for block in blocks for w in block]
    size=len(words)
    groups=[((1<<width)-1)<<(width*i) for i in range(len(rows))]
    yes=[sum((w[j]=="1")<<i for i,w in enumerate(words)) for j in range(d)]
    levels=[[] for _ in range(d+1)]
    def count(pool):
        if not pool:return 0
        if ((pool&-pool).bit_length()-1)//width==(pool.bit_length()-1)//width:return 1
        return sum(bool(pool&g) for g in groups)
    @lru_cache(None)
    def make(pool,rem):
        g=count(pool)
        if g<=1:return 0,g
        depth=rem.bit_count()
        edges=[]
        for j,mask in enumerate(yes):
            if not (rem>>j)&1:continue
            new=rem^(1<<j)
            a,b=pool&~mask,pool&mask
            left,x=make(a,new)
            right,y=make(b,new)
            # Features are symmetric in the two answer names.
            edges.append((1,pool.bit_count(),abs(a.bit_count()-b.bit_count()),x+y,abs(x-y),
                          int(x<=1)+int(y<=1),left,right))
        assert edges
        levels[depth].append(edges)
        return len(levels[depth]),g
    make((1<<size)-1,(1<<d)-1)
    make.cache_clear()
    return levels[1:]

def forward(levels,w):
    prev=[0]
    for nodes in levels:
        nxt=[0]
        for node in nodes:
            logits=[]
            for one,n,d,g,u,t,l,r in node:
                a,b=prev[l],prev[r]
                logits.append(w[0]+w[1]*n+w[2]*d+w[3]*g+w[4]*u+w[5]*t+w[6]*(a+b)+w[7]*abs(a-b))
            nxt.append(max(logits))
        prev=nxt
    assert len(nodes)==1
    return tuple(zip(logits,nodes[0]))

def inputs(scores,i,j):
    v,a=scores[i]
    u,b=scores[j]
    return (v,u,abs(v-u),a[2],b[2],a[3]-b[3])

def compare(scored,menu,w):
    # One head per allowed opening. Pool jointly over rivals and possible worlds.
    out={}
    for i in menu:
        pooled=max(sum(a*b for a,b in zip(inputs(s,i,j),w[:6]))
                   for s in scored for j in menu if j!=i)
        out[i]=w[6]*pooled+w[7]
    return out

def actions(scored,menu,w):
    return tuple(i for i,v in compare(scored,menu,w).items() if v>=0)

def read(obs,menu,params,start=2,limit=4,copies=1):
    """No hidden rows or labels. A positive decision ends the process before the next view."""
    d=len(obs[0])
    record=[]
    for order in range(start,limit+1):
        visible=reveal(obs,order,copies)
        tables=list(possible(visible,d))
        assert tables
        scores=[forward(graph(t,copies),params["message"]) for t in tables]
        valid=actions(scores,menu,params["head"])
        record.append((order,len(tables),valid))
        if valid:break
    return record
