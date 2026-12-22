"""Verify all 648 distinct observed columns against GS14's reflected starts."""
from pathlib import Path
import csv
from itertools import combinations
import sys, subprocess
from experiment import read_columns

def starts():
    def u(t,r):
        return t*t+5*t*r+5*r*r
    with (Path(__file__).parent/'inputs'/'catalog.csv').open() as inp:
        for i,row in enumerate(csv.DictReader(inp)):
            assert int(row['id'])==i+1
            t,r = int(row['reflected_t']),int(row['reflected_w'])
            yield u(t,r),u(2*t+5*r,t+2*r)

def complete(x,y):
    return ''.join(str((-int(a)-int(b))%3) for a,b in zip(x,y))

def verify(exe,path):
    early,late,_ = read_columns(path)
    cols = {p:z for z,p in (early|late).items()}
    raw = [a for pair in starts() for a in pair]
    assert len(cols)==648 and len(raw)==3072
    text = ''.join(str(p)+' '+' '.join(str(u%p) for u in raw)+'\n' for p in cols)
    records = subprocess.check_output([exe],input=text,text=True).splitlines()
    periods = {}
    for expected,result in zip(cols,records,strict=True):
        p,period,bits = result.split()
        assert int(p)==expected
        periods[expected] = int(period)
        assert ''.join(('100','010','001')[int(x)] for x in cols[expected]) == bits
    print(len(records),'prime columns,',1536*len(records),'individual answers, all reproduced from reflected starts.')
    combos = {complete(a,b):(early[a],early[b]) for a,b in combinations(early,2)}
    print(len(combos),'distinct one-step combinations,',len(combos.keys() & late.keys()),'found among the new columns.')
    for z in sorted(combos.keys() & late.keys(),key=late.get):
        p,q = combos[z]
        r = late[z]
        assert complete(cols[p],cols[q])==cols[r]
        agreed = sum(x==y for x,y in zip(cols[p],cols[q]))
        print('Primes',p,q,r,'with projective periods',periods[p],periods[q],periods[r])
        print('Same member in',agreed,'triples, third member in',512-agreed,'triples.')
if __name__=='__main__':
    assert __debug__
    verify(sys.argv[1],Path(sys.argv[2]))
