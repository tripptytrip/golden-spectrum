"""Interventions, a one-cell alternative and a panel outside the promise."""
from itertools import combinations,product
from collections import Counter
from pathlib import Path
from audit import archive,histogram,case,signed
from network import features,run,polarity
import sys,json

def controls(base):
    w=json.loads((base/'weights.json').read_text())
    totals=Counter()
    for index,line in enumerate((base/'decisions.jsonl').read_text().splitlines()):
        obj=json.loads(line)
        v,s=obj['view'],obj['spec']
        if not index or s['kind']=='ordinary':continue
        f=features(v)
        a,b=s['perm'].index(0)+1,s['perm'].index(v['d']-1)+1
        for key,side,source,whole,prior,pred in obj['calls']:
            if source!='empty':continue
            label=int(key[0])
            good=[{a,b},{b},{a}][label]
            def eligible(p):
                return set(sum(p['blocks'],[]))&{a,b}
            def valid(p):
                return eligible(p)==good if whole else not (set(p['pick'])&{a,b})-good
            blind=run(v,w,lambda g:int(not polarity(f,g)),bool(whole))
            goal0=run(v,w,lambda g:pred['trace'][0][1],False)
            assert goal0['trace'][0]==pred['trace'][0]
            for name,ok in [('network',valid(pred)),('fixed',({min(a,b)}==good if whole else min(a,b) in good)),
                            ('fixed feedback',valid(blind)),('erased goal',valid(goal0))]:
                totals[name,whole]+=int(ok)
            totals['tasks',whole]+=1
    for name in ('tasks','network','fixed','fixed feedback','erased goal'):
        print(name,'one and all',totals[name,0],totals[name,1])

def cell_counts():
    from panels import layout,systems,history
    n=0
    for t in range(4,10):
        d=2*t
        L=1<<(t-2)
        for r in range(2,t):
            for code,pair in systems(layout(t,range(r))):
                for rows in pair:
                    h=history(rows,d)
                    triple=histogram(h,d,(1,2,3))[0]
                    four=histogram(h,d,(1,2,3,d))[1]
                    j=int(code[0])
                    assert triple==[d+1,2*d-4,d+1][j]*(L//2)
                    assert four==[d-3,d-2,3][j]*(L//2)
                    n+=1
    print('Cell formulas checked on',n,'archives from orders 4 through 9')

def outside(base):
    # In this unrelated single table the discordant pairs are distributed
    # across three slices. No two slices have the same within-pair signs.
    owners=[0,0,1,1,2]
    rows=[]
    for j,(a,b) in enumerate(['00','10','01']):
        for v in product('01',repeat=5):
            if v.count('1')%2:continue
            mid=''.join(x+str(int(x)^(owners[i]==j)) for i,x in enumerate(v))
            rows.append(a+mid+b)
    h=archive(rows)
    v=json.loads((base/'decisions.jsonl').read_text().splitlines()[0])['view']
    assert [signed(histogram(h,12,[x for x in g if x])) for g in combinations(range(13),2)]==v['values']
    actual=archive(next(case('00')))
    seen=[(1,2,3),(2,3,12)]
    assert all(histogram(h,12,g)==histogram(actual,12,g) for g in seen)
    diff=[g for g in combinations(range(1,13),3) if histogram(h,12,g)!=histogram(actual,12,g)]
    assert diff
    print('Outside promise. Same 78 inputs and both queried triples as case 00. Different triples',len(diff),'first',diff[0])

if __name__=='__main__':
    base=Path(sys.argv[1])
    controls(base)
    cell_counts()
    outside(base)
