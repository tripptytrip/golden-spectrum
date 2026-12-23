"""Exact supervised training with bag labels, by finite search on integer weights."""
from collections import Counter
from itertools import combinations,product
from random import Random
from pathlib import Path
import json,sys
from panels import sample,sweep,columns,signed,low
from select_group import activation

def training():
    rng=Random(790301)
    for t in (3,4):
        for u in range(96):
            c=u%(1<<(t-2))
            d,rows,_=sample(rng,t,c)
            A,B=[sweep(r,d) for r in rows]
            v=low(A,d)
            assert low(B,d)==v
            a,b=columns(A,d),columns(B,d)
            qs=list(combinations(range(1,d+1),t))
            groups=rng.sample(qs,min(len(qs),32))
            # A difference of the top signed counts is equivalent to inequality
            # of the two histograms, because smaller marginals agree.
            observed=[[g,int(signed(a,len(A),g)!=signed(b,len(B),g))] for g in groups]
            yield dict(view=v,labels=observed)

def fit(examples):
    # A hidden unit may not fire on any ordered edge in a successful bag.
    # Record the negative bags hit by each surviving unit as an integer bitset.
    success=set()
    failed=[]
    totals=Counter()
    for item in examples:
        v=item['view']
        d=v['d']
        k=v['n']//(d+1)
        m={(i,j):z//(d-3 if i else d-1)
            for (i,j),z in zip(combinations(range(d+1),2),v['sums'])}
        s=[k]+[m[0,j] for j in range(1,d+1)]
        for group,ok in item['labels']:
            totals[len(group),ok]+=1
            edges={(x,y,m[i,j],k) for i,j in combinations([0]+list(group),2)
                   for x,y in [(s[i],s[j]),(s[j],s[i])]}
            if ok:success.update(edges)
            else:failed.append(edges)
    print('Training panels',len(examples),'group labels',sum(totals.values()))
    for key,n in sorted(totals.items()):print('Order',key[0],'target',key[1],'examples',n)
    masks={}
    for j,edges in enumerate(failed):
        for e in edges-success:masks[e]=masks.get(e,0)|(1<<j)
    full=(1<<len(failed))-1
    assert full
    units=[]
    for w in product(range(-4,5),repeat=4):
        a,b,c,f=w
        if a>b or any(a*x+b*y+c*z+f*k>0 for x,y,z,k in success):continue
        covered=0
        for (x,y,z,k),m in masks.items():
            if a*x+b*y+c*z+f*k>0:covered|=m
        if covered:units.append((w,covered))
    print('Useful units consistent with all positives up to input exchange',len(units))
    nets=[(w,) for w,m in units if m==full]
    print('Exact one-unit fits',len(nets))
    if not nets:
        nets=[(w,v) for (w,m),(v,n) in combinations(units,2) if m|n==full]
        print('Exact two-unit fits',len(nets))
    assert nets
    def size(net):return sum(abs(a) for w in net for a in w)
    best=min(nets,key=lambda net:(size(net),net))
    print('Minimum L1',size(best),'ties',sum(size(x)==size(best) for x in nets))
    print('Weights',best)
    for e in success:assert activation(best,e[3],*e[:3])==0
    for bag in failed:assert any(activation(best,e[3],*e[:3]) for e in bag)
    return best

if __name__=='__main__':
    out=Path(sys.argv[1])
    data=list(training())
    weights=fit(data)
    for name,obj in [('training',data),('weights',weights)]:
        (out/(name+'.json')).write_text(json.dumps(obj,separators=(',',':'))+'\n')
