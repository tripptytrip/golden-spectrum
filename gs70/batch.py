"""Only forward recurrence observations and eligibility. Prime names saved separately."""
from source import saved,make,groups,clock,hits,forward,Path
from collect import write
import sys


def run(dest):
    ids=groups(9)
    qs,_=saved(9)
    src=make(qs,ids)
    tests=sorted(saved(401)[1],reverse=True)
    for k,name in enumerate(['development','holdout']):
        rows=[]
        included=[]
        excluded=[]
        for p in tests[41*k:41*(k+1)]:
            ts=clock(p)
            raw=[hits(src[m],p,ts) for m in ids]
            if any(len(z)!=1 for z in raw):
                excluded.append(p)
                continue
            included.append(p)
            rows.append([len(ts)]+[res[0][1] for res in raw])
        assert len(included)+len(excluded)==41
        write(name+'.txt',rows,dest)
        write(name+'-primes.txt',[included,excluded],dest)
        print(name,len(included),'eligible. Exclusions',excluded)


if __name__=='__main__':
    run(Path(sys.argv[1]))
