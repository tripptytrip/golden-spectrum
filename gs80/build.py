"""Standalone replay with sample archives behind the query interface."""
import json,sys
from pathlib import Path
from audit import case
from certify import neighbour

def build(base,dest):
    spec=json.loads((base/'decisions.jsonl').read_text().splitlines()[0])
    data=dict(weights=json.loads((base/'weights.json').read_text()),view=spec['view'],
              tables=[next(case(c)) for c in ('20','10','00')]+[neighbour(0,4,2)])
    template=Path('viewer.in').read_text()
    assert template.count('@@DATA@@')==1
    dest.write_text(template.replace('@@DATA@@',json.dumps(data,separators=(',',':'))))

if __name__=='__main__':build(Path(sys.argv[1]),Path(sys.argv[2]))
