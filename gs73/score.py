"""After inference, compare the results with the separate numerical key."""
from collections import Counter
from pathlib import Path
import sys

def lines(path):return Path(path).read_text().splitlines()

def first(rows):
    s=set(range(len(rows[0])))
    steps=0
    for row in rows:
        t={j for j in s if row[j]=='0'}
        if t!=s:steps+=1
        s=t
    return steps+2

def main(results):
    total=Counter()
    by=Counter()
    check=Counter()
    for i,(u,v,z) in enumerate(zip(lines('data/bits.txt'),lines('data/key.txt'),lines(results),strict=True),1):
        rows=u.split()
        p,d,r,n=map(int,v.split())
        a,b,c,*cert=map(int,z.split())
        assert len(rows)==len(set(rows))==len(set(zip(*rows)))==len(rows[0])
        assert a==r and len(cert)==2*(a-2)
        assert all(0<=m<len(rows) for m in cert)
        for j,col in enumerate(cert[1::2]):
            assert [rows[row][col] for row in cert[:2*j+1:2]]==['0']*j+['1']
        first_order=first(rows)
        missing=1+(p**(r-2)-1)//(p-1)-len(rows)
        assert missing>=0 and first_order<=r and b<=r and c>=r
        by[p,d,r]+=1
        check[r,p]+=1
        total.update(tables=1,entries=n*n,compressed=len(rows)**2,drop=r<d,
                     missing=missing>0,exact=a==r,greedy=b==r,first=first_order==r,
                     binary_rank=c==r)
    expected=Counter()
    for l in lines('data/sweep.txt')[1:]:
        p,d,r,_,_,_,count,*_=map(int,l.split())
        expected[p,d,r]+=count
    assert expected==by and total['tables']==20596
    print('r  p2  p3  p5  p7')
    for r in range(2,7):print(r,*(check[r,p] for p in (2,3,5,7)))
    for k,v in total.items():print(k,v)

if __name__=='__main__':main(sys.argv[1])
