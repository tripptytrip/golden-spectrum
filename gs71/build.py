"""Bundle all 84 examples without external scripts or network requests."""
import json,sys
from pathlib import Path
from views import raw
from model import FAMILIES

src=Path('data')
frame=json.loads((src/'frame.json').read_text())
extras={}
for r in (src/'probes.txt').read_text().splitlines():
    name,p,T,*v=r.split()
    extras[name,int(p)]=list(map(int,v))
table=[]
for s in ('repeat',''):
    samples=raw(src/s)
    block=[]
    for f in FAMILIES:
        records=[]
        for p,T,k in samples[f.name]:
            records.append([p,T,[k[256+i] for i in frame['anchors']],extras[f.name,p],k[259],k[-1]])
        block.append(records)
    table.append(block)

bundle={'table':table,'ids':frame['anchors'],'new':frame['new']}
text=Path('viewer.in').read_text()
assert text.count('@@READINGS@@')==1
Path(sys.argv[1]).write_text(text.replace('@@READINGS@@',json.dumps(bundle,separators=(',',':'))))
