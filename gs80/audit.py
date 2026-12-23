"""Independent target audit using raw histogram cells and elementary decision trees."""
from collections import Counter,defaultdict
from itertools import combinations,product
from pathlib import Path
from functools import lru_cache
from math import comb
import sys,json,csv
from network import decide,features

def case(key):
    # Explicit target generation, independent of the training generator.
    const,extra=map(int,key)
    parts=['00','10','01']
    shared=parts.pop(const)
    for side in (0,1):
        rows=[]
        for w in product('01',repeat=5):
            a,b=parts[w.count('1')%2^side]
            rows.append(a+''.join(x+x for x in w)+b)
            if w.count('1')%2==extra:
                rows.append(shared[0]+''.join(x+str(1-int(x)) for x in w)+shared[1])
        assert len(rows)==48
        yield sorted(rows)

def archive(rows):
    d=len(rows[0])
    h=[]
    for x in rows:
        h.append(int(x,2))
        for j,c in enumerate(x):
            h.append(int(x[:j]+str(1-int(c))+x[j+1:],2))
    assert len(set(h))==len(rows)*(1+d)==len(h)
    return sorted(h)

def histogram(history,d,g):
    mask=sum(1<<(d-j) for j in g)
    return Counter(x&mask for x in history)

def signed(hist):return sum((-1)**x.bit_count()*n for x,n in hist.items())

def inspect(view):
    counts={}
    families={}
    cell={}
    pair=Counter()
    for tag in ['00','01','10','11','20','21']:
        a,b=map(archive,case(tag))
        support=set()
        for t in range(1,7):
            for g in combinations(range(1,13),t):
                ha,hb=[histogram(h,12,g) for h in (a,b)]
                if t<6:assert ha==hb
                if t==6:
                    if ha!=hb:
                        support.add(g)
                        assert signed(ha)*signed(hb)<0
                    continue
                if t<=2:
                    raw=view['values'][list(combinations(range(13),2)).index(g if t==2 else (0,)+g)]
                    assert signed(ha)==raw
                if t in (3,4):
                    if t==3:counts.setdefault(g,{})[tag]=signed(ha)
                    cell.setdefault(g,{})[tag]=ha
        families[tag]=support
        pair[len(support)]+=1
    print('Target archives',12,'matched pairs',6,'lower histograms per pair',sum(comb(12,r) for r in range(1,6)))
    print('Family sizes and frequencies',sorted(pair.items()))
    assert families['10'].isdisjoint(families['20'])
    assert families['00']==families['10']|families['20']
    assert all(families[j+'0']==families[j+'1'] for j in '012')
    return families,counts,cell

def cell_audit(families,cell,out):
    counts=Counter()
    examples=[]
    for g,data in cell.items():
        groups=list(data)
        def suff(f):
            return all(f(a)!=f(b) or families[a]==families[b] for a,b in combinations(groups,2))
        counts[len(g),'hist']+=suff(lambda a:data[a])
        for bits in product('01',repeat=len(g)):
            value=sum((int(q)<<(12-j)) for q,j in zip(bits,g))
            def measure(a):return data[a][value]
            if suff(measure):
                counts[len(g),'cell']+=1
                examples.append([list(g),''.join(bits),*[measure(k) for k in ('00','10','20')]])
    for r in (3,4):
        print('Order',r,'full identifying histograms',counts[r,'hist'],'identifying cells',counts[r,'cell'])
    assert counts[3,'hist']==0
    print('First identifying cell and counts for both, last, first',examples[0])
    (out/'cells.json').write_text(json.dumps(examples,separators=(',',':'))+'\n')

def policy_audit(families,counts,view,w,out):
    tags=frozenset(families)
    bits={g:{k:int(z>0) for k,z in vals.items()} for g,vals in counts.items()}
    @lru_cache(None)
    def optimal(poss,all_sets):
        left=[families[k] for k in sorted(poss)]
        common=set.intersection(*left)
        if (all_sets and all(f==left[0] for f in left)) or (not all_sets and common):
            return 0,[],common
        costs={}
        for g,row in bits.items():
            a=frozenset(k for k in poss if row[k])
            if a and a!=poss:costs[g]=1+max(optimal(a,all_sets)[0],optimal(poss-a,all_sets)[0])
        c=min(costs.values())
        return c,[g for g,val in costs.items() if val==c],None
    f=features(view)
    tally=Counter()
    tested=0
    def check(seen,h,mode):
        nonlocal tested
        want,moves,common=optimal(h,mode)
        given,blocks=decide(f,w,seen,mode)
        assert given==moves
        if not given:assert {tuple(sorted(x)) for x in product(*blocks)}==common
        tested+=1
        return want
    with (out/'triples.csv').open('w') as file:
        c=csv.writer(file,lineterminator='\n')
        c.writerow(['questions','both','last_only','first_only','minimax_first_for_one','minimax_first_for_all'])
        for g,row in counts.items():
            c.writerow([' '.join(map(str,g)),row['00'],row['10'],row['20'],
                        int(g in optimal(tags,False)[1]),int(g in optimal(tags,True)[1])])
    for mode in (False,True):
        initial=check({},tags,mode)
        best=optimal(tags,mode)[1]
        print('Goal','all' if mode else 'one','worst case',initial,'optimal first triples',len(best),'first',best[0])
        assert initial==1+int(mode) and len(best)==10
        for g,row in bits.items():
            for val in set(row.values()):
                h=frozenset(k for k in tags if row[k]==val)
                cost=check({g:val},h,mode)
                tally[mode,cost]+=1
                for j in best:
                    if g==j:continue
                    for b in set(bits[j][k] for k in h):
                        p=frozenset(k for k in h if bits[j][k]==b)
                        check({g:val,j:b},p,mode)
    print('First observation states by mode and remaining budget',sorted(tally.items()))
    print('States checked including every first reading and selected continuations',tested)
    print('Optimal triples',optimal(tags,False)[1])
    print('Uniform first hit probability',len(best),'/',len(counts))

if __name__=='__main__':
    base,out=map(Path,sys.argv[1:3])
    view=json.loads((base/'decisions.jsonl').read_text().splitlines()[0])['view']
    w=json.loads((base/'weights.json').read_text())
    families,counts,cell=inspect(view)
    cell_audit(families,cell,out)
    policy_audit(families,counts,view,w,out)
