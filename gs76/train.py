"""Supervise an anonymous question scorer using exact remaining costs."""
from pathlib import Path
from random import Random
from collections import defaultdict
import json,sys
import numpy as np
from core import Bank, Follow, banks, features, LOCAL

TEMPERATURE = 0.065
HIDDEN = 24
SEEDS = (17,49,83)
EPOCHS = 25

def examples(train,extra):
    rng=Random(762132)
    rows=[]
    for name,table in train.items():
        bank=Bank(table)
        bank.solve(True)
        more=Follow(bank)
        bins=defaultdict(list)
        for s in bank.states:
            bins[s[0].bit_count()].append(s)
        got=0
        for r,states in sorted(bins.items()):
            rng.shuffle(states)
            count=0
            for s in states[:500]:
                y=bank.labels(s)
                assert min(y)==0 and max(y)>=0
                if max(y)<1e-9:continue
                rows.append((more.inputs(s) if extra else features(bank,s),y))
                got+=1
                count+=1
                if count>=45:break
        print(name,len(bank.states),got)
        bank.clear()
    m=max(len(q[0]) for q in rows)
    x=np.zeros((len(rows),m,len(rows[0][0][0])))
    loss=np.full((len(rows),m),1e6)
    for i,(f,l) in enumerate(rows):
        x[i,:len(l)]=f
        loss[i,:len(l)]=l
    return x,loss

def softmax(x):
    e=np.exp(x-x.max(axis=1,keepdims=True))
    return e/e.sum(axis=1,keepdims=True)

def fit(x,regret,seed,width):
    mask=regret<1e5
    mean=x[mask].mean(axis=0)
    scale=x[mask].std(axis=0).clip(.08)
    x=((x-mean)/scale).clip(-4,4)
    target=softmax(-regret/TEMPERATURE)
    rng=np.random.default_rng(seed)
    d=x.shape[-1]
    W=rng.normal(0,.6/d**.5,size=(d,width))
    b=np.zeros(width)
    w=rng.normal(0,.1,size=width)
    p=[W,b,w]
    first=[np.zeros_like(v) for v in p]
    second=[np.zeros_like(v) for v in p]
    steps=0
    for epoch in range(EPOCHS):
        idx=rng.permutation(len(x))
        step=.007 if epoch<17 else .002
        for pos in range(0,len(x),128):
            batch=idx[pos:pos+128]
            size=len(batch)
            sample=x[batch].reshape(-1,d)
            hidden=np.tanh(sample@W+b)
            logits=(hidden@w).reshape(size,-1)
            logits[~mask[batch]]=-1e6
            dz=((softmax(logits)-target[batch])/size).ravel()
            dh=dz[:,None]*w*(1-hidden*hidden)
            grad=[sample.T@dh,dh.sum(axis=0),hidden.T@dz]
            steps+=1
            for a,f,v,g in zip(p,first,second,grad):
                f*=.9
                f+=.1*g
                v*=.999
                v+=.001*g*g
                a-=step*(f/(1-.9**steps))/(np.sqrt(v/(1-.999**steps))+1e-8)
    def array(a):return a.round(10).tolist()
    return {"seed":seed,"center":array(mean),"scale":array(scale),
            "W":array(W),"b":array(b),"w":array(w)}

if __name__=="__main__":
    out=Path(sys.argv[1])
    train,_=banks()
    extra="--more" in sys.argv
    x,y=examples(train,extra)
    print("Training panels",len(train),"nontrivial decisions",len(x),
          "scored options",int((y<1e5).sum()))
    print("Seeds",*SEEDS,"hidden units",("75 and 24" if extra else HIDDEN),"epochs",EPOCHS,"temperature",TEMPERATURE)
    models={}
    specs=[("wide",LOCAL,75),("follow",42,24)] if extra else [("split",LOCAL,24),("pairs",36,24)]
    for key,n,width in specs:
        models[key]=[fit(x[:,:,:n],y,seed,width) for seed in SEEDS]
        print(key,n,"features",(n+2)*width,"parameters per network")
    filename="extended.json" if extra else "models.json"
    (out/filename).write_text(json.dumps(models,separators=(",",":"))+"\n")
