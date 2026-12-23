"""Produce separate views of the same recurrence measurements, from published inputs."""
from pathlib import Path
from source import saved,groups,make,clock,hits,forward,known
import sys


def write(name,rows,dest):
    text=''.join(' '.join(map(str,r))+'\n' for r in rows)
    (dest/name).write_text(text)


def collect(n,dest):
    qs,tests=saved(n)
    ids=groups(n)
    src=make(qs,ids)
    count=10 if n==9 else 41
    selected=sorted(tests,reverse=True)[:count]
    print(n,'switches,',len(ids),'groups. Tests in decreasing order.')
    rows=[]
    for k,p in enumerate(selected):
        times=clock(p)
        T=len(times)
        record=[]
        for i,g in enumerate(ids):
            ans=hits(src[g],p,times)
            (u,j),=ans
            assert u==known(tests[p],g)
            if n==9 or i in (0,35,105,403,4321):
                assert ans==forward(src[g],p,T)
            record.append((u,j))
        rows.append((T,record))
        print(k+1,p,T)
    # Mark-only observation via names assigned to equality classes at each group.
    for tag,subset in [('large',rows),('early',rows[::-1])] if n==9 else [('large',rows)]:
        label=f'{n}-{tag}'
        names=[list(dict.fromkeys(row[i][0] for T,row in subset)) for i in range(len(ids))]
        marks=[[names[i].index(u) for i,(u,j) in enumerate(row)] for T,row in subset]
        write(label+'-marks.txt',[[3]+r for r in marks],dest)
        cut=10
        write(label+'-times.txt',[[T]+[j for u,j in row] for T,row in subset[:cut]],dest)
        write(label+'-ordered.txt',[[T]+[3*j+u for u,j in row] for T,row in subset[:cut]],dest)
    print('Member and first-position pairs checked',len(ids)*len(rows))
    print('Two-period forward checks on sequence starts',3*len(rows)*(len(ids) if n==9 else 5))


def long_clock(dest):
    # Additional control, after seeing the results on the original nine-switch tests.
    # Apply the first two of the large table's tests to this small catalogue.
    qs,_=saved(9)
    ids=groups(9)
    src=make(qs,ids)
    tests=sorted(saved(401)[1],reverse=True)[:2]
    intervals=[]
    ordered=[]
    for p in tests:
        times=clock(p)
        T=len(times)
        record=[]
        for i,g in enumerate(ids):
            ans=hits(src[g],p,times)
            (u,j),=ans
            if i<5:assert ans==forward(src[g],p,T)
            record.append((u,j))
        intervals.append([T]+[j for u,j in record])
        ordered.append([T]+[3*j+u for u,j in record])
        print('Long control on nine switches',p,T)
    for tag,rows in [('times',intervals),('ordered',ordered)]:
        write('9-one-'+tag+'.txt',rows[:1],dest)
        write('9-two-'+tag+'.txt',rows,dest)


if __name__=='__main__':
    dest=Path(sys.argv[1])
    for n in [9,401]:collect(n,dest)
    long_clock(dest)
