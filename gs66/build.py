"""Rebuild the offline demonstration from verified inputs."""
from pathlib import Path
import sys,json
from itertools import combinations
from gaps import total, witness, status, other
from panels import FREE, BASES, STEPS

def build(out):
    cases = []
    for n,G in [(8,(1,2,4,8)),(8,(2,3,4,8)),(12,(1,3,4,6,11,12)),(8,(1,2,5,7))]:
        g,passes,full=status(n,G)
        F=sorted(other(n,G))
        digits={}
        for k in range(1+len(G)):
            for part in combinations(G,k):
                digits.setdefault(sum(part),part)
        requests={}
        for k in range(1,len(F)):
            for part in combinations(F,k):
                requests.setdefault(sum(part)-g,part)
        assert passes==all(key in digits for key in requests)
        cases.append(dict(n=n,g=g,F=F,G=G,T=total(n),digits=digits,requests=requests,passes=passes,full=full))
    sizes=[8,12,16,20,24,28,32,64,104,128,256,320]
    fresh={n:{g:sorted(witness(n,g)) for g in range(1,n//4+2) if n>8 or g==3} for n in sizes}
    data=dict(cases=cases,fresh=fresh,panel=FREE,bases=BASES,steps=STEPS)
    out.write_text(Path('viewer.in').read_text().replace('@@DATA@@',json.dumps(data,separators=(',',':'))))

if __name__=='__main__':
    build(Path(sys.argv[1]))
