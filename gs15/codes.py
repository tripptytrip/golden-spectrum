"""Concrete prime panels for the GS14 catalogue. No fitting at decode time."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'gs14'))
from families import FIXED, catalog, first_terms

TRI=(18954451,1053025)
ADD13=FIXED+((367049,45881),TRI)
ADD17=FIXED+((33641,4205),(11801,1475),(692089,28837),TRI,(582319,32351),(195319,10851))
# The first three blocks have four, four and three binary questions.
SIG=((176489,22061),(440329,18347),(21929,2741),(157769,19721),
     (40361,5045),(128201,16025),(27409,1142),(123209,15401),
     (162889,6787),(260089,10837),(53609,6701))
UNITS=((1649611,91645),(4282939,237941),(514711,28595),(1622359,90131),
       (3491011,193945),(5439619,302201))
P16=SIG+UNITS[:5]
P18=P16+((372121,15505),UNITS[5])
PANELS={'base':FIXED,'add13':ADD13,'add17':ADD17,'p16':P16,'p18':P18}
ALL=tuple(dict.fromkeys(q for tests in PANELS.values() for q in tests))
def hit(a,b,test):
    """The coefficient of sqrt(5) vanishes iff the prime occurs. See proof."""
    p,d=test
    x,y=(b-9*a)%p,4*a%p
    v,w=1,0
    while d:
        if d&1:v,w=(v*x+5*w*y)%p,(v*y+w*x)%p
        x,y=(x*x+5*y*y)%p,(2*x*y)%p
        d//=2
    return int(w==0)

def word(row,tests):
    return ''.join(str(row[t]) for t in tests)

def make():
    for m,u,pair in catalog():
        a,b=first_terms(pair[0])
        row={t:hit(a,b,t) for t in ALL}
        result={name:word(row,ts) for name,ts in PANELS.items()}
        result['file15']=protect(result['base'])
        result['file16']=protect(result['base'],True)
        yield m,u,pair,result

DIST={'base':1,'add13':2,'p16':3,'add17':3,'p18':4,'file15':3,'file16':4}

def protect(message,extended=False):
    """Systematic Hamming (15,11), optionally followed by overall parity."""
    columns=(3,5,6,7,9,10,11,12,13,14,15)
    assert len(message)==11
    x=0
    for v,c in zip(columns,message):
        if c=='1':x^=v
    code=message+format(x,'04b')
    return code+str(code.count('1')%2) if extended else code

def read_catalogue():
    import csv
    with Path(__file__).with_name('catalogue.csv').open() as f:
        return list(csv.DictReader(f))

def decode(name,bits,rows=None):
    """Conservative decoding. An answer is conditional on the distance budget."""
    if rows is None:rows=read_catalogue()
    n=len(rows[0][name])
    bits=''.join(bits.split())
    if len(bits)!=n or set(bits)-set('01?'):
        raise ValueError(f'Enter {n} characters chosen from 0, 1 and ?.')
    s=bits.count('?')
    d=DIST[name]
    if s>=d:return None
    known=int(''.join('0' if c=='?' else '1' for c in bits),2)
    value=int(bits.replace('?','0'),2)
    hits=[r for r in rows if 2*((int(r[name],2)^value)&known).bit_count()+s<d]
    if len(hits)!=1:return None
    r=hits[0]
    return dict(pair=int(r['id']),word=r[name],
        filled=[i+1 for i,c in enumerate(bits) if c=='?'],
        changed=[i+1 for i,c in enumerate(bits) if c!='?' and c!=r[name][i]])

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description='Recover a GS15 word with twice the number of errors plus the number of erasures below the minimum distance.')
    p.add_argument('panel',choices=list(DIST))
    p.add_argument('bits',help='Quote the string to preserve any ? characters.')
    a=p.parse_args()
    try:
        print(decode(a.panel,a.bits) or 'No match inside the guaranteed radius.')
    except ValueError as e:p.error(str(e))
