"""Run the same frozen model for every decision using an incrementally exposed archive."""
import sys,json,os
from pathlib import Path
from itertools import combinations
from concurrent.futures import ProcessPoolExecutor
from panels import possible,reveal,view_of
from model import graph,forward,actions

def menus(d):
    return list(combinations(range(d),2))+[tuple(range(d))]

def probe(d,copies,start,expose,params,limit=4):
    """Batch queries sharing an initial view. Only pending queries consume a new view."""
    pending=menus(d)
    predictions={}
    log=[]
    for r in range(start,limit+1):
        if not pending:break
        v=expose(r)
        if r==start:
            hypotheses=list(possible(v,d))
            values={rows:forward(graph(rows,copies),params["message"]) for rows in hypotheses}
        else:
            hypotheses=[rows for rows in hypotheses if view_of(rows,r)==v]
        assert hypotheses
        active=[values[t] for t in hypotheses]
        log.append([r,len(pending),len(hypotheses)])
        next_level=[]
        for menu in pending:
            accepted=actions(active,menu,params['head'])
            if accepted:predictions[menu]=[r,list(accepted)]
            else:next_level.append(menu)
        pending=next_level
    return dict(trace=log,predictions=[predictions.get(m,[None,[]]) for m in menus(d)])

def run(arg):
    rec,p=arg
    obs,c,start=rec['words'],rec['clean'],rec['start']
    return probe(len(obs[0]),c,start,lambda r:reveal(obs,r,c),p)

def main(folder,out):
    dataset=json.loads((folder/'archives.json').read_text())
    params=json.loads((folder/'weights.json').read_text())
    with ProcessPoolExecutor(int(os.environ.get('GS78_JOBS','3'))) as pool:
        predictions=dict(zip(dataset,pool.map(run,((rec,params) for rec in dataset.values()))))
    out.write_text(json.dumps(predictions,separators=(',',':'))+'\n')
    print(len(predictions),"archives,",sum(len(s['predictions']) for s in predictions.values()),"decisions")
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
