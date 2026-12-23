"""Build the self-contained viewer from the two small masked experiments."""
from pathlib import Path
import json
from counts import law
from recover import decode
from hide import construct
root=Path(__file__).resolve().parent
data=root/'data'
examples={}
for d in [5,9]:
    tab=json.loads((data/f'blind{d}.json').read_text())
    res=decode(tab)
    gen,key=construct(data,d)
    assert gen==tab
    examples[str(d)]=dict(table=tab,primes=key['primes'],spectra=res['spectra'])
assert sorted([len(x) for x in examples['9']['spectra']])==[8,9,9,9,9]
observations=[]
for i in [0,1]:
    _,n,_,outside,*_= (data/'census.txt').read_text().splitlines()[1+i].split()
    rate=2*3**8*law(9,i+1)[2]
    observations.append([int(n),int(outside),float(rate)])
payload=json.dumps(dict(examples=examples,hist=observations),separators=(',',':'))
raw=(root/'viewer.html.in').read_text()
assert raw.count('/*GS59*/')==1
(root/'explore.html').write_text(raw.replace('/*GS59*/',payload))
print('Built viewer for both small masked tables and the two census rates.')
