"""Check the exact answer formula for all inputs. Summarise the saved measurements."""
from math import gcd
from pathlib import Path
import csv
from probe import index,top,k,tails,matrix_rows,expected

def det(a,b,c):
    return (a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])
            +a[2]*(b[0]*c[1]-b[1]*c[0]))

def residual(x):
    a,b,c,v,p,q,r=[(x>>j)&1 for j in (104,377,305,396,397,398,399)]
    return p-a-b+v,q-a-c+v,r-b-c+v

def validate():
    assert len(top)==396 and len(tails)==3336 and len(k)==397 and gcd(*k)==1
    assert k[index]%3 and index==7 and k[index]<0
    pivots={}
    for row in top:
        assert 0<=row<2**400 and residual(row)==(0,0,0)
        assert sum(a for i,a in enumerate(k) if (row>>i)&1)==0
        val=row&((1<<396)-1)
        while val:
            i=val.bit_length()-1
            if i not in pivots:
                pivots[i]=val
                break
            val^=pivots[i]
    assert len(pivots)==396
    for e in range(834):
        low=matrix_rows(e)[396:]
        assert all(0<=x<2**400 for x in low)
        z=list(map(residual,low))
        w=[(-1)**i*det(*(z[:i]+z[i+1:])) for i in range(4)]
        assert abs(w[0])==1 and w==[w[0]*v for v in (1,2,4,8)]
        d=[sum(2**i*((r>>j)&1) for i,r in enumerate(low)) for j in range(397)]
        assert sum(x*a for x,a in zip(d,k))==3**e
        assert all(t.denominator==3**e for t in expected(e))
    print('All 834 systems are nonsingular and have the claimed four components.')
    print('All four reduced denominators equal the chosen power of three.')

def read(name):
    with Path(__file__).with_name(name+'.csv').open() as f:
        return list(csv.DictReader(f))
def numbers():
    ex=read('exact')
    assert len(ex)==834 and all(int(t['depth'])==e for e,t in enumerate(ex))
    assert all(int(t['bad_binary64_range'])==int(e<184) for e,t in enumerate(ex))
    print('Full solution exceeds binary64 range in at least one coordinate at depths 0 through 183.')
    for f in ('residual','comparison','paired'):
        z=read(f)
        assert [int(r['e']) for r in z]==list(range(780,834))
        print(f, 'within 1 ppm',sum(float(r['relative'])<=1e-6 for r in z),
              'over 1 percent',sum(float(r['relative'])>.01 for r in z),
              'opposite signs',sum(int(r['wrong_sign']) for r in z))
    mixed=read('mixed')
    for which in ('GS62','control'):
        z=[r for r in mixed if r['design']==which]
        assert len(z)==54
        print(which,'mixed precision, retries',sum(int(r['iterations'])<0 for r in z),
              'misses at 1 ppm',sum(not r['relative'] or float(r['relative'])>1e-6 for r in z))
    z=read('variants')
    assert len(z)==216
    assert len({r['seed'] for r in z})==216
    assert all(int(r['policy_miss'])==int(int(r['direct_miss']) and not int(r['exact_retry'])) for r in z)
    print('216 variants', {f:sum(int(r[f]) for r in z) for f in ('exact_retry','direct_miss','policy_miss')})
    print('Largest relative error accepted without retry',max(float(r['relative']) for r in z if r['exact_retry']=='0'))

if __name__=='__main__':
    validate()
    numbers()
