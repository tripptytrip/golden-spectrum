"""Fit discrete weights to labels for optimal openings. No oracle costs in the training loss."""
import json,sys
from pathlib import Path
from itertools import product,combinations
from random import Random
import numpy as np
from model import graph,forward,inputs
from panels import possible,key,view_of,random_table
from reference import reference

def train_groups():
    rng=Random(78023)
    reserved=set()
    for d,k,count in [(6,3,3),(6,4,6),(7,5,30),(7,6,45),(8,5,30),(8,6,100)]:
        n=0
        for _ in range(20000):
            rows=random_table(rng,d,k)
            group=sorted(possible(view_of(rows,2),d))
            if any(key(x) in reserved for x in group):continue
            reserved.update(key(x) for x in group)
            yield group
            n+=1
            if n==count:break
        assert n==count

def rank_labels(table):
    costs=reference(table)[0]
    return [sorted(set(costs)).index(c) for c in costs]

def evaluate(tables,W):
    for start in range(0,len(W),256):
        batch=W[start:start+256]
        vals=np.zeros((1,len(batch)),np.int32)
        for level in tables:
            if not len(level):continue
            n,r,_=level.shape
            edges=level.reshape(-1,8)
            side=edges[:,:6]@batch[:,:6].T
            a,b=vals[edges[:,6]],vals[edges[:,7]]
            side+=batch[:,6]*(a+b)+batch[:,7]*np.abs(a-b)
            vals=np.vstack([np.zeros((1,len(batch)),np.int32),side.reshape(n,r,-1).max(axis=1)])
        yield side.T

def fit_message(dataset):
    W=np.asarray(list(product((-1,0,1),repeat=8)),dtype=np.int32)
    history=[]
    for g,group in enumerate(dataset):
        for item in group:
            rows=item["rows"]
            ranks=item["rank"]
            levels=[np.asarray(x,np.int32) for x in graph(rows)]
            z=np.vstack(list(evaluate(levels,W)))
            # Rank equalities are also demonstrations. The best rank is zero.
            rank=np.asarray(ranks)
            wanted=np.sign(rank[None,:]-rank[:,None])
            keep=(np.sign(z[:,:,None]-z[:,None,:])==wanted).all(axis=(1,2))
            if not keep.all():
                W=W[keep]
                history.append([g+1,len(W)])
            assert len(W)
            if len(W)==1:return W,history
    return W,history

def head_cases(group,w):
    d=len(group[0]["rows"][0])
    scores=[forward(graph(item["rows"]),w) for item in group]
    for menu in list(combinations(range(d),2))+[tuple(range(d))]:
        for i in menu:
            pool=[inputs(s,i,j) for s in scores for j in menu if i!=j]
            target=all(item['rank'][i]==min(item['rank'][j] for j in menu) for item in group)
            yield pool,target

def fit_head(dataset,w):
    W=np.array([(*a,b,c) for a in product((-1,0,1),repeat=6) for b in (-1,1) for c in (-1,0,1)],np.int32)
    history=[]
    for g,group in enumerate(dataset):
        for pool,target in head_cases(group,w):
            x=np.array(pool,np.int32)
            y=(x@W[:,:6].T).max(axis=0)*W[:,6]+W[:,7]
            keep=(y>=0)==target
            if not keep.all():
                W=W[keep]
                history.append([g+1,len(W)])
            assert len(W)
            if len(W)==1:return W,history
    return W,history

def choose(W):
    return min(W.tolist(),key=lambda x:(sum(abs(a) for a in x),x))

def main(out):
    data=[[dict(rows=list(rows),rank=rank_labels(rows)) for rows in group] for group in train_groups()]
    raw=json.dumps(data,separators=(',',':'))+'\n'
    (out/'training.json').write_text(raw)
    print("Training observations",len(data),"pair views,",sum(map(len,data)),"possible tables")
    W,m=fit_message(data)
    w=choose(W)
    print("Message survivors",m,"chosen",w)
    U,u=fit_head(data,w)
    h=choose(U)
    print("Head survivors",u,"chosen",h)
    print("All compatible message weights",W.tolist()[:10])
    print("Head examples",U.tolist()[:12])
    (out/'weights.json').write_text(json.dumps(dict(message=w,head=h),separators=(',',':'))+'\n')
    print("Fits saved")
if __name__=='__main__':main(Path(sys.argv[1]))
