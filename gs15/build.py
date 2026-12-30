"""Assemble a self-contained page. Run verify.py to regenerate its source data."""
import json
from pathlib import Path
from codes import *
rows=read_catalogue()
data=dict(d=DIST,primes={k:[x[0] for x in v] for k,v in PANELS.items()},
          words={name:[r[name] for r in rows] for name in DIST},
          coords=[[r['t'],r['w'],r['reflected_t'],r['reflected_w']] for r in rows])
body=Path('repair.in.html').read_text()
assert body.count('/*DATA*/')==1 and body.count('/*LOGIC*/')==1
Path('repair.html').write_text(body.replace('/*DATA*/',json.dumps(data,separators=(',',':'))).replace(
    '/*LOGIC*/',Path('engine.js').read_text()))
