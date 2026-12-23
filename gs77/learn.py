"""Fit solely from an archive and a measurement objective. No diagnostic answer key."""
from functools import lru_cache
import numpy as np

def matrix(history):
    x=np.array([[1 if c=="1" else -1 for c in word] for word in history],dtype=np.int16)
    assert all(set(w)<=set("01") for w in history)
    return x

def clusters(history,seed,units=None,starts=64):
    """Winner-take-all binary autoencoder. Prototypes are tied input/output weights."""
    X=matrix(history)
    n,d=X.shape
    if units is None:
        assert n%(d+1)==0
        units=n//(d+1)
    rng=np.random.default_rng(seed)
    best=n*d+1
    for t in range(1,starts+1):
        # Initialise with observations. Spread the units over the archive.
        ids=[int(rng.integers(n))]
        dist=np.full(n,d+1)
        for _ in range(1,units):
            dist=np.minimum(dist,(d-X@X[ids[-1]])//2)
            p=dist.astype(float)**2
            ids.append(int(rng.choice(n,p=p/p.sum())))
        W=X[ids].copy()
        for epoch in range(20):
            winner=np.argmax(X@W.T,axis=1)
            sums=np.zeros_like(W)
            np.add.at(sums,winner,X)
            updated=np.where(sums==0,W,np.sign(sums))
            if np.array_equal(updated,W):break
            W=updated
        owner=np.argmax(X@W.T,axis=1)
        error=np.sum(X!=W[owner],axis=1)
        total=int(error.sum())
        if total<best:
            best=total
            answer=(W.copy(),owner.copy(),total,int(error.max()),t)
        # Distinct observations imply at most one exact fit per unit.
        if best==n-units:break
    return answer

def decode(W):
    return ["".join("1" if t>0 else "0" for t in row) for row in W]

def children_of(history,owner):
    """Build unlabelled practice histories grouped by the paid transcript."""
    d=len(history[0])
    levels=[[] for _ in range(d)]
    groups=[1<<int(x) for x in owner]
    words=[int(x[::-1],2) for x in history]
    full=1<<d
    for used in range(full-1):
        rows={}
        for w,unit in zip(words,groups):
            v=w&used
            if v not in rows:rows[v]=[0,0]
            rows[v][0]|=unit
            rows[v][1]+=1
        for v,(poss,n) in rows.items():
            if poss&(poss-1):
                levels[used.bit_count()].append((used,v,n))
    return levels

def arrays(history,owner):
    d=len(history[0])
    levels=children_of(history,owner)
    rows=[t for level in levels for t in level]
    n=len(rows)
    lookup={(u,v):i for i,(u,v,m) in enumerate(rows)}
    inp=np.zeros((n,2*d),np.float32)
    legal=np.ones((n,d),bool)
    child=np.full((n,d,2),n,np.int32)
    for i,(used,v,m) in enumerate(rows):
        for j in range(d):
            h=1<<j
            if used&h:
                inp[i,j+d*int(bool(v&h))]=1
                legal[i,j]=False
            else:
                child[i,j,0]=lookup.get((used|h,v),n)
                child[i,j,1]=lookup.get((used|h,v|h),n)
    ix=np.cumsum([0]+list(map(len,levels)))
    parts=[slice(start,end) for start,end in zip(ix[:-1],ix[1:]) if end>start]
    counts=np.array([m for u,v,m in rows],np.float32)
    return rows,inp,legal,child,counts,parts

def softmax(z):
    y=np.exp(z-z.max(axis=1,keepdims=True))
    return y/y.sum(axis=1,keepdims=True)

def fit(history,owner,seed,width=48,epochs=200,verbose=False,greedy=None):
    rows,x,legal,child,mass,parts=arrays(history,owner)
    size,d=legal.shape
    rng=np.random.default_rng(seed)
    U=rng.normal(0,0.45,(2*d,width)).astype('f')
    c=rng.normal(0,.1,(width,)).astype('f')
    V=rng.normal(0,.15,(width,d)).astype('f')
    b=np.zeros(d,'f')
    params=[U,c,V,b]
    first=[np.zeros_like(a) for a in params]
    second=[np.zeros_like(a) for a in params]
    weights=np.zeros((size,1),'f')
    for sl in parts:
        weights[sl,0]=1/((sl.stop-sl.start)**.65)
    weights/=weights.sum()
    costs=np.zeros(size+1,'f')
    q=np.zeros(legal.shape,'f')
    no,yes=child[:,:,0],child[:,:,1]
    for t in range(epochs):
        h=np.tanh(x@U+c)
        logits=h@V+b
        logits[~legal]=-1e4
        policy=softmax(logits)
        if greedy is not None and t>=greedy:
            roll=(logits==logits.max(axis=1,keepdims=True)).astype('f')
            roll/=roll.sum(axis=1,keepdims=True)
        else:
            roll=policy
        # Replay the present policy for every possible next choice.
        # Terminal histories incur no further requests. No minimisation here.
        for sl in reversed(parts):
            q[sl]=costs[no[sl]]+costs[yes[sl]]
            costs[sl]=mass[sl]+np.sum(q[sl]*roll[sl],axis=1)
        penalty=q/mass[:,None]
        penalty[~legal]=1e4
        temp=max(.016,.18*(1-t/(.80*epochs)))
        target=softmax(-penalty/temp)
        delta=(policy-target)*weights
        dh=(delta@V.T)*(1-h*h)
        gradients=(x.T@dh,dh.sum(axis=0),h.T@delta,delta.sum(axis=0))
        if verbose and (t%25==0 or t==epochs-1):
            print(t,float(costs[0]),policy[0].round(3),(q[0]+mass[0]).round(2))
        rate=.035 if t<.78*epochs else .012
        for a,f,v,g in zip(params,first,second,gradients):
            f*=.9
            f+=.1*g
            v*=.999
            v+=.001*g*g
            a-=rate*(f/(1-.9**(t+1)))/(np.sqrt(v/(1-.999**(t+1)))+1.e-8)
    return params

def act(params,prefix):
    U,c,V,b=params
    x=np.array([float(a==s) for s in "01" for a in prefix],np.float32)
    scores=np.tanh(x@U+c)@V+b
    return scores

def run(policy,history,owner):
    """Total reports across the archive when each question is tried first."""
    d=len(history[0])
    traces={}
    def choice(prefix):
        if prefix not in traces:
            scores=sum(act(m,prefix) for m in policy)
            traces[prefix]=max((i for i,x in enumerate(prefix) if x=="."),key=scores.__getitem__)
        return traces[prefix]
    @lru_cache(None)
    def play(prefix,ids,first=-1):
        if len({owner[i] for i in ids})==1:return 0
        j=choice(prefix) if first==-1 else first
        n=len(ids)
        for v in "01":
            subset=tuple(i for i in ids if history[i][j]==v)
            if subset:
                n+=play(prefix[:j]+v+prefix[j+1:],subset)
        return n
    cost=[play("."*d,tuple(range(len(history))),j) for j in range(d)]
    return choice("."*d),cost,traces
