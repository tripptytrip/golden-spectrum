"""Independent exact optimizer using literal report sets, plus the input collision."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv,json,sys

def explicit(rows):
    n=len(rows[0])
    versions=[]
    for word in rows:
        for i,j in product(range(-1,n),repeat=2):
            if i==j and i!=-1:continue
            versions.append(''.join('?' if k==j else str(1-int(v)) if k==i else v
                                    for k,v in enumerate(word)))
    size=n*n+n+1
    assert len(versions)==len(set(versions))==size*len(rows)
    root=(1<<len(versions))-1
    tests=[tuple(sum(1<<i for i,w in enumerate(versions) if w[j]==v) for v in '01?')
           for j in range(n)]
    @lru_cache(None)
    def V(pool,unasked):
        if not pool or ((pool&-pool).bit_length()-1)//size==(pool.bit_length()-1)//size:
            return 0
        return min(choices(pool,unasked).values())
    def choices(pool,unasked):
        return {j+1:pool.bit_count()+sum(V(pool&m,unasked^(1<<j)) for m in answers)
                for j,answers in enumerate(tests) if unasked>>j&1}
    return root,(1<<n)-1,tests,V,choices

def validate(base):
    panel=json.loads((base/"panels.json").read_text())["evaluation"]
    with (base/"scores.csv").open() as f:
        target={r["bank"]:int(r["cost"]) for r in csv.DictReader(f) if r["method"]=="oracle"}
    for name in ["cooler","random01","random11","plane"]:
        rows=panel[name]
        S,U,tests,V,options=explicit(rows)
        v=V(S,U)
        assert v==target[name]
        print(name,S.bit_count(),"records, optimum total",v)
        if name=="random01":
            live=S&tests[2][1]&tests[6][1]
            act=options(live,U^4^64)
            assert live.bit_count()==173 and min(act,key=act.get)==8 and act[8]==514
            assert act[6]==520 and all(v>514 for j,v in act.items() if j!=8)
            print("Questions 3 and 7 both yes,",live.bit_count(),"reports remain")
            print("Next question and exact total cost",act)
        if name=="random11":
            live=S&tests[9][2]
            act=options(live,U^512)
            assert live.bit_count()==70 and act[1]==328 and act[8]==322
            assert all(z>322 for j,z in act.items() if j!=8)
            print("Question 10 gives a gap,",live.bit_count(),"reports remain")
            print("Next question and exact total cost",act)
        V.cache_clear()
    from core import Bank,features,successor,members,Follow
    rows=panel["random01"]
    b=Bank(rows)
    s=b.root
    for j in (2,6):s=successor(s,j,b.tests[j])[1]
    assert s==(955,9,22,1)
    js=list(members(s[0]))
    i,j=js.index(5),js.index(7)
    raw=features(b,s)
    assert raw[i]==raw[j] and len(raw[i])==36
    ext=Follow(b).inputs(s)
    assert ext[i]!=ext[j] and ext[i][:36]==ext[j][:36]
    print("Questions 6 and 8 agree on all 36 inputs. Their six further inputs are")
    for k in (i,j):
        print(js[k]+1,*[round(v,6) for v in ext[k][36:]])

    b=Bank(panel["random11"])
    t=successor(b.root,9,b.tests[9])[2]
    X=Follow(b).inputs(t)
    assert len(X[0])==42 and X[0]==X[7]
    print("On random11, questions 1 and 8 agree on all 42 inputs.")

if __name__=="__main__":
    validate(Path(sys.argv[1]))
