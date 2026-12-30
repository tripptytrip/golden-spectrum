"""Make the standalone demonstration from verified rows, with no network requests."""
import csv,json
from pathlib import Path
from families import ALL,FIXED,M

with open('catalog.csv') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==1536
keys='fixed adaptive last_prime t w reflected_t reflected_w exclusive_count'.split()
payload={'tests':ALL,'m':str(M),'rows':[[row[k] for k in keys] for row in rows]}
template=Path('decoder.in.html').read_text()
assert template.count('/*DATA*/')==1
Path('decoder.html').write_text(template.replace('/*DATA*/',json.dumps(payload,separators=(',',':'))))
