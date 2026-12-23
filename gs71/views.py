"""Strip labels and member indices. Keep the 64 common point IDs across systems."""
from pathlib import Path
import sys
from model import FAMILIES, MOVED, ordered

def raw(path):
    out={f.name:[] for f in FAMILIES}
    for line in (path/'raw.txt').read_text().splitlines():
        name,*values=line.split()
        p,T,*k=map(int,values)
        assert len(k)==321 and all(0<=x<3*T for x in k)
        out[name].append((p,T,k))
    return out

def mask_order(name):
    return ordered(name,range(256))

def views(src,dst):
    for name,records in raw(src).items():
        assert len(records)==6
        masks=mask_order(name)
        rows=[]
        for p,T,k in records:
            j=[x//3 for x in k]
            base=j[256:320]
            changed=base.copy()
            changed[MOVED]=j[-1]
            rows.append(' '.join(map(str,[T]+[j[m] for m in masks]+base+changed)))
        (dst/(name+'.txt')).write_text('\n'.join(rows)+'\n')

if __name__=='__main__': views(Path(sys.argv[1]),Path(sys.argv[2]))
