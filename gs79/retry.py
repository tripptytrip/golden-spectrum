"""Post-fit study using conditional counts on the most imbalanced columns."""
from itertools import combinations
from random import Random
from pathlib import Path
import csv,json,sys
from panels import sample,columns,signed,sweep
from experiment import known,boundary,correct,hit
from select_group import propose

def retry(n,d,read,t,weights):
    # The only observations come from read(). Before committing we cap the order at three.
    cache={():n//(d+1)}
    def moment(*js):
        g=tuple(sorted(j for j in js if j and js.count(j)%2))
        if g not in cache:
            assert len(g)<=3
            raw=read(g)
            denom=d+1-2*len(g)
            assert raw%denom==0
            cache[g]=raw//denom
        return cache[g]
    pairs=list(combinations(range(d+1),2))
    def propose_for(conditional):
        # The model's interface expects the sweep scale. Condition on a clean
        # column only after undoing the error weights, then restore this scale.
        class View:
            def __getitem__(self,i):
                a,b=pairs[i]
                return (d-3 if a else d-1)*conditional(a,b)
        return propose(dict(d=d,n=(d+1)*conditional(),sums=View()),weights)
    raw=propose_for(moment)
    log=[]
    if len(raw['pick'])==t:
        final=raw
    else:
        best=max(abs(moment(j)) for j in range(1,d+1))
        survivors={}
        for j in range(1,d+1):
            if abs(moment(j))!=best:continue
            for sign in [1,-1]:
                if sign*moment(j)<0:continue
                def conditional(*g):
                    return (moment(*g)+sign*moment(*g,j))//2
                guess=propose_for(conditional)
                log.append((j,sign,len(guess['pick'])))
                if len(guess['pick'])==t:
                    survivors[tuple(map(tuple,guess['blocks']))]=guess
        final=next(iter(survivors.values())) if len(survivors)==1 else None
    return raw,final,[sum(len(g)==q for g in cache) for q in (1,2,3)],log

def cases():
    yield next(known())
    yield from boundary()
    rng=Random(792108)
    for t in range(5,9):
        for i in range(64):
            m=1<<(t-2)
            yield 'heavy',t,sample(rng,t,m+i%m)

def run(base,out):
    weights=json.loads((base/'weights.json').read_text())
    trials=[]
    for idx,(name,t,(d,rows,labels)) in enumerate(cases()):
        histories=[sweep(x,d) for x in rows]
        A,B=(columns(h,d) for h in histories)
        n=len(histories[0])
        def read(g):
            assert len(g)<=3
            return signed(A,n,g)
        baseguess,final,reads,log=retry(n,d,read,t,weights)
        # Scoring starts here.
        pick=final['pick'] if final else []
        response=[signed(x,n,pick) for x in (A,B)] if final else [None,None]
        valid=int(response[0]!=response[1])
        assert valid==int(hit(pick,labels,t))
        stats=[int(len(baseguess['pick'])==t),int(hit(baseguess['pick'],labels,t)),
               int(bool(final)),valid,int(bool(final) and correct(final,labels))]
        trials.append([idx,name,t,d,len(rows[0]),*reads,*stats,' '.join(map(str,pick)),*response])
        if name!='heavy':
            print(name,'slices (column, sign, blocks)',log,'reads',reads,'pick',pick,'signed',response,'exact',stats[4])
    with (out/'retry.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id type order d K singles pairs triples initial_called initial_hit final_called final_hit exact pick signed_A signed_B'.split())
        w.writerows(trials)
    print('Heavy cohort only. Order, systems, initial calls, hits, final calls, hits, exact, retries, triple reads')
    for t in range(5,9):
        group=[r for r in trials if r[1]=='heavy' and r[2]==t]
        print(t,len(group),*(sum(r[j] for r in group) for j in range(8,13)),
              sum(bool(r[7]) for r in group),sum(r[7] for r in group))

if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
