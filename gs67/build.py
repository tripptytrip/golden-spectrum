"""Render the offline demo from the recurrence records."""
from pathlib import Path
import json
import sys
from eight import TRIO, ESCAPE, DEEP, read, matrix, panel, group, extract, sign, solve, dot


def build():
    words = read()
    result = []
    for D,B,primes in [(3,matrix(),TRIO+(ESCAPE,)),
                       (9,panel([-1 if i in (1,8) else 1 for i in range(1,9)]),DEEP)]:
        A = [int(2*D*t[0]) for t in solve(B)]
        lam = [dot(sign(i),A)//2 for i in range(128)]
        sample = [words[p] for p in primes]
        for i,x in enumerate(lam):
            assert (x%3==0)==(sample[-1][i]!='-')==(len({s[i] for s in sample[:3]})==1)
        result.append(dict(D=D,primes=primes,words=sample,rows=list(map(group,B)),lam=lam,
                           signs=[row[-1] for row in B],answers=[extract(t,B) for t in sample]))
    raw = Path('viewer.in').read_text()
    assert raw.count('@@DATA@@')==1
    return raw.replace('@@DATA@@',json.dumps(result,separators=(',',':')))


if __name__=='__main__':
    Path(sys.argv[1] if len(sys.argv)>1 else 'explore.html').write_text(build())
