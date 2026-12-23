"""Calibration inputs and held-back answer keys for GS77."""
from pathlib import Path
from itertools import combinations
from random import Random
import json,sys
from previous import banks,followup,fingerprint,synthetic,Bank,Follow,successor
from reference import examples,reference

def projects():
    train,base=banks()
    prior=base|followup()
    reserved={fingerprint(r) for r in (train|prior).values()}
    old=synthetic(reserved,769191,48,"supplement")
    new=synthetic(reserved,770812,12,"fresh")
    assert len(reserved)==len(train)+len(prior)+len(old)+len(new)
    focus=base["random11"]
    yield "original",focus,9,None
    for name,rows in new.items():yield name,rows,9,None
    # Select all the earlier cases whose 42-input tie masks a unique optimum.
    # These stress tests are deliberately selected with the answer key.
    for name,rows in old.items():
        b=Bank(rows)
        desc=Follow(b)
        for gap in range(10):
            state=successor(b.root,gap,b.tests[gap])[2]
            X=desc.inputs(state)
            tied=[(i,j) for i,j in combinations(range(9),2) if X[i]==X[j]]
            if not tied:continue
            cost,_=reference([r[:gap]+r[gap+1:] for r in rows])
            low=min(cost)
            for i,j in tied:
                if cost.count(low)==1 and low in (cost[i],cost[j]):
                    yield name+"_"+str(gap+1)+"_"+str(i+1)+"_"+str(j+1),rows,gap,[i,j]

def main(out):
    observed,answers={},{}
    for name,rows,gap,tie in projects():
        if name=="original":tie=[0,7]
        words=[w[:gap]+w[gap+1:] for w in rows]
        observed[name]=sorted(examples(words))
        answers[name]={"table":rows,"drop":gap,"tie":tie}
    assert len(answers)==60
    rng=Random(777138)
    key=answers["original"]
    rows=[r[:9] for r in key["table"]]
    for i in range(12):
        order=rng.sample(range(9),9)
        flips=rng.choices([0,1],k=9)
        words=["".join(str(int(w[j])^f) for j,f in zip(order,flips)) for w in rows]
        name=f"shuffle{i+1:02}"
        observed[name]=sorted(examples(words))
        answers[name]={"table":[w+t[-1] for w,t in zip(words,key["table"])],
                       "drop":9,"tie":[order.index(0),order.index(7)],"order":order,"flips":flips}
    observed["withheld"]=sorted(set(observed["original"])-set(rows))
    answers["withheld"]=key
    for name,value in (("history",observed),("key",answers)):
        (out/(name+".json")).write_text(json.dumps(value,separators=(",",":"))+"\n")
    print("Archives",len(observed),"including 48 fresh, 11 selected and 12 relabellings")

if __name__=="__main__":main(Path(sys.argv[1]))
