"""Aggregate and replay the GS31 cooler report data. No model fitting."""
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
import csv,sys
from core import Bank,COOLER,damage,damaged
from evaluate import Reader,records,fixed_order,csvout,load

def aggregate(path,out):
    with path.open() as f:
        summaries=Counter((r["model"],r["phase"],int(r["held_bar"]),int(r["cooler"]),r["measured"])
                          for r in csv.DictReader(f))
    assert sum(summaries.values())==4410
    csvout(out,[dict(design=d,phase=p,bar=b,cooler=c,measured=m,count=n)
                for (d,p,b,c,m),n in sorted(summaries.items())])

def replay(source,out,models,extended=False):
    bank=Bank(COOLER)
    _,order=fixed_order(bank,records(COOLER))
    bank.solve()
    reader=Reader(bank,models,order)
    @lru_cache(None)
    def run(alg,word):
        v,trace=reader.run(alg,word.__getitem__)
        return v,len(trace)
    data=defaultdict(Counter)
    with source.open() as f:
        for record in csv.DictReader(f):
            bit=record["measured"]
            copies=int(record["count"])
            label=(3,20,100).index(int(record["cooler"]))
            for alg in (["follow"] if extended else ["fixed","information","split","pairs","oracle"]):
                base=(record["design"],record["phase"],alg)
                passes=True
                for f,g in damage(6):
                    v,n=run(alg,damaged(bit,f,g))
                    passes &= (v==label)
                    for kind in (["clean","all"] if f==g==-1 else ["all"]):
                        a=data[base+(kind,)]
                        a["cases"]+=copies
                        a["cost"]+=copies*n
                        a["max"]=max(a["max"],n)
                        a["correct" if v==label else ("reject" if v==-1 else "wrong")]+=copies
                data[base+("all",)]["pass"]+=copies*int(passes)
    results=[]
    for (design,phase,alg,kind),a in sorted(data.items()):
        assert a["cases"]==(1449 if phase=="stable" else 756)*(43 if kind=="all" else 1)
        v=dict(design=design,phase=phase,method=alg,damage=kind,records=a["cases"],correct=a["correct"],
               wrong=a["wrong"],reject=a["reject"],cost=a["cost"],mean=round(a["cost"]/a["cases"],6),
               worst=a["max"],passed_cycles=a["pass"] if kind=="all" else a["correct"])
        results.append(v)
        if alg=="pairs" or extended:print(*v.values())
    csvout(out/("rig-extended.csv" if extended else "rig-scores.csv"),results)
    bank.clear()

if __name__=="__main__":
    if sys.argv[1]=="--aggregate":
        aggregate(Path(sys.argv[2]),Path(sys.argv[3]))
    else:
        replay(Path(sys.argv[1]),Path(sys.argv[2]),load(Path(sys.argv[3])))
