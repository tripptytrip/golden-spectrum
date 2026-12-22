"""Embed the checked numbers and font files into a single offline document."""
from pathlib import Path
import json, base64, csv

root=Path(__file__).resolve().parent
s=(root/'viewer.html').read_text()
for key,font in [('DM','dm-sans'),('News','newsreader')]:
    path=root/'fonts'/(font+'-latin-wght-normal.woff2')
    s=s.replace('~'+key+'~',base64.b64encode(path.read_bytes()).decode())
def read(name):
    with (root/'data'/name).open() as f:
        head,*body=csv.reader(f)
    start=1 if head[0]=='test' else 0
    return [[int(t) for t in r[start:]] for r in body]

data=dict(samples=json.loads((root/'data'/'examples.json').read_text()),
          words=read('recovered.csv')[:21],counts=read('intersections.csv'))
s=s.replace('~DATA~',json.dumps(data,separators=(',',':')))
(root/'explore.html').write_text(s)
