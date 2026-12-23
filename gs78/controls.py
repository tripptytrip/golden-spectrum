"""After freezing. Examine every surviving first-layer rule and every surviving head."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import os,csv,json,sys
from audit import read,signature
from model import graph,forward,actions
from reader import menus
from train import fit_head,fit_message

def evaluate(arg):
    name,rows,worlds,mode,start,expected,models=arg
    rows=tuple(rows)
    alternatives=[tuple(w) for w in worlds]
    by=[alternatives]
    while len(by[-1])>1:
        r=start+len(by)
        assert r<=4
        v=signature(rows,r)
        by.append([w for w in by[-1] if signature(w,r)==v])
    graphs={w:graph(w,mode) for w in alternatives}
    answer=[]
    saved={}
    for u,h in models:
        if u not in saved:saved[u]={w:forward(g,u) for w,g in graphs.items()}
        v=saved[u]
        res=Counter()
        for menu,(need,good) in zip(menus(len(rows[0])),expected):
            for q,H in enumerate(by,start):
                choices=actions([v[w] for w in H],menu,h)
                if choices:break
            if not choices:res['no answer']+=1
            elif q<need:res['early']+=1
            elif q>need:res['late']+=1
            elif list(choices)!=good:res['same order wrong set']+=1
            else:res['exact']+=1
        answer.append(res)
    return answer

def main(folder,out):
    data=read(folder/'training.json')
    params=read(folder/'weights.json')
    w,h=params['message'],params['head']
    W=fit_message(data)[0].tolist()
    H=fit_head(data,w)[0].tolist()
    assert [x for x in W if sum(map(abs,x))<=sum(map(abs,w))]==[w]
    assert [x for x in H if sum(map(abs,x))<=sum(map(abs,h))]==[h]
    print("Surviving message rules",len(W),"heads with selected message",len(H))
    cases=0
    multi=0
    for group in data:
        for menu in menus(len(group[0]["rank"])):
            cases+=1
            if not any(all(row["rank"][i]==min(row["rank"][j] for j in menu) for row in group) for i in menu):multi+=1
    print("Training menus",cases,"requiring more than pairs",multi)
    print("Last training view reducing the message set",fit_message(data)[1][-1][0])
    # Perturb only one fitted layer at a time.
    models=[(tuple(u),h) for u in W]+[(tuple(w),head) for head in H if head!=h]
    models+=[(tuple(w[:-2]+[0,0]),h),(tuple(w),h[:6]+[1,0])]
    names=['message'+str(i+1) for i in range(len(W))]+['head'+str(i+1) for i,head in enumerate(H) if head!=h]+['no recursion','positive pool sign']
    keys=read(folder/"key.json")
    bench=read(folder/"benchmark.json")
    expected=read(folder/"predictions.json")
    assert all(v["match"]=='1' for v in csv.DictReader((folder/"decisions.csv").open()))
    items=[(n,keys[n.rsplit("-",1)[0]],b["tables"],int(n[-1]),1 if n.startswith("singles") else 2,
             expected[n]['predictions'],models) for n,b in bench.items()]
    counts=[Counter() for _ in models]
    with ProcessPoolExecutor(int(os.environ.get('GS78_JOBS','3'))) as pool:
        for result in pool.map(evaluate,items):
            for counter,c in zip(counts,result):counter.update(c)
    fields=['exact','early','late','same order wrong set','no answer']
    with (out/'controls.csv').open('w') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['control','message','head','selected']+fields)
        for label,m,cnt in zip(names,models,counts):
            selected=list(m[0])==w and m[1]==h
            wr.writerow([label,*[' '.join(map(str,p)) for p in m],int(selected),*[cnt[x] for x in fields]])
            print(label,'selected' if selected else 'alternate',*[cnt[x] for x in fields])
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
