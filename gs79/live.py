"""Follow-up replay with a lazy server, a one-bit answer and exact opening costs."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json,sys
from select_group import propose
from audit import recount,reports

def win_cost(rows):
    # Optimal diagnostic cost for each first question. A pool contains the
    # reports in the current transcript, grouped by the condition that made them.
    records=reports([format(x,'012b') for x in rows])
    bits=[sum(((x>>(11-j))&1)<<i for i,x in enumerate(records)) for j in range(12)]
    def costs(mask,todo):
        return [mask.bit_count()+best(mask&bits[j],todo^(1<<j))+best(mask&~bits[j],todo^(1<<j))
                for j in range(12) if todo>>j&1]
    @lru_cache(None)
    def best(mask,todo):
        if not mask or ((mask&-mask).bit_length()-1)//13==(mask.bit_length()-1)//13:return 0
        return min(costs(mask,todo))
    result=costs((1<<len(records))-1,4095)
    best.cache_clear()
    return result

def odd_minority(history,g):
    mask=sum(1<<(12-j) for j in g if j)
    return 2*sum((w&mask).bit_count()%2==0 for w in history)>len(history)

def lazy(history):
    # Read signed counts straight from reports, without building a pair table.
    index=list(combinations(range(13),2))
    log=[]
    def read(i):
        a,b=index[i]
        mask=(1<<(12-b))|((1<<(12-a)) if a else 0)
        m=sum(1-2*((w&mask).bit_count()%2) for w in history)
        log.append([a,b,m])
        return m
    class Sums:
        def __getitem__(self,i):return read(i)
    def once(g):
        assert len(set(g))==len(g)==6 and all(1<=j<=12 for j in g)
        assert all(len(row)==3 for row in log)
        log.append(g)
        return odd_minority(history,g)
    return dict(d=12,n=len(history),sums=Sums()),log,once

def play(base):
    w=json.loads((base/'weights.json').read_text())
    proposal=json.loads((base/'proposals.jsonl').read_text().splitlines()[2])
    worlds=json.loads((base/'worlds.json').read_text())
    options={}
    for rows in worlds:
        cost=win_cost(rows)
        best=[j+1 for j,c in enumerate(cost) if c==min(cost)]
        # Predict the proposed bit for each explanation, without observing the chosen side.
        bit=odd_minority(reports([format(x,'012b') for x in rows]),proposal['pick'])
        assert bit not in options
        options[bit]=best
        print('Predicted even majority',int(bit),'opening costs',*cost,'optimal',best)
    assert set(options)=={True,False} and not set(options[True])&set(options[False])
    _,sides=recount([1]+[2]*5,[421,351,3575,885,2539,2331,1831])
    assert {tuple(sorted(int(r,2) for r in side)) for side in sides}==set(map(tuple,worlds))
    for tag,side in zip('AB',sides):
        evidence,log,ask=lazy(sorted(reports(side)))
        answer=propose(evidence,w)
        assert answer==proposal and log==answer['trace']
        bit=ask(answer['pick'])
        print('Archive',tag,'low calls',len(log)-1,'group',answer['pick'],'one bit',int(bit),
              'optimal openings',options[bit])
        assert len(log)==48 and options[bit]==([8] if tag=='A' else [1,5])

if __name__=='__main__':play(Path(sys.argv[1]))
