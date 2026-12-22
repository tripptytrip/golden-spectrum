"""Build the offline experiment with the verified square and prime tables."""
from pathlib import Path
from base64 import b64encode
import csv, json
from audit import load
from geometry import positions
from squares import verify

root=Path(__file__).resolve().parent
folder=root/'data'
text=(root/'viewer.html').read_text()
for key,name in [('DM','dm-sans'),('News','newsreader')]:
    raw=(root/'fonts'/(name+'-latin-wght-normal.woff2')).read_bytes()
    text=text.replace('~'+key+'~',b64encode(raw).decode('ascii'))

def odd(d):
    order=list(map(int,(folder/f'key{d}.txt').read_text().split()))
    back={v:t//3 for t,v in enumerate(order)}
    n=1<<(d-1)
    rows=[]
    for col in load(folder,'sparse'+str(d)):
        if col.bit_count()%2==0:continue
        S=[back[v] for v in positions(col)]
        assert len(set(S))==len(S)
        # One packed bit per group, lowest index first.
        rows.append(sum(1<<i for i in S).to_bytes(n//8,'little'))
    return b64encode(b''.join(rows)).decode('ascii')

def build():
    primes={10:[],8:[]}
    for row in (folder/'complete.txt').read_text().splitlines():
        d,c,p=map(int,row.split())
        assert c==len(primes[d])
        primes[d].append(p)
    assert all(len(t)==3**d for d,t in primes.items())
    table=verify(folder)
    actual=[tuple(map(int,row)) for row in list(csv.reader((folder/'square.csv').read_text().splitlines()))[1:]]
    assert actual==[(*k,v) for k,v in sorted(table.items())]
    payload=dict(primes=primes,odd={d:odd(d) for d in primes},corners=actual)
    (root/'explore.html').write_text(text.replace('~DATA~',json.dumps(payload,separators=(',',':'))))

if __name__=='__main__':build()
