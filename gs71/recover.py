"""Read the small folded cube from the pairs that survived.
Only four.cpp input and output formats are used. Source masks are scored separately.
"""
from collections import deque
from pathlib import Path
from math import comb
import json,sys


def graph(edges):
    neighbours=[set() for _ in range(256)]
    assert len(edges)==1152
    for x in edges:
        i,j=divmod(x,256)
        assert i>j
        neighbours[i].add(j)
        neighbours[j].add(i)
    assert all(len(v)==9 for v in neighbours)
    def bfs(t):
        q=deque([t])
        d=[-1]*256
        d[t]=0
        while q:
            u=q.popleft()
            for v in neighbours[u]:
                if d[v]<0:
                    d[v]=d[u]+1
                    q.append(v)
        assert all(0<=t<=4 for t in d)
        return d
    dist=bfs(0)
    near=[bfs(i) for i in sorted(neighbours[0])]
    result=[sum(1<<k for k,d in enumerate(near) if d[g]<dist[g]) for g in range(256)]
    assert len(set(result))==256 and all(x.bit_count()<=4 for x in result)
    for i,x in enumerate(result):
        for j,y in enumerate(result):
            assert (((x^y).bit_count() in (1,8))==(j in neighbours[i]))
    return result


def read(prefix,records):
    out={}
    for path in sorted(records.glob('*.hist')):
        name=path.stem
        data=[list(map(int,r.split())) for r in path.read_text().splitlines()]
        f=prefix/(name+'.rel')
        if name.startswith('9-'):
            rows=[list(map(int,s.split())) for s in Path(str(f)+'.edges').read_text().splitlines()]
            assert [r[0] for r in rows]==[k for k,total,e in data if e==1152]
            if rows:
                k,*edges=rows[0]
                assert all(v[1:]==edges for v in rows)
                out[name]={'at':k,'edges':edges,'masks':graph(edges)}
            else:out[name]=None
        else:
            rels=sorted(list(map(int,line.split())) for line in f.read_text().splitlines())
            assert len(rels)==data[-1][1]
            out[name]={'at':next(k for k,count in data if count==len(rels)),'equations':rels}
    return out


def report(records,out):
    total=sum(comb(8,r)*(2**(r-1)+2**(8-r)-2) for r in range(1,9))*256//12
    print('Complete nine-switch grid. True four-group supports',total)
    print('Data, first exact neighbour graph, first exact equation count')
    for name,item in sorted(out.items()):
        lst=[list(map(int,s.split())) for s in (records/(name+'.hist')).read_text().splitlines()]
        assert all(a[1]>=b[1] for a,b in zip(lst,lst[1:]))
        if name.startswith('9-'):
            assert lst[-1][1]>=total
            pair=next((k for k,c,e in lst if e==1152),None)
            assert pair==(item and item['at'])
            if item:assert item['masks']==graph(item['edges'])
            print(name,pair,next((k for k,c,e in lst if c==total),None))
        else:
            print(name,'short equations only',item['at'],len(item['equations']))


if __name__=='__main__':
    records,target=map(Path,sys.argv[1:3])
    if len(sys.argv)>3:
        out=read(Path(sys.argv[3]),records)
        target.write_text(json.dumps(out,separators=(',',':'),sort_keys=True)+'\n')
    else:out=json.loads(target.read_text())
    report(records,out)
