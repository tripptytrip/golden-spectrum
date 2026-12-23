"""Build a standalone replay. Only single and pair observations enter the selector."""
from pathlib import Path
import json,sys
from experiment import known,boundary
from panels import sweep,low

def build(base,dest):
    views=list(map(json.loads,(base/'low.jsonl').read_text().splitlines()))
    panels=[]
    for slot,(_,t,(d,rows,labels)) in zip([2,-2,-1],[list(known())[2],*boundary()]):
        v=views[slot]
        assert low(sweep(rows[0],d),d)==v and d==12 and t==6
        panels.append(dict(v=v,rows=rows))
    assert panels[1]['v']==panels[2]['v']
    data={'supports':json.loads((base/'audit-groups.json').read_text()),'panels':panels,'weights':json.loads((base/'weights.json').read_text())}
    template=Path('viewer.in').read_text()
    assert template.count('@@DATA@@')==1
    dest.write_text(template.replace('@@DATA@@',json.dumps(data,separators=(',',':'))))

if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
