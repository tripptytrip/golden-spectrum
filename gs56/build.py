"""Build the offline study, including the actual domains of each face in each pass."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from base64 import b64encode
from collections import Counter
import json,csv,math
from cubes import read,square_data,cubes,catalog,coherent,possible,transport
from rectangle import witnesses
root=Path(__file__).resolve().parent
data=root/'data'

def build_faces(strict):
    rec=json.loads((data/('coherent.json' if strict else 'rounds.json')).read_text())['first7']
    triples=read(root/'fitted'/'first7.map')
    tables=square_data(triples,read(data/'first7.txt'))
    index,_=coherent() if strict else catalog()
    systems=list(cubes(64))
    trace=[]
    for t in rec['passes']:
        sizes=list(map(len,tables.values()))
        assert {str(k):v for k,v in Counter(sizes).items()}==t['sizes']
        assert math.prod(sizes)==t['remaining']
        nxt={f:L.copy() for f,L in tables.items()}
        fixed=0
        for cube in systems:
            valid=possible(cube,tables,strict)
            assert valid
            fixed+=valid.bit_count()==1
            for i,(key,tr) in enumerate(cube):
                nxt[key].intersection_update(v for v in tables[key] if valid&index[i][tr[v]])
        assert fixed==t['unique_cubes']
        trace.append(dict(sizes=sizes,fixed=fixed,product=str(t['remaining'])))
        tables=nxt
    path,signs=transport(64,tables)
    assert path==rec['loop'] and signs==rec['signs'] and math.prod(signs)==-1
    return dict(trace=trace,signs=signs,path=path),tables

def build():
    with (data/'rectangle.csv').open() as f:
        certs=[list(map(int,row)) for row in list(csv.reader(f))[1:]]
    old=witnesses(data)
    assert len(certs)==27 and 48*sum(r[5] for r in certs)==1023857616
    for j,(a,b,c,e,p,T,*loc) in enumerate(certs):
        assert j==a*9+b*3+c and e==(b+c-a)%3
        assert p==old.get((a,b,c,e),425821969) and len(loc)==4 and all(0<=x<T for x in loc)
    full,t=build_faces(False)
    strict,u=build_faces(True)
    assert t==u
    tree=json.loads((data/'trees.json').read_text())['7']
    payload=dict(full=full,strict=strict,systems=tree['marked_by_size'],faces=list(t),certs=certs)
    text=(root/'viewer.html').read_text()
    for key,name in [('DM','dm-sans'),('News','newsreader')]:
        raw=(root/'fonts'/(name+'-latin-wght-normal.woff2')).read_bytes()
        text=text.replace('~'+key+'~',b64encode(raw).decode('ascii'))
    (root/'explore.html').write_text(text.replace('~DATA~',json.dumps(payload,separators=(',',':'))))

if __name__=='__main__':build()
