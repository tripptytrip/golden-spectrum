"""Prepare binary masks for an independent check of first witnesses and every exception."""
from pathlib import Path
import sys
from collections import Counter

def neighbours(z):
    return tuple(z^bit for bit in (1,2,4,8,15))

def prepare(path,out):
    first={}
    witnesses={}
    totals=Counter()
    raw=Counter()
    for line in (path/'patterns.txt').read_text().splitlines():
        name,w,p,small,medium,large=line.split()
        p=int(p)
        assert (name,w) not in first and (name,p) not in witnesses
        f=list(map(int,(small,medium,large)))
        assert 0 < p <= 250_000_000 and sorted(f)==f
        assert all(c>=0 and bool(c)==(p<=u) for c,u in zip(f,(10_000_000,50_000_000,250_000_000)))
        assert len(w)==16 and set(w)<=set('012-') and set(w)!={'-'}
        first[name,w]=p
        witnesses[name,p]=w
        if w.count('-')==11:
            support={i for i,v in enumerate(w) if v!='-'}
            for z in range(16):
                if set(neighbours(z))==support:
                    totals[name,w,z]=f[2]
    for line in (path/'five.txt').read_text().splitlines():
        name,p,z,w=line.split()
        p,z=int(p),int(z)
        assert p>=first[name,w] and (name,p) not in raw
        assert (name,p) not in witnesses or witnesses[name,p]==w
        assert (name,w,z) in totals and p<=250_000_000
        raw[name,p]=1
        totals[name,w,z]-=1
        witnesses[name,p]=w
    assert not any(totals.values())
    with out.open('w') as fh:
        for (name,p),w in sorted(witnesses.items()):
            mask=''.join({'-':'000','0':'100','1':'010','2':'001'}[ch] for ch in w)
            print(name,p,mask,file=fh)
    print(len(first),'distinct vectors and',len(raw),'exceptional primes by catalogue')
    print(len(witnesses),'catalogue-prime pairs after removing overlap')

if __name__ == '__main__':
    prepare(Path(sys.argv[1]),Path(sys.argv[2]))
