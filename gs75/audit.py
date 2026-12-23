"""Check every branch of the exported strategy directly on labelled lines."""
import json, sys
from plane import bits, subsets, letters, indices
from certify import all_pairs, extend, possible

def choices(lines):
    answer={}
    rem=all_pairs
    for a in lines:
        assert rem&possible[a]==possible[a]
        rem^=possible[a]
    for b in subsets(4):
        if any((b&a).bit_count()!=1 for a in lines):
            continue
        it=extend(rem^possible[b])
        sample=next(it,None)
        if sample is not None:
            answer[b]=set(sample+(b,)) if next(it,None) is None else None
    return answer

def value(branch, candidates):
    assert candidates
    if isinstance(branch,list):
        i,no,yes=branch
        assert 0<=i<12
        hit={b:v for b,v in candidates.items() if b>>i&1}
        miss={b:v for b,v in candidates.items() if not b>>i&1}
        score,tail=max(value(no,miss),value(yes,hit))
        return 1+score,tail
    if "done" in branch:
        assert all(s==set(branch["done"]) for s in candidates.values())
        b=min(candidates)
        return 0,[b]+sorted(set(branch['done'])-{b})
    b,order,t=branch["b"],branch["order"],branch["next"]
    assert candidates=={b:None} and 0<=t<index
    assert sorted(order[:12])==list(range(12)) and order[12:]==[12]
    new={bits(i for i,old in enumerate(order) if a>>old&1) for a in lines+[b]}
    assert new==set(states[t]["lines"]) and len(new)==len(lines)+1
    later=[bits(order[i] for i in indices(a)) for a in tails[t]]
    return states[t]["cost"],[b]+later

if __name__=="__main__":
    with open(sys.argv[1],encoding="utf-8") as f:states=json.load(f)
    tails=[]
    total=0
    for index,entry in enumerate(states):
        lines=entry["lines"]
        possible_next=choices(lines)
        total+=len(possible_next)
        score,tail=value(entry["tree"],possible_next)
        assert score==entry["cost"] and len(tail)+len(lines)==13
        assert len(set(tail+lines))==13
        assert all((a&b).bit_count()==1 for a in tail+lines for b in tail+lines if a!=b)
        tails.append(tail)
    assert not states[-1]["lines"] and states[-1]["cost"]==54
    print(len(states),"states and",total,"next-line choices checked. Maximum depth 54.")
    hard=list(map(letters,tails[-1]))
    print("A worst case in test order, last column hidden",*hard)
    with open(sys.argv[2],"w",encoding="utf-8") as f:
        json.dump(hard,f)
        f.write("\n")
