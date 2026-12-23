"""Two routes to an early diagnosis, a counterfactual pair and binary identification limits."""
from itertools import combinations,product
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import gzip,json,sys
from reference import examples,reference
from score import panel,read,models,predictor,tree,play

def audit(words,mask=()):
    """Independent optimum by remaining records. A blocked stop must pay for one extra answer."""
    labels=examples(words)
    def ask(pool,cols,j):
        rest=cols.replace(j,"")
        return len(pool)+sum(cost(tuple(w for w in pool if w[int(j)-1]==v),rest) for v in "01")
    @lru_cache(None)
    def cost(pool,cols):
        if not pool:return 0
        if len({labels[w] for w in pool})==1:
            used="".join(x for x in "123456789" if x not in cols)
            return len(pool) if used in mask else 0
        return min(ask(pool,cols,j) for j in cols)
    ans=[ask(tuple(labels),"123456789",j) for j in "123456789"]
    cost.cache_clear()
    return ans

def quick_stops(words):
    out=[]
    labels=examples(words)
    for d in range(1,4):
        for cols in combinations(range(9),d):
            groups=defaultdict(list)
            for r,w in labels.items():
                groups["".join(r[j] for j in cols)].append(w)
            for v,ys in groups.items():
                if len(set(ys))==1:
                    out.append(("".join(str(i+1) for i in cols),v,len(ys),ys[0]))
    return out

def replay(rec,mask=()):
    choose,logits=predictor(rec['weights'])
    groups=examples(rec['centers'])
    q=choose("."*9)
    t=tree(choose,groups)
    paths=Counter("".join(map(str,play(t,w)[1])) for w in groups)
    extras=sum(n for path,n in paths.items() if "".join(sorted(path)) in mask)
    early=sorted((path,n) for path,n in paths.items() if len(path)==3)
    assert q+1==rec['first']
    assert t['cost']==rec.get('training_cost',rec.get('unrestricted_cost'))
    assert all(play(t,w)[0]==g for w,g in groups.items())
    v=logits("."*9)
    return q+1,t['cost']+extras,early,(1 if v[0]>v[7] else 8 if v[0]<v[7] else 0)

def witness(k):
    a=panel(k)
    assert a[0]=="100111001"
    b=["100111101"]+a[1:]
    table=[w+y[-1] for w,y in zip(b,k['table'])]
    assert min((int(x,2)^int(y,2)).bit_count() for x,y in combinations(table,2))>=4
    return a,b

def radius_limits(a,b):
    A=set(examples(a))
    B=set(examples(b))
    hist=Counter()
    for x in range(512):
        s=f"{x:09b}"
        ball=set(examples([s]))
        if s not in a:hist[len(A&ball)]+=1
    assert hist=={0:231,2:234,4:39,6:1}
    assert len(A)==len(B)==70 and len(A&B)==62
    print("Outsider overlap with archive",sorted(hist.items()))
    print("Alternative differs at A7. Shared",len(A&B),"original only",*sorted(A-B),"other only",*sorted(B-A))
    for m in range(1,7):
        def trade(side):
            return ["".join(str(i)*2 for i in u)+str((sum(u)+side)%2) for u in product(range(2),repeat=m)]
        x,y=trade(0),trade(1)
        assert not set(x)&set(y)
        xx,yy=examples(x),examples(y)
        assert xx.keys()==yy.keys()
        z="0"*(2*m+1)
        h="1"+z[1:]
        assert xx[z]==xx[h] and yy[z]!=yy[h]
        for w in (x,y):
            ext=[v+v[-1] for v in w]
            assert min((int(i,2)^int(j,2)).bit_count() for i,j in combinations(ext,2))>=4
        print("Equal archive",2*m+1,"bits",len(x),"per side",len(xx),"reports")

def frozen(path):
    with gzip.open(path,"rt") as f:return [json.loads(x) for x in f]

def main(folder):
    k=read(folder/"key.json")["original"]
    a,b=witness(k)
    radius_limits(a,b)
    print("Original pure transcripts through depth three",quick_stops(a))
    assert quick_stops(a)==[('259','110',1,a[-1]),('278','000',7,a[0]),('578','100',7,a[0]),('579','100',1,a[0])]
    runs=[r for r in models(folder) if r['name']=='original' and r['mode']=='greedy']
    interventions=frozen(folder/"interventions.jsonl.gz")
    assert len(interventions)==9
    for mask in ([],["278"],["578"],["278","578"]):
        opt=audit(a,mask)
        if not mask:assert opt==reference(a)[0]
        print("Unavailable early stops",mask,"optima",*opt)
        trials=[r for r in interventions if r['suppressed']==mask] if mask else runs
        assert [r['seed'] for r in trials]==[17,49,83]
        for r in trials:
            assert set(r['centers'])==set(a)
            first,actual,early,better=replay(r,mask)
            print(" ",r["seed"],"first",first,"requests",actual,"three-answer paths before surcharge",early,"preferred in pair",better)
            assert actual>=opt[first-1]
    alt=audit(b)
    assert alt==reference(b)[0]
    print("Alternative pure transcripts through depth three",quick_stops(b))
    print("Alternative optima",*alt)
    alternative=frozen(folder/"alternative.jsonl.gz")
    assert len(alternative)==6
    for r in alternative:
        assert set(r["centers"])==set(b)
        first,actual,early,better=replay(r)
        assert actual>=alt[first-1]
        print(" ",r['mode'],r["seed"],"first",first,"requests",actual,"preferred in pair",better)

if __name__=="__main__":
    if len(sys.argv)==3:
        a,b=witness(read(Path(sys.argv[1])/"key.json")["original"])
        Path(sys.argv[2]).write_text(json.dumps({"original":sorted(examples(b))})+"\n")
    else:main(Path(sys.argv[1]))
