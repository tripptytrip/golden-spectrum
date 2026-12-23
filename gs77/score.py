"""Frozen-policy verification, using only the Python standard library."""
import csv,gzip,json,sys
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from math import tanh
from reference import examples,reference
from previous import Bank,Follow,successor

def read(path):
    return json.loads(path.read_text())

def models(folder):
    with gzip.open(folder/"fits.jsonl.gz","rt") as f:
        for line in f:
            yield json.loads(line)

def panel(key):
    gap=key['drop']
    return [w[:gap]+w[gap+1:] for w in key["table"]]

def predictor(weights):
    # A second implementation in scalar arithmetic, independent of the trainer.
    U,c,V,b=weights
    d=len(b)
    @lru_cache(None)
    def logits(prefix):
        x=[i+d*int(s) for i,s in enumerate(prefix) if s!="."]
        h=[tanh(v+sum(U[i][k] for i in x)) for k,v in enumerate(c)]
        return tuple(a+sum(t*row[j] for t,row in zip(h,V)) for j,a in enumerate(b))
    def choice(prefix):
        return max((i for i,x in enumerate(prefix) if x=="."),key=logits(prefix).__getitem__)
    return choice,logits

def tree(choose,groups,force=None):
    """A tree of actual paths. Terminal nodes use only the fitted group labels."""
    def grow(words,prefix,root):
        node=dict(n=len(words))
        labels={groups[w] for w in words}
        if len(labels)==1:
            return dict(node,cost=0,pred=labels.pop())
        j=root if root is not None else choose(prefix)
        kids={}
        for v in "01":
            sub=[w for w in words if w[j]==v]
            if sub:kids[v]=grow(sub,prefix[:j]+v+prefix[j+1:],None)
        return dict(node,cost=len(words)+sum(c["cost"] for c in kids.values()),q=j+1,kids=kids)
    return grow(sorted(groups),"."*len(next(iter(groups))),force)

def play(t,w):
    path=[]
    while 'q' in t:
        j=t['q']
        path.append(j)
        t=t["kids"][w[j-1]]
    return t["pred"],path

def resolve(obs,rec):
    model=examples(rec["centers"])
    assert set(obs)<=set(model)
    return model,{w:model[w] for w in obs}

def oldties(key):
    b=Bank(key["table"])
    g=key["drop"]
    s=successor(b.root,g,b.tests[g])[2]
    X=Follow(b).inputs(s)
    assert len(X[0])==42
    return [(i,j) for j in range(len(X)) for i in range(j) if X[i]==X[j]]

def group(row):
    for key in ['fresh','shuffle','supplement']:
        if row['name'].startswith(key):return key
    return row['name']+'-'+row['mode']

