"""Build a self-contained offline display from the exact GS62 input files."""
import json
import sys
from pathlib import Path
from design import catalogue

base=Path(__file__).resolve().parent
root=base/'inputs'
k=(root/'cofactors.txt').read_text().splitlines()
digits=[]
for panel in catalogue(root):
    rows=panel[-4:]
    digits.append(''.join(format(sum(((r>>j)&1)<<i for i,r in enumerate(rows)),'x')
                          for j in range(400)))
assert len(digits)==834 and len(k)==397
data=json.dumps(dict(d=digits,k=k),separators=(',',':'))
out=Path(sys.argv[1]) if len(sys.argv)>1 else base/'explore.html'
out.write_text((base/'viewer.in').read_text().replace('@@DATA@@',data))
