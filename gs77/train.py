"""Training process. Needs only learn.py, NumPy and the anonymous history file."""
from pathlib import Path
import sys,json
from learn import clusters,decode,fit,run

def complete(words):
    labels={}
    for i,w in enumerate(words):
        for j in range(-1,len(w)):
            r=w if j<0 else w[:j]+str(1-int(w[j]))+w[j+1:]
            if r in labels:return None
            labels[r]=i
    archive=sorted(labels)
    return archive,[labels[w] for w in archive]

def experiments(name):
    if name=="original":
        for mode in ["soft","greedy"]:
            for seed in [17,49,83]:yield mode,seed
    elif name=="withheld":
        for mode in ["partial","restored"]:
            for seed in [17,49,83]:yield mode,seed
    else:yield "greedy",17

def train(name,obs,mode,seed):
    k=(len(obs)+len(obs[0]))//(len(obs[0])+1)
    W,owner,loss,radius,attempt=clusters(obs,seed,k)
    centers=decode(W)
    strategy=complete(centers)
    rec=dict(name=name,mode=mode,seed=seed,units=k,loss=loss,radius=radius,
             restart=attempt,centers=centers)
    if radius>1 or strategy is None or not set(obs)<=set(strategy[0]):
        return rec
    history,groups=strategy if mode=="restored" else (obs,owner)
    weights=fit(history,groups,seed,greedy=None if mode=="soft" else 130)
    first,branches,_=run([weights],history,groups)
    rec.update(first=first+1,training_cost=branches[first],
               weights=[t.tolist() for t in weights])
    return rec

if __name__=="__main__":
    data=json.loads(Path(sys.argv[1]).read_text())
    with Path(sys.argv[2]).open("w") as f:
        for name,archive in data.items():
            for mode,seed in experiments(name):
                rec=train(name,archive,mode,seed)
                print(json.dumps(rec,separators=(",",":")),file=f,flush=True)
                print(name,mode,seed,rec["loss"],rec["radius"],rec.get("first","fail"),rec.get("training_cost","-"),flush=True)
