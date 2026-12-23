"""Standard-library inference on the exported weights. Build the offline replay."""
import csv,json,sys
from math import tanh
from pathlib import Path
from core import Bank,Follow,COOLER,PLANE,members,successor,damage,damaged,banks,followup

def score(x,net):
    z=[min(4,max(-4,(a-b)/s)) for a,b,s in zip(x,net["center"],net["scale"])]
    h=net["b"].copy()
    for f,row in zip(z,net["W"]):
        for j,t in enumerate(row):
            h[j]+=t*f
    return sum(tanh(v)*w for v,w in zip(h,net["w"]))

def replay(table,models):
    table=tuple(table)
    bank=Bank(table)
    extended=Follow(bank)
    memo={}
    total=0
    paths={}
    for i,word in enumerate(table):
        for flip,gap in damage(bank.n):
            obs=damaged(word,flip,gap)
            s=bank.root
            path=[]
            while (s[1]|s[2]).bit_count()>1:
                if s not in memo:
                    X=extended.inputs(s)
                    scores=[round(sum(score(x,n) for n in models)/len(models),8) for x in X]
                    memo[s]=list(members(s[0]))[scores.index(max(scores))]
                j=memo[s]
                option="01?".index(obs[j])
                s=successor(s,j,bank.tests[j])[option]
                path.append([j,obs[j],s[1],s[2]])
            assert s[1]|s[2]==1<<i
            paths[obs]=path
            total+=len(path)
    return total,paths

def csvrows(file):
    with file.open() as f:return list(csv.DictReader(f))

def build(data):
    nets=json.loads((data/"extended.json").read_text())["follow"]
    fresh=followup()
    assert json.loads((data/"fresh.json").read_text())=={k:list(v) for k,v in fresh.items()}
    train,test=banks()
    assert json.loads((data/"panels.json").read_text())==json.loads(json.dumps(dict(training=train,evaluation=test)))
    total,paths=replay(COOLER,nets)
    assert total==484 and len(paths)==129
    total2,paths2=replay(PLANE,nets)
    assert total2==11548 and len(paths2)==1884
    records=csvrows(data/"fresh-scores.csv")
    labels=["fixed","information","split","wide","pairs","follow","oracle"]
    costs={}
    for panel,rows in fresh.items():
        N=111*len(rows)
        selection={r["method"]:r for r in records if r["bank"]==panel}
        assert all(int(r["records"])==N and int(r["errors"])==0 for r in selection.values())
        costs[panel]=[N]+[int(selection[key]["cost"]) for key in labels]
    for panel in ("fresh01","fresh48"):
        t,examples=replay(fresh[panel],nets)
        assert t==costs[panel][6]
    print("Pure Python inference matches the cooler, plane, fresh01 and fresh48 totals.")
    print("Cooler, plane",total,total2)
    return dict(costs=costs,paths=paths,clash=csvrows(data/"contrast.csv"))

if __name__=="__main__":
    values=build(Path(sys.argv[1]))
    template=Path("viewer.in").read_text()
    Path(sys.argv[2]).write_text(template.replace("__DATA__",json.dumps(values,separators=(",",":"))))
