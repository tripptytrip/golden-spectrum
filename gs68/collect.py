"""Targeted six-level experiment. Record answers by recurrence orbits only."""
from pathlib import Path
from observe import prime, orbit, line_at, mul
from rank import centre, eliminate
import sys

N=15
M=1<<(N-1)
TESTS=(19,811,919,21871,2659879,18445159,101419939)
PANEL=(1686,15292,8593,14728,5129,11963,12525,3834,10043,8719,11693,9820,14146,10558,9728)


def factors():
    rows=[tuple(map(int,v.split())) for v in Path("inputs/factors.txt").read_text().splitlines()]
    assert len(rows)==18 and len({q for q,*_ in rows})==18
    for q,x,y,a in rows:
        assert q==x*x-5*y*y and prime(q) and q%5 in (1,4) and q not in TESTS
    return rows[:N]


def starts(gens,groups):
    for i in groups:
        x=(1,0)
        for j,(_,t,r,_) in enumerate(gens):
            x=mul(x,(t,-r if i>>j&1 else r))
        z=mul(x,mul(x,x))
        row=[]
        for h in ((1,0),(1,1),(3,1)):
            a,b=mul(z,h)
            c,d=mul((a,b),(2,1))
            row.append((a*a+5*a*b+5*b*b,c*c+5*c*d+5*d*d))
        yield row


def measure(p,src):
    assert prime(p)
    lines=orbit(p)
    word=[]
    for row in src:
        reply='-'
        for u,(a,b) in enumerate(row):
            if line_at(a%p,b%p,p) in lines:
                if reply!='-':return None
                reply=str(u)
        word.append(reply)
    return ''.join(word)


def select(gens):
    tiny=list(starts(gens,[0]+[1<<j for j in range(N-1)]))
    chosen=[]
    short=[]
    for p in range(3,50000,2):
        if p in TESTS or p%5 not in (1,4) or not prime(p):continue
        # Restrict to primes that are full by the elementary criterion.
        if (p-1)%18 or len(orbit(p))*18!=p-1:continue
        w=measure(p,tiny)
        if not w or '-' in w:continue
        if eliminate(centre(short+[w]),len(short))[0]==len(short):
            short.append(w)
            chosen.append(p)
        if len(chosen)==N+1:return chosen
    raise ValueError("Need more training primes")


def main(file):
    gens=factors()
    tests=select(gens)
    print("Full training primes",*tests,flush=True)
    src=list(starts(gens,range(M)))
    with open(file,'w') as f:
        for p in [*TESTS,*tests]:
            w=measure(p,src)
            assert w and (p not in tests or '-' not in w)
            print(p,w,file=f)
            print(p,M-w.count('-'),w.count('0'),flush=True)


if __name__=='__main__':
    main(sys.argv[1])
