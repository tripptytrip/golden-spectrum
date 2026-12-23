"""Post hoc intervention on stopping only. No reference solver, original weights or key."""
from pathlib import Path
import json,sys
import learn
from train import train

def altered(forbid):
    # Charge one extra question for a pure three-answer history with a listed set of columns.
    normal=learn.children_of
    def levels(history,owner):
        levels=normal(history,owner)
        for cols in forbid:
            used=sum(1<<(int(j)-1) for j in cols)
            counts={}
            for w in history:
                v=int(w[::-1],2)&used
                counts[v]=counts.get(v,0)+1
            for u,v,n in levels[3]:
                if u==used:counts.pop(v)
            for v,n in sorted(counts.items()):levels[3].append((used,v,n))
        return levels
    return levels

def main(path,out):
    obs=json.loads(path.read_text())['original']
    regular=learn.children_of
    with out.open("w") as f:
        for mask in (["278"],["578"],["278","578"]):
            learn.children_of=regular
            learn.children_of=altered(mask)
            for seed in (17,49,83):
                rec=train("original",obs,"greedy",seed)
                # The standard deployment value printed by train() has no surcharge.
                rec["suppressed"]=mask
                rec["unrestricted_cost"]=rec.pop("training_cost")
                print(json.dumps(rec,separators=(",",":")),file=f)
                print(" ".join(mask),seed,rec['first'],flush=True)
    learn.children_of=regular
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
