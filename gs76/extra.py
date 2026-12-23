"""Secondary checks on previously seen examples, including the real report replay."""
from pathlib import Path
from collections import defaultdict
import csv,sys,statistics
from core import banks, Bank
from evaluate import load, Reader, records, csvout
from rig import replay

def report(path):
    with path.open() as f:
        data=defaultdict(dict)
        for x in csv.DictReader(f):
            assert int(x["errors"])==0
            data[x["bank"]][x["method"]]=int(x["cost"])/int(x["records"])
    for key in ["fixed","information","two","split","wide","pairs","oracle"]:
        deltas=[d[key]-d["follow"] for d in data.values()]
        mean=statistics.mean(deltas)
        relative=100*mean/statistics.mean(x[key] for x in data.values())
        print(f"{key:12} {sum(v>0 for v in deltas):2} {sum(v==0 for v in deltas):2} {sum(v<0 for v in deltas):2} {relative:+.4f}%")

def exploratory(models,out):
    results=[]
    for name,table in banks()[1].items():
        if name not in ("cooler","random01","random11","plane"):continue
        b=Bank(table)
        opt=b.solve()
        rd=Reader(b,models,())
        if name in ("random01","random11"):
            s=(955,9,22,1) if name=="random01" else (511,127,0,0)
            print(name,"chosen next question",*(str(k)+"="+str(v+1) for k,v in rd.decisions(s).items()
                                              if k in ("pairs","follow","follow17","follow49","follow83")))
        for method in ["information","two","split","wide","pairs","follow17","follow49","follow83","follow"]:
            total=clean=worst=0
            for i,f,g,obs in records(table):
                val,trace=rd.run(method,obs.__getitem__)
                assert val==i
                total+=len(trace)
                worst=max(worst,len(trace))
                if f==g==-1:clean+=len(trace)
            results.append(dict(panel=name,method=method,records=len(records(table)),
                                cost=total,optimum=opt,extra=total-opt,clean=clean,worst=worst))
            if method=="follow":print(name,"follow-up total",total,"optimal",opt)
        b.clear()
    csvout(out/"revisit.csv",results)

if __name__=="__main__":
    source,out=map(Path,sys.argv[1:3])
    models=load(source/"models.json") | load(source/"extended.json")
    print("Fresh panels. Follow-up wins, ties, losses, reduction in mean reports")
    report(out/"fresh-scores.csv")
    print("Exploratory revisits after follow-up")
    exploratory(models,out)
    replay(source/"rig.csv",out,models,extended=True)
