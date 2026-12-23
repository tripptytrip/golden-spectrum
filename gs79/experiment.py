"""Build low-order inputs, then score committed proposals in a separate invocation."""
from itertools import combinations
from collections import Counter
from random import Random
from pathlib import Path
from math import comb,prod
import csv,json,sys
from panels import low,sample,design,sweep,columns,signed
from select_group import propose

def known():
    # GS78, page 7. These three examples predate the training design.
    for t,blocks,common in [
        (4,[1,2,2,3],[166,485,431,107,137,83]),
        (5,[1,2,2,2,2],[717,559,327,177,283,951,881]),
        (6,[1,2,2,2,2,2],[421,351,3575,885,2539,2331,1831])]:
        d=sum(blocks)+1
        yield 'GS78',t,design(blocks,1,common,list(range(d)),0)

def signature(case):
    d,rows,_=case
    return d,tuple(sorted(tuple(sorted(Counter((x^y).bit_count() for x,y in combinations(s,2)).items())) for s in rows))

def boundary():
    # Single column, five duplicates, then a constant. Swap single and constant.
    extra=[]
    for i in range(32):
        if i.bit_count()%2==0:
            extra.append(int('0'+''.join('10' if i>>j&1 else '01' for j in range(5))+'1',2))
    for perm in (list(range(12)),[11]+list(range(1,11))+[0]):
        yield 'boundary',6,design([1,2,2,2,2,2],1,extra,perm,0)

def cases():
    fixed=list(known())
    yield from fixed
    rng=Random(790602)
    for _ in range(256):
        perm=rng.sample(range(12),12)
        yield 'rename',6,design([1]+[2]*5,1,[421,351,3575,885,2539,2331,1831],perm,rng.getrandbits(12))
    rng=Random(790506)
    seen={signature(case) for _,_,case in fixed}
    for t in range(5,9):
        for i in range(64):
            while True:
                a=sample(rng,t,i%(1<<(t-2)))
                if a[0]>12 or signature(a) not in seen:break
            yield 'transfer',t,a
    yield from boundary()

def inputs(path):
    with path.open('w') as f:
        for name,t,(d,rows,labels) in cases():
            a,b=(low(sweep(side,d),d) for side in rows)
            assert a==b
            print(json.dumps(a,separators=(',',':')),file=f)

def correct(p,labels):
    return (sorted(p['skip'])==[j for j,x in enumerate(labels,1) if x==-1] and
            sorted(sorted(g) for g in p['blocks'])==sorted([j for j,x in enumerate(labels,1) if x==y]
                for y in sorted(set(labels)-{-1})))

def hit(pick,labels,t):
    return len(pick)==t and {labels[j-1] for j in pick}==set(range(t))

def score(out):
    weights=json.loads((out/'weights.json').read_text())
    views=list(map(json.loads,(out/'low.jsonl').read_text().splitlines()))
    guesses=list(map(json.loads,(out/'proposals.jsonl').read_text().splitlines()))
    totals=Counter()
    boundary_views=[]
    bench=[]
    for idx,((name,t,(d,rows,labels)),v,p) in enumerate(zip(cases(),views,guesses,strict=True)):
        archives=[sweep(x,d) for x in rows]
        assert v==low(archives[0],d)==low(archives[1],d) and p==propose(v,weights)
        k=len(rows[0])
        pick=p['pick']
        trials=int(len(pick)==t)
        # One archive request on each side only when the proposed size is right.
        values=([signed(columns(h,d),len(h),pick) for h in archives] if trials else [None,None])
        success=int(values[0]!=values[1])
        exact=int(correct(p,labels))
        assert success==hit(pick,labels,t)
        pair_reads=sum(i>0 for i,j,_ in p['trace'])
        assert len(p['trace'])==d+pair_reads==len({(i,j) for i,j,_ in p['trace']})
        if name=='boundary':boundary_views.append(v)
        if name in ('GS78','boundary'):
            print(name,t,'K',k,'blocks',p['blocks'],'skip',p['skip'],'pick',pick,'values',values,
                  'reads',d,'+',pair_reads,'+ queries per side',trials)
        controls=[int(hit(list(range(1,t+1)),labels,t))]
        for weights0,erase in [(weights,1),(weights,2),([[0,0,-2,-1],[0,0,2,-1]],None)]:
            ctrl=propose(v,weights0,erase)
            controls.append(int(hit(ctrl['pick'],labels,t)))
        # Controls scored by the planted structure. No further high-order queries.
        count=prod(labels.count(x) for x in range(t))
        bench.append([idx,name,t,d,k,comb(d,t),count,d,pair_reads,trials,
                      ' '.join(map(str,pick)),*values,success,exact,*controls])
        for tag,n in zip(['panels','one','all','first','noSingles','noPairs','half','queries'],
                         [1,success,exact,*controls,trials]):
            totals[name,t,tag]+=n
    assert len(boundary_views)==2 and boundary_views[0]==boundary_views[1]
    with (out/'results.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('id type order width K groups useful singles pairs queries_per_side pick signed_A signed_B hit exact_partition first erase_singles erase_pairs half'.split())
        writer.writerows(bench)
    keys=['panels','one','all','first','noSingles','noPairs','half','queries']
    print('Cohort, order,',' '.join(keys))
    for name,t in sorted({(name,t) for name,t,q in totals}):
        print(name,t,*(totals[name,t,q] for q in keys))
    extra=[b for b in bench if b[1]=='transfer']
    print('Transfer width range',min(b[3] for b in extra),max(b[3] for b in extra),
          'K range',min(b[4] for b in extra),max(b[4] for b in extra))
    print('Transfer group counts',sum(b[5] for b in extra),'useful',sum(b[6] for b in extra))
    print('Random one-pick probabilities on GS78',32/924,'expected position',925/33)

if __name__=='__main__':
    dest=Path(sys.argv[2])
    if sys.argv[1]=='prepare':inputs(dest/'low.jsonl')
    elif sys.argv[1]=='score':score(dest)
    else:raise SystemExit('prepare or score')
