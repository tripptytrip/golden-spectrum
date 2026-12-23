"""Inference from a triangular array of signed low counts and the bits requested.
No tables, candidate systems, hidden roles or high-order labels enter this module."""
from itertools import combinations

def dot(w,x):
    return sum(a*b for a,b in zip(w,x,strict=True))

def features(view):
    d,n=view['d'],view['n']
    assert n%(d+1)==0
    K=n//(d+1)
    cols=range(1,d+1)
    m={}
    for (i,j),raw in zip(combinations(range(d+1),2),view['values'],strict=True):
        divisor=d-3 if i else d-1
        assert raw%divisor==0
        m[i,j]=raw//divisor
    edges=[(i,j) for (i,j),x in m.items() if i and x]
    if sorted(j for pair in edges for j in pair)!=list(cols):
        raise ValueError('The pair graph must be a perfect matching')
    mate={a:b for e in edges for a,b in (e,e[::-1])}
    if not all(3*abs(z) in (0,K,3*K) for z in m.values()):
        raise ValueError('Unrecognised marginal scale')
    mag={e:3*abs(v)//K for e,v in m.items()}
    node={j:mag[0,j] for j in cols}
    items={}
    for g in combinations(cols,3):
        items[g]=(1,sum(node[j] for j in g),sum(mag[e] for e in combinations(g,2)))
    return dict(edges=edges,mate=mate,items=items,node=node,m=m)

def gate(x,filters):
    return max(dot(w,x) for w in filters)<=0

def polarity(f,g):
    # Sign relative to the orientation of the observed single and pair.
    m=f['m']
    return sum(m[0,a]*m[b,c] for b,c in combinations(g,2) for a in g if a!=b and a!=c)>0

def state(f,allowed,seen,whole):
    flags={j:[0,0] for j in f['node']}
    for g,bit in seen.items():
        if g in allowed:
            agree=int(bit==polarity(f,g))
            for j in g:flags[j][agree]=1
    return {j:(1,x,*flags[j],*flags[f['mate'][j]],int(whole)) for j,x in f['node'].items()}

def decide(f,weights,seen,whole):
    allowed={g for g,x in f['items'].items() if gate(x,weights['gate'])}
    x=state(f,allowed,seen,whole)
    ask={j:dot(weights['ask'],v)>0 for j,v in x.items()}
    actions=sorted(g for g in allowed-seen.keys() if any(ask[j] for j in g))
    if actions:return actions,None
    ok={j for j,v in x.items() if dot(weights['keep'],v)>0}
    blocks=[[j for j in edge if j in ok] for edge in f['edges']]
    if not all(blocks):raise ValueError('No complete choice')
    return [],blocks

def run(view,weights,read,whole=False,prior=(),budget=2):
    f=features(view)
    seen={tuple(g):b for g,b in prior}
    trace=[]
    while True:
        actions,blocks=decide(f,weights,seen,whole)
        if not actions:
            return dict(trace=trace,blocks=blocks,pick=sorted(g[0] for g in blocks))
        if len(trace)>=budget:raise ValueError('Measurement budget exhausted')
        g=actions[0]
        bit=read(g)
        trace.append([list(g),bit,len(actions)])
        seen[g]=bit
