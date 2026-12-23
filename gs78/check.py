"""Verify the frozen weights, elementary controls and archived decisions without NumPy."""
import csv,sys,json
from collections import Counter
from pathlib import Path
from audit import read,summary,signature
from cases import FOUR,ORIGINAL,PARTNER,SMALL,FANO
from model import actions
from panels import key,prior,sweep,reveal,possible,view_of
from reader import probe,menus
from openings import instances,compressed

def main(folder):
    params=read(folder/"weights.json")
    assert params=={"message":[0,-1,0,0,0,0,1,0],"head":[-1,1,0,0,0,0,-1,0]}
    training=read(folder/"training.json")
    assert len(training)==214 and sum(map(len,training))==228
    seen={key(item["rows"]) for group in training for item in group}
    assert all(len(item["rows"])<=6 and len(item["rank"])<=8 for g in training for item in g)
    controls=read(folder/"benchmark.json")
    pred=read(folder/"predictions.json")
    keys=read(folder/"key.json")
    archives=read(folder/"archives.json")
    assert len(archives)==len(pred)==len(controls)==358
    for label,table in keys.items():
        if label.startswith(('fresh','order3','order4')):
            fs={key(x) for x in controls[label+"-1"]["tables"]}
            assert not seen&fs
            seen|=fs
    for name,rec in archives.items():
        table=keys[name.rsplit('-',1)[0]]
        d=len(table[0])
        assert rec["words"]==list(sweep(table,rec["clean"]))
        worlds=controls[name]["tables"]
        costs=controls[name]["options"]
        assert table in worlds and costs[worlds.index(table)]==controls[name]["costs"]
        assert all(prior(t) for t in worlds)
        candidates=list(range(len(worlds)))
        pending=dict(enumerate(menus(d)))
        calls=[]
        for order in range(rec['start'],5):
            if not pending:break
            sig=signature(table,order)
            candidates=[i for i in candidates if signature(worlds[i],order)==sig]
            calls.append([order,len(pending),len(candidates)])
            for idx,menu in list(pending.items()):
                common=[j for j in menu if all(costs[i][j]==min(costs[i][q] for q in menu) for i in candidates)]
                if common:
                    assert [order,common]==pred[name]["predictions"][idx]
                    del pending[idx]
        assert not pending and calls==pred[name]['trace']
    with (folder/"decisions.csv").open() as f:rows=list(csv.DictReader(f))
    assert len(rows)==14782 and all(x["match"]==x["optimal"]=="1" for x in rows)
    print("Stored trials, complete decision sets and first sufficient levels agree")
    for label in ("original","partner","known4a","known4b","fano","singles"):
        name=label+"-01-1"
        rec=archives[name]
        log=[]
        def exposure(r):
            log.append(r)
            return reveal(rec["words"],r)
        got=probe(len(rec["words"][0]),1,rec["start"],exposure,params)
        assert got==pred[name] and log==[t[0] for t in got["trace"]]
        print(label,"recomputed",got['trace'])
    for data,(t,pair) in zip(read(folder/"openings.json"),instances(),strict=True):
        assert data['order']==t
        assert [tuple(x) for x in data['rows']]==list(pair)
        a,b=pair
        d=len(a[0])
        assert view_of(a,t-1)==view_of(b,t-1)
        assert view_of(a,t)!=view_of(b,t)
        assert not set(data['winners'][0])&set(data['winners'][1])
        if t>=5:
            assert set(compressed(view_of(a,3),d))==set(pair)
        else:
            assert set(possible(view_of(a,3),d))==set(pair)
        for cost,win in zip(data['costs'],data['winners']):
            assert [j+1 for j,x in enumerate(cost) if x==min(cost)]==win
        print("All-question example",t,"orders agree through",t-1,"winners",data["winners"])

if __name__=="__main__":main(Path(sys.argv[1]))
