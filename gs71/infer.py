"""Run the fixed GS70 readers on unnamed positions and test arbitrary pair sums."""
from pathlib import Path
from itertools import combinations
from collections import defaultdict
import sys,subprocess,json
from single import candidates,prune
from recover import graph

def near(v,T):
    return min(v%T,(-v)%T)<=1

def cloud(data):
    # All partitions of four distinct IDs into two unordered pairs.
    T,j=data[0]
    sums=defaultdict(list)
    kept=set()
    for c,d in combinations(range(len(j)),2):
        v=(j[c]+j[d])%T
        for u in (v-1,v,v+1):
            for a,b in sums[u%T]:
                if len({a,b,c,d})==4:
                    kept.add((a,b,c,d))
        sums[v].append((c,d))
    count=[len(kept)]
    for T,j in data[1:]:
        kept={e for e in kept if near(j[e[0]]+j[e[1]]-j[e[2]]-j[e[3]],T)}
        count.append(len(kept))
    return dict(count=count,relations=sorted(kept))

def read(file):
    rows=[]
    for line in file.read_text().splitlines():
        T,*j=map(int,line.split())
        assert len(j)==384 and all(0<=x<T for x in j)
        rows.append((T,j))
    return rows

def read_cube(rows,tmp):
    singles=[]
    common=[]
    with (tmp/'grid').open('w') as out:
        for T,j in rows:
            print(T,*j[:256],file=out)
            n,edges=candidates(T,j[:256])
            seq,kept=prune(edges)
            masks=graph(kept) if len(kept)==1152 else []
            singles.append(dict(offsets=n,seq=seq,masks=masks))
            common.append(kept)
    joins=[]
    for size in (2,6):
        seq,kept=prune(set.intersection(*common[:size]))
        joins.append(dict(seq=seq,masks=graph(kept) if len(kept)==1152 else []))
    proc=subprocess.run([tmp/'four','times',tmp/'grid',tmp/'final'],check=True,
                        text=True,capture_output=True)
    hist=[list(map(int,line.split())) for line in proc.stdout.splitlines()]
    assert [r[0] for r in hist]==list(range(2,7))
    graphs={}
    for line in (tmp/'final.edges').read_text().splitlines():
        n,*e=map(int,line.split())
        graphs[str(n)]=graph(set(e))
    return dict(single=singles,joins=joins,hist=hist,graphs=graphs)

def points(rows):
    orig=cloud([(T,j[256:320]) for T,j in rows])
    new=cloud([(T,j[320:]) for T,j in rows])
    diff=set(orig['relations'])^set(new['relations'])
    candidates=sorted(set.intersection(*(set(e) for e in diff))) if diff else []
    return dict(orig=orig,new=new,changed=candidates)

if __name__=='__main__':
    tmp=Path(sys.argv[1])
    report={}
    for name in sys.argv[2:]:
        rows=read(tmp/(name+'.txt'))
        r=read_cube(rows,tmp)
        r.update(points(rows))
        report[name]=r
        print(name,[s['seq'][-1] for s in r['single']],[s['seq'] for s in r['joins']],
              r['hist'],r['orig']['count'],r['new']['count'],r['changed'],flush=True)
    (tmp/'reads.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