def score(rec,obs,key,exact):
    name,mode=rec['name'],rec['mode']
    words=panel(key)
    truth=examples(words)
    assert set(obs)<=set(truth)
    if mode not in ["restored","partial"]:assert set(obs)==set(truth)
    model,seen=resolve(obs,rec)
    assert model==truth
    choose,logits=predictor(rec["weights"])
    start="."*9
    j=choose(start)
    assert j+1==rec["first"]
    learned=tree(choose,model)
    observed=tree(choose,seen)
    assert rec['training_cost']==(learned if mode=="restored" else observed)['cost']
    costs,info=exact
    low=min(costs)
    paths=[]
    for w,y in truth.items():
        guess,path=play(learned,w)
        assert guess==y and len(set(path))==len(path)
        paths.append(len(path))
    total=sum(paths)
    assert total==learned["cost"]>=costs[j]>=low
    if mode=="partial":
        # Test direct stopping on the incomplete archive, without filling any holes.
        guessed=[play(observed,w)[0] if reachable(observed,w) else None for w in truth if w not in obs]
        print("Direct partial stop",rec['seed'],"whole cost",sum(len(play(observed,w)[1]) for w in truth if reachable(observed,w)),"missing seven correct",sum(g==truth[w] for g,w in zip(guessed,[w for w in truth if w not in obs])),"empty branches",guessed.count(None))
    ties=oldties(key)
    other=[(i,k) for i,k in ties if costs[i]!=costs[k]]
    success=sum((logits(start)[i]-logits(start)[k])*(costs[i]-costs[k])<0 for i,k in other)
    pair=key["tie"]
    if pair:assert tuple(sorted(pair)) in other and low==min(costs[i] for i in pair) and costs.count(low)==1
    top=min(range(9),key=costs.__getitem__)
    prefers=int(logits(start)[top]>logits(start)[sum(pair)-top]) if pair else ""
    out=dict(name=name,mode=mode,seed=rec['seed'],patterns=len(words),seen=len(obs),
             first=j+1,original_col=1+key.get('order',list(range(9)))[j],first_optimal=int(costs[j]==low),
             best_columns=" ".join(str(i+1) for i,c in enumerate(costs) if c==low),
             best_total=low,best_after_first=costs[j],actual=total,excess=total-low,
             training_cost=rec['training_cost'],information=info,correct=len(paths),worst=max(paths),
             equal42=len(ties),unequal_cost=len(other),ordered=success,paired=prefers)
    if name=="original":
        trees=[tree(choose,model,i) for i in range(9)]
        print(mode,rec['seed'],"first",j+1,"prefers 8 over 1",prefers,"totals",*[t['cost'] for t in trees])
        if rec["seed"]==17 and mode=="greedy":
            print("Exact with forced opener",*costs,"information",info)
            for i in (0,7):
                for v,k in trees[i]['kids'].items():
                    print("Opening",i+1,v,"reports",k['n'],"additional cost",k['cost'],"next",k['q'],
                          "children",[(a,z["n"],z["cost"]) for a,z in k['kids'].items()])
            print("Path lengths",sorted(Counter(paths).items()))
    return out

def reachable(t,w):
    while "q" in t:
        t=t['kids'].get(w[t['q']-1])
        if t is None:return False
    return True

def main(folder,out):
    obs=read(folder/"history.json")
    keys=read(folder/"key.json")
    results=[]
    sets=defaultdict(list)
    cache={}
    for rec in models(folder):
        name=rec['name']
        k=keys[name]
        if 'weights' not in rec:raise ValueError("unresolved clustering on "+name)
        words=tuple(panel(k))
        if words not in cache:cache[words]=reference(words)
        row=score(rec,obs[name],k,cache[words])
        results.append(row)
        sets[group(row)].append(row)
    assert len(results)==83 and len(set((r['name'],r['mode'],r['seed']) for r in results))==83
    assert len(obs)==len(keys)==len({r['name'] for r in results})==73
    with (out/"scores.csv").open("w") as f:
        writer=csv.DictWriter(f,results[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    for label,rows in sets.items():
        print(label,len(rows),"fits")
        def S(k):return sum(r[k] or 0 for r in rows)
        print("  records",S('correct'),"first optimal",S('first_optimal'),"achieved optimum",sum(x['excess']==0 for x in rows),
              "right in designated pair",S('paired'),"of",sum(r['paired']!="" for r in rows))
        print("  questions optimal",S('best_total'),"optimal after first",S('best_after_first'),"actual",S('actual'),"information",S('information'))
        print("  vs information W/D/L",*[sum((x["actual"]>x["information"])-(x["actual"]<x["information"])==v for x in rows) for v in (-1,0,1)])
        print("  excess",sorted(Counter(x['excess'] for x in rows).items()),"42-ties",S("equal42"),"unequal costs",S('unequal_cost'),"ordered",S('ordered'))
    print("Fresh optimum multiplicities", sorted(Counter(len(r["best_columns"].split()) for r in sets["fresh"]).items()))
    for size in range(6,10):
        rows=[r for r in sets['fresh'] if r['patterns']==size]
        print("fresh",size,"patterns",len(rows),"fits",S('first_optimal'),"first",sum(r["excess"]==0 for r in rows),"exact",S("best_total"),S("actual"),S("information"))
    print("Recovered every pattern set. Verified every diagnosis under the completed model.")
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
