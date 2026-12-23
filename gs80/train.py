"""Fit on measured archives. Labels come from exact search over possible histories."""
from itertools import combinations,product
from functools import lru_cache
from collections import Counter
from random import Random
from pathlib import Path
import sys,json
from panels import draw,systems,low,server
from network import features,gate,state,dot

def specimen(spec):
    d=2*spec['t']
    items=list(combinations(range(1,d+1),3))
    answers=list(combinations(range(1,d+1),spec['t']))
    view=None
    rows=[]
    for name,(a,b) in systems(spec):
        u,v=[server(side,d) for side in (a,b)]
        if view is None:view=low(u,d,len(a))
        assert view==low(u,d,len(a))==low(v,d,len(b))
        bits=[]
        for g in items:
            assert u(g)==v(g)
            bits.append(int(u(g)>0))
        useful=[j for j,group in enumerate(answers) if u(group)!=v(group)]
        assert useful
        rows.append([bits,useful])
    return dict(view=view,rows=rows)

def teacher(record):
    d=record['view']['d']
    items=list(combinations(range(1,d+1),3))
    answers=list(combinations(range(1,d+1),d//2))
    rows=record['rows']
    initial=frozenset(range(len(rows)))
    yes={g:frozenset(i for i,(bits,_) in enumerate(rows) if bits[j]) for j,g in enumerate(items)}
    useful=[set(answers[j] for j in group) for _,group in rows]
    @lru_cache(None)
    def best(h,whole):
        common=set.intersection(*(useful[i] for i in h))
        if common and (not whole or all(useful[i]==common for i in h)):
            return 0,set(),common
        values={}
        for g,positive in yes.items():
            a,b=h&positive,h-positive
            if a and b:values[g]=1+max(best(a,whole)[0],best(b,whole)[0])
        cost=min(values.values(),default=1000)
        return cost,{g for g,c in values.items() if c==cost},None
    return initial,yes,best

def generate():
    rng=Random(800311)
    for t in (4,5):
        for r in [0,*range(2,t)]:
            for _ in range(8):
                yield specimen(draw(rng,t,r,'ordinary' if not r else 'fork'))

def fit_gate(examples):
    labels={}
    for rec in examples:
        f=features(rec['view'])
        h,yes,best=teacher(rec)
        for whole in (False,True):
            _,good,_=best(h,whole)
            for g,x in f['items'].items():
                assert labels.setdefault(x,g in good)==(g in good)
        best.cache_clear()
    pos={x for x,label in labels.items() if label}
    neg=labels.keys()-pos
    valid=[]
    for w in product(range(-3,4),repeat=3):
        if all(dot(w,x)<=0 for x in pos):
            veto={x for x in neg if dot(w,x)>0}
            if veto:valid.append((w,veto))
    fits=[(w,) for w,v in valid if v==neg]
    if not fits:fits=[(u,v) for (u,a),(v,b) in combinations(valid,2) if a|b==neg]
    def mass(net):return sum(abs(x) for v in net for x in v)
    result=min(fits,key=lambda net:(mass(net),net))
    print('Gate labels',sorted((x[1:],int(v)) for x,v in labels.items()))
    print('Smallest width',len(result),'fits',len(fits),'minimum L1 ties',sum(mass(net)==mass(result) for net in fits))
    print('Gate weights',result)
    return result

def examples_for_heads(records,filters):
    asks=set()
    keep=set()
    stats=Counter()
    for rec in records:
        f=features(rec['view'])
        initial,yes,best=teacher(rec)
        eligible={g for g,x in f['items'].items() if gate(x,filters)}
        # Retain empty histories, every first question and pairs of eligible observations.
        steps=[()]+[(g,) for g in yes]+list(combinations(sorted(eligible),2))
        for prefix in steps:
            groups={initial}
            for g in prefix:
                groups={sub for h in groups for sub in [h&yes[g],h-yes[g]] if sub}
            for h in groups:
                seen={g:int(h<=yes[g]) for g in prefix}
                for whole in (False,True):
                    cost,actions,choices=best(h,whole)
                    assert cost<=2 and actions<=eligible
                    stats[whole,cost]+=1
                    x=state(f,eligible,seen,whole)
                    for g in eligible-seen.keys():
                        asks.add((tuple(sorted(set(x[j] for j in g))),g in actions))
                    if cost==0:
                        ready=set().union(*choices)
                        assert {tuple(sorted(g)) for g in product(*[[j for j in e if j in ready] for e in f['edges']])}==choices
                        for j,v in x.items():keep.add(((v,),j in ready))
        best.cache_clear()
    print('Training histories by goal and remaining cost',sorted(stats.items()))
    return asks,keep

def candidates(n,mass):
    if n==0:
        if not mass:yield ()
        return
    for x in range(-min(4,mass),min(4,mass)+1):
        for v in candidates(n-1,mass-abs(x)):yield (x,)+v

def fit(name,examples):
    forbidden={x for bag,y in examples if not y for x in bag}
    need={tuple(x for x in bag if x not in forbidden) for bag,y in examples if y}
    assert () not in need
    print(name,'distinct labelled bags',len(examples),'vetoed inputs',len(forbidden),'positive constraints',len(need))
    for k in range(1,29):
        fits=[w for w in candidates(7,k) if all(dot(w,x)<=0 for x in forbidden)
              and all(any(dot(w,x)>0 for x in bag) for bag in need)]
        if fits:
            print(name,'L1',k,'ties',len(fits),'selected',fits[0])
            return fits[0]
    raise ValueError('No fit')

if __name__=='__main__':
    out=Path(sys.argv[1])
    records=list(generate())
    print('Training views',len(records),'paired tasks',sum(len(r['rows']) for r in records))
    filters=fit_gate(records)
    asks,keeps=examples_for_heads(records,filters)
    weights=dict(gate=filters,ask=fit('Ask',asks),keep=fit('Keep',keeps))
    for name,data in [('training',records),('weights',weights)]:
        (out/(name+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
