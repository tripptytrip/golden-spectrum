"""Follow-up check independent of block generation. All clean distance-three
tables of sizes 4, 5 and 6 on six named binary questions."""
from itertools import combinations,product
from collections import Counter,defaultdict
from pathlib import Path
import sys,json
from select_group import propose

def tables():
    after=[sum(1<<y for y in range(x+1,64) if (x^y).bit_count()>=3) for x in range(64)]
    def more(current,available):
        if len(current)>=4:yield current
        if len(current)==6:return
        while available:
            b=available&-available
            available-=b
            j=b.bit_length()-1
            yield from more(current+(j,),available&after[j])
    yield from more((),(1<<64)-1)

def run(weights):
    edges=list(combinations(range(7),2))
    triples=list(combinations(range(1,7),3))
    def mask(group):return sum(1<<(6-j) for j in group if j)
    def signs(g):return [1-2*((x&mask(g)).bit_count()%2) for x in range(64)]
    # Sweep signs are the clean signed sums times 5, 3 and 1.
    features=[signs(g) for g in edges+triples]
    fibres=defaultdict(list)
    sizes=Counter()
    for rows in tables():
        sizes[len(rows)]+=1
        vector=tuple(sum(col[x] for x in rows) for col in features)
        fibres[len(rows),vector[:21]].append(vector[21:])
    for k in range(4,7):
        freq=Counter()
        pairs=hits=exact=bit=no_common=0
        for (size,vector),members in fibres.items():
            if size!=k:continue
            freq[len(members)]+=1
            if len(members)==1:continue
            u=[m*(3 if i else 5) for (i,j),m in zip(edges,vector)]
            p=propose(dict(n=7*k,d=6,sums=u),weights)
            offered=set()
            if len(p['pick'])==3:
                offered={tuple(sorted(g)) for g in product(*p['blocks'])}
            pick=tuple(p['pick'])
            common=set(triples)
            for a,b in combinations(members,2):
                informative={g for g,x,y in zip(triples,a,b) if x!=y}
                assert informative
                common&=informative
                pairs+=1
                exact+=int(offered==informative)
                if pick in informative:
                    hits+=1
                    j=triples.index(pick)
                    bit+=int(a[j]*b[j]<0)
            if not common:no_common+=1
        assert sum(h*n for h,n in freq.items())==sizes[k]
        if k<6:assert max(freq)<=2 and pairs==hits==exact==bit
        print('K',k,'tables',sizes[k],'fibre sizes',sorted(freq.items()))
        print('Unordered matched pairs',pairs,'hit',hits,'exact',exact,'opposite signs',bit)
        print('Ambiguous fibres without any common distinguishing triple',no_common)
    print('Total clean tables',sum(sizes.values()))

if __name__=='__main__':run(json.loads(Path(sys.argv[1]).read_text()))
