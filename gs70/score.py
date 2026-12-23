"""Post-inference verification against the existing catalogues. No scores enter either reader."""
from pathlib import Path
import json,sys
from itertools import combinations
from collections import Counter
from source import saved,groups,make,known,forward
from math import prod


def metric(a):
    def folded(v):
        t=v.bit_count()
        return min(t,9-t)
    assert len(a)==256
    return bytes(folded(s^t) for s,t in combinations(a,2))


def reference():
    src=groups(9)
    correct=metric(src)
    assert len(correct)==32640
    return src,correct


def single(src,correct,root,full):
    example=make(saved(9)[0],src)
    size=0
    for label,entry in zip(['development','holdout'],json.loads((root/'single.json').read_text()),strict=True):
        records=[list(map(int,x.split())) for x in (root/(label+'.txt')).read_text().splitlines()]
        ps=list(map(int,(root/(label+'-primes.txt')).read_text().splitlines()[0].split()))
        wins=[]
        for p,row,o in zip(ps,records,entry['batch'],strict=True):
            if o['masks']:
                assert metric(o['masks'])==correct
                if full and not wins:
                    T,*times=row
                    for i,z in enumerate(src):
                        (_,tick),=forward(example[z],p,T)
                        assert times[i]==tick
                    size+=3*len(times)
                wins.append((p,row[0],o['counts']))
        assert metric(entry['two'])==correct
        print(label,'wins',len(wins),'out of',len(ps),'first',wins[0])
        print('Winning primes',*[r[0] for r in wins])
        print('Two-clock check',*ps[:2],entry['combined'],'edges after intersection.')
    if full:print('Two-period rechecks of the first winning primes, sequence starts',size)


def orientation(masks):
    _,tests=saved(401)
    vs=[tests[t] for t in sorted(tests,reverse=True)[:41]]
    slopes=[]
    for g in masks:
        z=known(vs[0],g)
        d=next((known(v,g)-z)%3 for v in vs[1:] if known(v,g)!=z)
        slopes.append(1 if d==1 else -1)
    return slopes


def check_long(root,out):
    expected=[list(map(int,r.split())) for r in Path('inputs/short69.txt').read_text().splitlines()]
    masks=groups(401)
    slopes=orientation(masks)
    ALL=(1<<401)-1
    assert len(expected)==399 and len(masks)==4533
    for mode in ('marks','times','ordered'):
        item=out['401-large-'+mode]
        assert [r[:4] for r in item['equations']]==expected
        for r in item['equations']:
            terms=[]
            for g,k in zip(r[:4],[1]+r[4:],strict=True):
                if mode=='marks':k*=slopes[g]
                terms.append(masks[g]^(ALL if k<0 else 0))
            a,b,c,d=terms
            # Exactly two minus signs at each coordinate.
            assert a^b^c^d==0 and not (a&b&c&d) and (a|b|c|d)==ALL
        print(mode,len(expected),'GS69 supports and all signs agree')
    times=[list(map(int,s.split())) for s in (root/'401-large-times.txt').read_text().splitlines()]
    # Full 41 periods from the measured record.
    rows=(root/'measurement.txt').read_text().split('401 switches,')[1].splitlines()[1:42]
    periods=[int(x.split()[2]) for x in rows]
    assert [v[0] for v in times]==periods[:10]
    for alphabet in [[3]*401,periods,[3*t for t in periods]]:
        k=next(i for i in range(len(alphabet)+1) if prod(alphabet[:i])>=2**400)
        print('Counting lower bound for one arbitrary 401-switch group',k)


def main(root,full):
    src,correct=reference()
    out=json.loads((root/'inferred.json').read_text())
    success=0
    for name,o in out.items():
        if name.startswith('9-') and o:
            assert metric(o['masks'])==correct
            success+=1
    print('Verified all 32640 distances in each of',success,'reconstructions from the four-group screen.')
    check_long(root,out)
    single(src,correct,root,full)


if __name__=='__main__':
    main(Path(sys.argv[1]),'--full' in sys.argv)
