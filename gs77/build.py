"""Render an offline walk through the six fitted policies for seed 17."""
import json,sys
from pathlib import Path
from evidence import witness,audit,frozen,replay
from score import predictor,tree,play,models,read
from reference import examples
from twins import parity_swap

def build(folder,out):
    original,other=witness(read(folder/"key.json")["original"])
    regular=[r for r in models(folder) if r["name"]=="original"]
    runs=regular+frozen(folder/"interventions.jsonl.gz")+frozen(folder/"alternative.jsonl.gz")+frozen(folder/"partner.jsonl.gz")
    panels=[]
    for r in runs:
        if r["seed"]!=17 or r["mode"]!="greedy":continue
        words,=[x for x in (original,other,parity_swap(original)) if set(x)==set(r["centers"])]
        labels=examples(words)
        t=tree(predictor(r['weights'])[0],labels)
        mask=r.get('suppressed',[])
        opt=audit(words,mask)
        first,cost,early,pref=replay(r,mask)
        paths=[]
        for w,y in labels.items():
            guess,path=play(t,w)
            assert guess==y and "".join(sorted(map(str,path))) not in mask
            paths.append(dict(w=w,y=words.index(guess),path=path))
        assert sum(len(row['path']) for row in paths)==cost==min(opt)
        default=min(range(len(paths)),key=lambda i:len(paths[i]["path"]))
        print("View",len(panels)+1,"first",first,"records",len(paths),"requests",cost,"example",paths[default]['path'])
        panels.append(dict(words=words,paths=paths,opt=opt,cost=cost,first=first,default=default))
    assert len(panels)==6
    markup=Path(__file__).with_name("viewer.in").read_text()
    out.write_text(markup.replace("@@DATA@@",json.dumps(panels,separators=(",",":"))))

if __name__=="__main__":build(*map(Path,sys.argv[1:]))
