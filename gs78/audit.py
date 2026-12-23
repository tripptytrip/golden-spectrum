"""Separate benchmark. Count compatible panels by column subsets, solve by explicit report masks."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import sys,json,csv,os
from reference import reference

def read(p):
    return json.loads(p.read_text())

def alternatives(rows,start):
    # Extend a lexicographically sorted list of prefixes, in a different column order.
    k,d=len(rows),len(rows[0])
    columns=[{i for i,w in enumerate(rows) if w[j]=='1'} for j in range(d)]
    order=sorted(range(d),key=lambda j:(min(len(columns[j]),k-len(columns[j])), -j))
    def valid(words):
        return all((x^y).bit_count()>=3 for x,y in combinations(words,2))
    @lru_cache(None)
    def subsets(n):
        return [sum(1<<(k-1-i) for i in p) for p in combinations(range(k),n)]
    def grow(prefixes,past):
        t=len(past)
        if t==d:
            if valid(prefixes):
                yield tuple(sorted("".join(str((p>>(d-1-order.index(j)))&1) for j in range(d)) for p in prefixes))
            return
        j=order[t]
        constraints=[len(columns[i]&columns[j]) for i in order[:t]] if start>=2 else []
        equal=sum(1<<(k-1-i) for i in range(1,k) if prefixes[i-1]==prefixes[i])
        for x in subsets(len(columns[j])):
            if (x>>1)&~x&equal:continue
            if any((x&y).bit_count()!=m for m,y in zip(constraints,past)):continue
            extended=tuple((a<<1)+((x>>(k-i-1))&1) for i,a in enumerate(prefixes))
            if t>=d-3 and len(set(extended))<k:continue
            yield from grow(extended,past+(x,))
    ans=sorted(grow((0,)*k,()))
    assert tuple(rows) in ans and len(set(ans))==len(ans)
    return ans

def signature(rows,q):
    masks=[sum(1<<i for i,s in enumerate(x) if s=="1") for x in zip(*rows)]
    # Given lower orders, the all-ones counts suffice by inclusion-exclusion.
    def both(js):
        a=-1
        for j in js:a&=masks[j]
        return a.bit_count()
    return tuple(both(js) for js in combinations(range(len(masks)),q))

def best(cost,menu):
    v=min(cost[j] for j in menu)
    return {j for j in menu if cost[j]==v}

def evaluate(item):
    name,rows,mode,start,pred=item
    d=len(rows[0])
    menus=list(combinations(range(d),2))+[tuple(range(d))]
    hypotheses=alternatives(rows,start)
    cost={h:reference(h,mode)[0] for h in hypotheses}
    current=cost[tuple(rows)]
    by_level={start:hypotheses}
    while len(hypotheses)>1:
        q=max(by_level)+1
        assert q<=4 and (not mode or d+mode>2*q)
        target=signature(rows,q)
        hypotheses=[h for h in hypotheses if signature(h,q)==target]
        by_level[q]=hypotheses
    identity=max(by_level)
    results=[]
    assert len(menus)==len(pred["predictions"])
    for menu,got in zip(menus,pred["predictions"]):
        ok0=None
        for q,H in by_level.items():
            sets=[best(cost[h],menu) for h in H]
            common=set.intersection(*sets)
            if q==start:ok0=common
            if common:break
        target=sorted(common)
        real=best(current,menu)
        assert target and set(target)<=real
        a=got[1]
        j=a[0] if a else -1
        matches=got==[q,target]
        first_sample=cost[by_level[start][0]]
        naive=min(menu,key=first_sample.__getitem__)
        low=min(menu)
        # An explicit one-column witness by swapping and (if needed) complementing the two columns.
        singles=[abs(2*sum(w[i]=="1" for w in rows)-len(rows)) for i in menu]
        witness=int(q>2 or start==1 or (len(menu)==2 and len(real)==1 and len(set(singles))==1))
        results.append([name," ".join(str(i+1) for i in menu),identity,q,got[0],
                        " ".join(str(i+1) for i in target)," ".join(str(i+1) for i in a),
                        int(matches),int(j in real),witness,int(naive in ok0),int(naive in real),int(low in real),
                        current[j]-min(current[i] for i in menu) if a else -1,len(by_level[start])])
    return results,dict(costs=current,counts=[len(H) for H in by_level.values()],
                        tables=[list(h) for h in by_level[start]],options=list(cost.values()))

FIELDS="archive menu table_order needed predicted safe accepted match optimal absolute first_safe first_real lower_real excess hypotheses".split()

def summary(out):
    with (out/"decisions.csv").open() as f:rows=list(csv.DictReader(f))
    def cohort(r):
        label=r["archive"].split("-")
        return label[0]+("-"+label[-1] if label[0]=="fresh" else "")
    def report(label,rs):
        def S(k):return sum(int(r[k]) for r in rs)
        cnt=len(rs)
        print(label,"archives",len(set(r["archive"] for r in rs)),"decisions",cnt,
              "orders",*[sum(r["needed"]==str(j) for r in rs) for j in range(1,5)],
              "matched",S('match'),"actual optimal",S("optimal"))
        print("  less than table",sum(r["needed"]<r["table_order"] for r in rs),"absolute certified",S("absolute"),
              "first hypothesis safe",S('first_safe'),"first right",S('first_real'),"low right",S("lower_real"))
        print("  premature",sum(r["predicted"]<r["needed"] for r in rs),"late",sum(r["predicted"]>r["needed"] for r in rs),
              "extra requests",S("excess"))
    report("All",rows)
    for label in dict.fromkeys(map(cohort,rows)):
        rs=[r for r in rows if cohort(r)==label]
        report(label,rs)
        allmenus=[r for r in rs if len(r["menu"].split())>2]
        print("  unrestricted orders",*[sum(r["needed"]==str(j) for r in allmenus) for j in range(1,5)])
    modes={c:[r for r in rows if cohort(r)=="fresh-"+c] for c in "015"}
    for mode in "05":
        pairs=list(zip(modes["1"],modes[mode]))
        assert all((x['menu'],x['archive'][:-1])==(y['menu'],y['archive'][:-1]) for x,y in pairs)
        def disjoint(x,y):return not set(x['safe'].split())&set(y['safe'].split())
        print("1 vs",mode,"changed order",sum(x['needed']!=y['needed'] for x,y in pairs),"disjoint safe menus",
              sum(disjoint(x,y) for x,y in pairs),"of which unrestricted",
              sum(disjoint(x,y) and len(x["menu"].split())>2 for x,y in pairs))
    print("Total number of compatible tables evaluated including repeats",sum(r["hypotheses"] and int(r["hypotheses"]) for r in rows if len(r['menu'].split())>2))
    print("Fresh baseline ambiguity",sorted(Counter(int(r["hypotheses"]) for r in modes["1"] if len(r['menu'].split())>2).items()))
    print("Cases requiring more counts",sum(int(r['needed'])> (1 if cohort(r)=='singles' else 2) for r in rows))

def main(folder,out):
    keys=read(folder/"key.json")
    pred=read(folder/"predictions.json")
    cases=[(name,keys[name.rsplit("-",1)[0]],int(name[-1]),1 if name.startswith("singles") else 2,p) for name,p in pred.items()]
    info={}
    with (out/'decisions.csv').open('w') as f,ProcessPoolExecutor(int(os.environ.get("GS78_JOBS","3"))) as p:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(FIELDS)
        for results,detail in p.map(evaluate,cases):
            info[results[0][0]]=detail
            writer.writerows(results)
    (out/'benchmark.json').write_text(json.dumps(info,separators=(',',':'))+'\n')
    summary(out)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
