"""One anonymous clock on a complete folded cube. No sequence or prime names."""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from recover import graph
import sys,json


def candidates(T,j):
    assert len(j)==256 and all(0<=v<T for v in j)
    w=[6*v+5 for v in j]
    coverage=defaultdict(int)
    support={}
    m=3*T
    for i,k in combinations(range(256),2):
        offsets=set()
        for sign in (1,-1):
            value=(w[i]+sign*w[k])//2
            for h in range(-2,3):
                v=(value+h)%m
                offsets.add(min(v,(-v)%m))
        x=256*k+i
        support[x]=offsets
        flags=(1<<i)|(1<<k)
        for v in offsets:coverage[v]|=flags
    all_groups=(1<<256)-1
    keep={v for v,c in coverage.items() if c==all_groups}
    return len(keep),{x for x,s in support.items() if s&keep}


def prune(edges):
    adj=[set() for i in range(256)]
    for x in edges:
        i,j=divmod(x,256)
        adj[i].add(j)
        adj[j].add(i)
    counts=[len(edges)]
    while True:
        bad=[]
        for i in range(256):
            for j in adj[i]:
                if sum(bool((adj[k]-{i})&(adj[j]-{i})) for k in adj[i] if k!=j)<8:
                    bad.append((i,j))
        if not bad:break
        for i,j in bad:
            adj[i].discard(j)
            adj[j].discard(i)
        counts.append(sum(map(len,adj))//2)
    kept={i*256+j for i in range(256) for j in adj[i] if j<i}
    assert len(kept)>=1152
    return counts,kept


def run(src):
    result=[]
    for name in ['development','holdout']:
        batch=[]
        first=[]
        for row in (src/(name+'.txt')).read_text().splitlines():
            T,*j=map(int,row.split())
            n,edges=candidates(T,j)
            seq,kept=prune(edges)
            masks=graph(kept) if len(kept)==1152 else []
            if len(first)<2:first.append(kept)
            batch.append(dict(offsets=n,counts=seq,distinct=len(set(j)),masks=masks))
        together=first[0]&first[1]
        seq,common=prune(together)
        result.append(dict(batch=batch,two=graph(common) if len(common)==1152 else [],combined=seq))
    return result


if __name__=='__main__':
    out=run(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(out,separators=(',',':'))+'\n')
