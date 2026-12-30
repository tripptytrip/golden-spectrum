"""Build and exhaustively check the fixed and adaptive occurrence tests."""
import csv
from math import isqrt
from pathlib import Path
from collections import Counter
from families import *

def zeros(test):
    # Verify that the recurrence matrix returns to a nonzero scalar multiple
    # of the identity. Collect lines whose forward orbit contains a zero.
    p,d=test
    assert p>2 and all(p%a for a in range(2,isqrt(p)+1))
    a,b,c,e=1,0,0,1
    for _ in range(d):
        a,b,c,e=c,e,(18*c-a)%p,(18*e-b)%p
    assert b==c==0 and a==e and a
    slope=set()
    x,y=0,1
    for j in range(d):
        slope.add(p if x==0 else y*pow(x,-1,p)%p)
        x,y=(18*x-y)%p,x
    assert x==0 and len(slope)==d
    return slope

def chosen_tests(grid,mask):
    # Question 10 tests unit 0. The other test must hit exactly one of units 1 and 2.
    t=next(t for t in CHOICES if grid[t][3*mask]=='0')
    return FIRST+(ODD,t)

def verify(write=True):
    starts=list(catalog())
    assert len({v for m,u,pair in starts for v in pair})==3072
    grid={}
    for test in ALL:
        p,d=test
        lines=zeros(test)
        column=''
        for mask,u,pair in starts:
            vals=[]
            for v in pair:
                a,b=first_terms(v)
                assert a%p or b%p
                # Check every start independently by a forward recurrence.
                t=occurs(a,b,test)
                key=p if not a%p else b*pow(a,-1,p)%p
                assert (key in lines)==(t=='1')
                vals.append(t)
            assert vals[0]==vals[1]
            column+=vals[0]
        grid[test]=column
    print('All',len(ALL),'primes, scalar returns and',len(ALL)*3072,'recurrence tests passed.')
    print('Test prime, window, number of pairs hit, affine mask or unit coefficients')
    unit_rows=[]
    for t,col in grid.items():
        if t in FIRST:
            c=int(col[0])
            v=sum((int(col[3<<i])^c)<<i for i in range(9))
            assert all(int(x)==(c^((v&(i//3)).bit_count()&1)) for i,x in enumerate(col))
            assert col.count('1')==768
            print(*t,768,f'{v:09b}',c)
        else:
            vals=[col[i:i+3] for i in range(0,1536,3)]
            assert all(x.count('1')==1 for x in vals)
            u=[x.index('1') for x in vals]
            row=[(u[1<<i]-u[0])%3 for i in range(9)]
            row.append((u[0]-sum(row))%3)
            assert all(sum((-1 if k>>j&1 else 1)*c for j,c in enumerate(row))%3==u[k]
                       for k in range(512))
            if t in FIXED:unit_rows.append(row)
            if t==ODD:assert set(u)=={0}
            print(*t,512,*row)
    assert [i for i,(a,b) in enumerate(zip(*unit_rows)) if a!=b]==[3]
    owners={}
    if Path('owners.csv').is_file():
        with open('owners.csv') as f:
            for row in csv.DictReader(f):
                for u in range(3):owners[int(row['mask']),u]=int(row[f'unit{u}'])
        assert len(owners)==1536 and sum(owners.values())==6249
        print('Exclusive primes cover',sum(v>0 for v in owners.values()),'pairs through a billion.')
    fixed,adaptive=set(),set()
    rows=[]
    for i,(mask,u,pair) in enumerate(starts):
        key=''.join(grid[t][i] for t in FIXED)
        test=chosen_tests(grid,mask)
        short=''.join(grid[t][i] for t in test)
        fixed.add(key)
        adaptive.add(short)
        assert key[-2:]!='11' and short[-2:]!='11'
        assert (short[-2]=='1')==(u==0)
        (t,w),(x,y)=pair
        rows.append([i+1,mask,u,key,short,test[-1][0],t,w,x,y,owners.get((mask,u),'')])
    assert len({s[:9] for s in fixed})==512
    assert len(fixed)==len(adaptive)==1536 and 2**10<1536<=2**11
    print('Distinct fixed and adaptive codes',len(fixed),len(adaptive))
    print('Maximum windows',max(d for p,d in FIXED),max(d for p,d in FIRST+(ODD,)+CHOICES))
    print('Test example',rows[1001][:6])
    if write:
        with open('catalog.csv','w') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('id mask unit fixed adaptive last_prime t w reflected_t reflected_w exclusive_count'.split())
            w.writerows(rows)
    return rows

if __name__=='__main__':verify()
