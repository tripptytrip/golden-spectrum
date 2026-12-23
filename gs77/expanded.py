"""Post hoc extension to all 238 unequal-cost ties in the GS76 supplement."""
import sys,json,csv
from pathlib import Path
from collections import Counter
from itertools import combinations
from previous import banks,followup,fingerprint,synthetic
from score import oldties,read,panel,predictor,score,models
from reference import reference,examples
from evidence import frozen

def prepare(out):
    train,base=banks()
    reserved={fingerprint(t) for t in (train|base|followup()).values()}
    tables=synthetic(reserved,769191,48,"supplement")
    answers={}
    obs={}
    for name,rows in tables.items():
        for gap in range(10):
            key={"table":rows,"drop":gap,"tie":None}
            ties=oldties(key)
            if not ties:continue
            words=panel(key)
            c,_=reference(words)
            if not any(c[i]!=c[j] for i,j in ties):continue
            tag=name+"_"+str(gap+1)
            answers[tag]=key
            obs[tag]=sorted(examples(words))
    print("Selected archives",len(obs))
    for label,d in (("extra-key",answers),("extra-history",obs)):
        (out/(label+".json")).write_text(json.dumps(d,separators=(",",":"))+"\n")

def verify(folder,out):
    keys=read(folder/"extra-key.json")
    obs=read(folder/"extra-history.json")
    subset={r['name'].rsplit('_',2)[0]:r for r in models(folder) if r['name'].startswith('supplement')}
    runs=frozen(folder/'extra.jsonl.gz')
    assert list(keys)==list(obs)==[r['name'] for r in runs]
    counter=Counter()
    panels=set()
    failed=set()
    with (out/'pairs.csv').open("w") as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['archive','left','right','left_cost','right_cost','lower','prefers','correct_pair','actual_first','optimal_first','actual_total','optimal_total'])
        for rec in runs:
            name=rec['name']
            if name in subset:
                assert rec['weights']==subset[name]['weights']
                counter['repeated']+=1
            key=keys[name]
            costs,greedy=reference(panel(key))
            row=score(rec,obs[name],key,(costs,greedy))
            counter['first']+=row['first_optimal']
            counter['total']+=int(row['excess']==0)
            scores=predictor(rec['weights'])[1]("."*9)
            for i,j in oldties(key):
                if costs[i]==costs[j]:continue
                panels.add(name.split("_")[0])
                better=i if costs[i]<costs[j] else j
                preferred=i if scores[i]>scores[j] else j if scores[i]<scores[j] else -1
                success=int(better==preferred)
                if not success:failed.add(name.split("_")[0])
                category="unique best" if costs[better]==min(costs) and costs.count(min(costs))==1 else ("among best" if costs[better]==min(costs) else "neither best")
                counter[category,success]+=1
                counter['pairs']+=1
                counter['correct']+=success
                counter['score ties']+=int(preferred<0)
                counter['left']+=int(i==better)
                wr.writerow((name,i+1,j+1,costs[i],costs[j],better+1,preferred+1,success,rec['first'],row['first_optimal'],row['actual'],row['best_total']))
    assert counter['pairs']==238 and len(panels)==103 and counter['repeated']==11
    print("Panels",len(panels),"all pairs right",len(panels-failed),"archives",len(obs),"repeated fits",counter["repeated"])
    print("Correct pair",counter['correct'],"of",counter['pairs'],"network ties",counter['score ties'],"always left",counter['left'])
    for cat in ["unique best","among best","neither best"]:
        print(cat,"correct",counter[cat,1],"wrong",counter[cat,0])
    print("Optimal opening",counter['first'],"entire cost optimal",counter['total'],"of",len(obs))
if __name__=="__main__":
    if len(sys.argv)==2:prepare(Path(sys.argv[1]))
    else:verify(*map(Path,sys.argv[1:]))
