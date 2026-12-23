"""Reconstruct the held-out trials from scratch and score the saved actions."""
from pathlib import Path
from itertools import product,combinations
from collections import Counter
import csv,json,sys
from audit import archive

def reconstruct(s,key):
    t=s['t']
    def encode(bits):
        x=''.join(bits[i] for i in s['perm'])
        return format(int(x,2)^s['flip'],'0%db'%(2*t))
    pair=[[],[]]
    if key=='base':
        for word in product('01',repeat=t):
            pair[word.count('1')%2].append(encode(''.join(x+x for x in word)))
        return pair
    common,parity=map(int,key)
    endpoints=['00','10','01']
    shared=endpoints.pop(common)
    for bits in product('01',repeat=t-1):
        sign=bits.count('1')%2
        base=''.join(x+x for x in bits)
        for side in (0,1):
            a,b=endpoints[sign^side]
            pair[side].append(encode(a+base+b))
        if sign==parity:
            mid=list(base)
            for j in s['split']:mid[2*j+1]=str(1-int(mid[2*j+1]))
            for rows in pair:rows.append(encode(shared[0]+''.join(mid)+shared[1]))
    return pair

def assess(s,key,view,calls):
    d=2*s['t']
    h1,h2=[archive(r) for r in reconstruct(s,key)]
    assert len(h1)==len(h2)==view['n']
    cache={}
    def val(g):
        g=tuple(g)
        if g not in cache:
            m=sum(1<<(d-j) for j in g if j)
            cache[g]=tuple(len(h)-2*sum((x&m).bit_count()&1 for x in h) for h in (h1,h2))
        return cache[g]
    # Every renamed layout has the same low counts within its entire class.
    # Compute them directly for one representative, and check each actual
    # triple bit and final measurement on both sides of every trial below.
    if key in ('00','base'):
        for g,observed in zip(combinations(range(d+1),2),view['values'],strict=True):
            assert val(g)==(observed,observed)
    regular=key=='base'
    label=lambda x:s['perm'].index(x)+1
    a,b=label(0),label(d-1)
    middle=[[label(i),label(i+1)] for i in range(0 if regular else 1,d-1,2)]
    role='base' if regular else ['both','last','first'][int(key[0])]
    good={'base':set(),'both':{a,b},'last':{b},'first':{a}}[role]
    choices={}
    if not regular:
        for endpoint in [a,b]:
            for j in s['split']:
                choices[tuple(sorted([endpoint,*middle[j]]))]=endpoint
    for _,side,src,goal,prior,result in calls:
        observed=set()
        def probe(g,bit):
            z=val(g)
            assert z[0]==z[1] and int(z[0]>0)==bit
            if tuple(g) in choices:observed.add(choices[tuple(g)])
        for g,bit in prior:probe(g,bit)
        def needs():
            if regular or observed-good or len(observed)==2:return set()
            if observed and not goal:return set()
            return {a,b}-observed
        start=len(needs()) if goal else int(bool(needs()))
        for g,bit,number in result['trace']:
            assert tuple(g) in choices and choices[tuple(g)] in needs()
            assert number==len(needs())*len(s['split'])
            probe(g,bit)
        assert not needs()
        known=good if observed-good or regular else observed
        expect=middle+([list(known)] if not regular else [])
        sort=lambda blocks:sorted(sorted(g) for g in blocks)
        assert sort(expect)==sort(result['blocks'])
        assert (not goal or known==good)
        pick=result['pick']
        assert pick==sorted(min(x) for x in result['blocks'])
        first,second=val(pick)
        assert first*second<0
        yield [key,role,side,src,goal,start,len(result['trace']),
               ' '.join(map(str,pick)),first,second]

def run(base,out):
    tally=Counter()
    trials=0
    with (out/'results.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('layout order split task role side prior all optimal_bound queries group A B'.split())
        for idx,line in enumerate((base/'decisions.jsonl').read_text().splitlines()):
            obj=json.loads(line)
            spec=obj['spec']
            t=spec['t']
            codes=sorted({c[0] for c in obj['calls']})
            assert codes==(['base'] if spec['kind']=='ordinary' else ['00','01','10','11','20','21'])
            for code in codes:
                calls=[c for c in obj['calls'] if c[0]==code]
                for row in assess(spec,code,obj['view'],calls):
                    writer.writerow([idx,t,len(spec['split']),*row])
                    if idx==0:continue
                    trials+=1
                    _,role,_,src,goal,cost,asked,*_=row
                    assert asked<=cost
                    tally[src,goal,cost,asked]+=1
                    tally[t,'all']+=1
                    if asked==0:tally['stop']+=1
                    if src=='empty' and not goal:tally['tasks',t]+=1
    print('Transfer layouts',idx,'paired tasks',sum(tally['tasks',t] for t in (6,7,8)))
    print('All transfer decisions checked',trials,'stop now',tally['stop'],'ask',trials-tally['stop'])
    for t in (6,7,8):print('Order',t,'tasks',tally['tasks',t],'decisions',tally[t,'all'])
    print('Source, goal, initial worst-case budget, realised extra readings, frequency')
    for k,v in sorted((k,v) for k,v in tally.items() if len(k)==4 and isinstance(k,tuple)):
        print(k[0],['one','all'][k[1]],k[2],k[3],v)
    print('All chosen triples attain the optimal worst-case budget. All final selections and claimed families agree.')

if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
