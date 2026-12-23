"""Exactly enumerate seven-pattern explanations from two-column counts alone."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from math import comb
import sys,json

def signs(word):
    return [1]+[1-2*int(c) for c in word]

def outer(word):
    v=signs(word)
    return [[a*b for b in v] for a in v]

def total(words):
    matrices=[outer(w) for w in words]
    return [[sum(c) for c in zip(*rows)] for rows in zip(*matrices)]

def moments(obs):
    # The intercept is coordinate zero. Each entry uses at most two observed columns.
    G=total(obs)
    for i,row in enumerate(G):
        for j,x in enumerate(row):
            weight=10 if i==j else 8 if min(i,j)==0 else 6
            assert x%weight==0
            row[j]=x//weight
    return G

def rank(R):
    # Exact integer row reduction. No numerical rank tolerance.
    a=[row[:] for row in R]
    r=0
    for j in range(len(a[0])):
        pivot=next((i for i in range(r,len(a)) if a[i][j]),None)
        if pivot is None:continue
        a[r],a[pivot]=a[pivot],a[r]
        for i in range(r+1,len(a)):
            if a[i][j]:
                a[i]=[a[r][j]*x-a[i][j]*y for x,y in zip(a[i],a[r])]
        r+=1
    return r

def infer(G):
    assert G[0][0]==7
    candidates=[]
    for j in range(512):
        word=f"{j:09b}"
        R=[[a-b for a,b in zip(row,sub)] for row,sub in zip(G,outer(word))]
        if rank(R)<=6:candidates.append(word)
    solutions=[words for words in combinations(candidates,7) if total(words)==G]
    return candidates,solutions

def project(words,indices):
    return Counter("".join(w[i] for i in indices) for w in words)

def parity_swap(words):
    # A,C,D,E are exactly the patterns with fourth and ninth bits both one.
    return [w[:5]+w[6]+w[5]+w[7:] if w[3]==w[8]=="1" else w for w in words]

def main(folder):
    from score import read,panel,oldties,predictor,tree,models
    from evidence import frozen,audit,replay
    from reference import examples,reference
    obs=read(folder/"history.json")["original"]
    G=moments(obs)
    candidates,solutions=infer(G)
    assert len(candidates)==11 and len(solutions)==2
    print("Clean Gram rank",rank(G),"candidates",len(candidates),"subsets tested",comb(len(candidates),7),"solutions",len(solutions))
    print("Candidates",*candidates)
    original=read(folder/"key.json")["original"]
    a=panel(original)
    b=parity_swap(a)
    assert set(solutions)=={tuple(sorted(a)),tuple(sorted(b))}
    assert {i for i,(x,y) in enumerate(zip(a,b)) if x!=y}=={0,2,3,4}
    assert {w for w in a if w[3]==w[8]=="1"}==set(a)-set(b)
    aa,bb=examples(a),examples(b)
    assert set(obs)==set(aa) and G==total(a)==total(b)==moments(bb)
    for k in (1,2,3):
        changed=[cs for cs in combinations(range(9),k) if project(aa,cs)!=project(bb,cs)]
        print("Order",k,"different histograms",len(changed),"of",comb(9,k))
        if k<3:assert not changed
    assert len(set(aa)&set(bb))==46
    print("Common reports",len(set(aa)&set(bb)))
    for label,words,records in (("Original",a,[r for r in models(folder) if r["name"]=="original"]),
                               ("Partner",b,frozen(folder/"partner.jsonl.gz"))):
        key=dict(table=[w+y[-1] for w,y in zip(words,original['table'])],drop=9)
        assert min((int(x,2)^int(y,2)).bit_count() for x,y in combinations(key["table"],2))>=4
        assert oldties(key)==[(0,7)]
        print(label,*words)
        counts=project(examples(words),(1,6,7))
        print("Observed 278, 000 to 111",*[counts[f"{j:03b}"] for j in range(8)])
        costs=audit(words)
        assert costs==reference(words)[0]
        print("Optima",*costs)
        assert len(records)==6
        for rec in records:
            assert set(rec["centers"])==set(words)
            first,cost,early,pref=replay(rec)
            choose,_=predictor(rec["weights"])
            forced=[tree(choose,examples(words),q)["cost"] for q in [0,7]]
            print(rec["mode"],rec['seed'],"pair preference",pref,"forced costs",*forced,"first",first,"total",cost)
            if rec["mode"]=="greedy":
                assert pref==(8 if label=="Original" else 1) and cost==min(costs)==322
    assert project(aa,(1,6,7))["000"]==7 and project(bb,(1,6,7))["000"]==3

if __name__=="__main__":
    folder=Path(sys.argv[1])
    if len(sys.argv)==2:main(folder)
    else:
        from reference import examples
        obs=json.loads((folder/"history.json").read_text())["original"]
        _,choices=infer(moments(obs))
        other,=[rows for rows in choices if project(examples(rows),(1,6,7))["000"]==3]
        Path(sys.argv[2]).write_text(json.dumps({"original":sorted(examples(other))})+"\n")
