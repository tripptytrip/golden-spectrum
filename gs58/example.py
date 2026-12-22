"""Check the two example primes by direct recurrence iteration until the state repeats up to sign."""
from math import isqrt
from starts import starts,terms
from witnesses import neighbours
for p,w in [(919,'-0----0---1-2--2'),(13339,'0210210202102102')]:
    assert all(p%i for i in range(2,isqrt(p)+1))
    want=[3*i+int(v) for i,v in enumerate(w) if v!='-']
    got=[]
    lengths=set()
    for j,z in enumerate(starts('B')):
        f,g=terms(z)
        x,y=initial=(f%p,g%p)
        steps=0
        hit=False
        while True:
            hit=hit or x==0
            x,y=y,(18*y-x)%p
            steps+=1
            assert steps<p
            if (x,y)==initial or ((-x)%p,(-y)%p)==initial:break
        if hit:got.append(j)
        lengths.add(steps)
    assert got==want
    u=[int(w[x]) for x in neighbours(14)]
    assert (sum(u[:-1])-u[-1])%3==(0 if len(got)==16 else 2)
    print(p,'returns',*sorted(lengths),'steps, accepted row IDs',*got)
    print('Answers at groups',*neighbours(14),'are',*u)
