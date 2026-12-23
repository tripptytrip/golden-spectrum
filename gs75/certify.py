"""Complete partial lines from scratch. Only the stated positive entries are used."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import sys
from plane import L, P, bits, block, indices, letters, separate, subsets, typecounts

CLUES = {3:"BDI", 4:"CDE", 7:"BKL", 8:"FHK", 11:"EGJL", 12:"ABFG"}
pairs = list(subsets(2))
possible = {b:bits(i for i,p in enumerate(pairs) if b&p == p) for b in subsets(4)}
with_pair = defaultdict(list)
for b,m in possible.items():
    for i in range(len(pairs)):
        if m>>i & 1:
            with_pair[1<<i].append((m,b))
all_pairs = (1<<len(pairs))-1

def extend(left):
    """Cover the first free pair once, then recurse."""
    if not left:
        yield ()
        return
    for m,b in with_pair[left & -left]:
        if left&m == m:
            for extra in extend(left^m):
                yield (b,)+extra

def candidates(clues):
    """Fill each named test to four and enforce single intersections."""
    def visit(todo, used, left):
        if not todo:
            yield used,left
            return
        j=todo[0]
        for b in options[j]:
            if all((b&h).bit_count()==1 for h in used.values()):
                yield from visit(todo[1:],{**used,j:b},left^possible[b])
    options={j:[b for b in possible if b&s==s] for j,s in clues.items()}
    yield from visit(sorted(options,key=lambda j:len(options[j])),{},all_pairs)

def completions(clues):
    assert all(s.bit_count()>=2 for s in clues.values())
    for known,left in candidates(clues):
        for extra in extend(left):
            result=tuple(sorted((*known.values(),*extra)))
            assert len(result)==13 and all((a&b).bit_count()==1 for a,b in combinations(result,2))
            assert all(any(b&s==s for b in result) for s in clues.values())
            yield result

def count_designs(clues):
    answers=list(completions(clues))
    assert len(set(answers))==len(answers) and tuple(sorted(L)) in answers
    return answers

def test_clues():
    obs={j:block(word) for j,word in CLUES.items()}
    assert sum(map(len,CLUES.values()))==20
    assert all(j<=12 and L[j-1]&b==b and b<4096 for j,b in obs.items())
    print("Twenty positives",*(f"{j}={s}" for j,s in CLUES.items()))
    print("Joint fillings before checking unused pairs")
    for known,left in candidates(obs):
        print(*(f"{j}={letters(known[j])}" for j in obs), "extensions",sum(1 for _ in extend(left)))
    assert len(count_designs(obs))==1
    print("Omitted cell, plane count including original, old line, rival line")
    drop={}
    for j,word in CLUES.items():
        for x in word:
            b=obs[j]^block(x)
            answers=count_designs({**obs,j:b})
            assert len(answers)>1
            others=[a for a in answers if set(a)!=set(L)]
            assert all(all(h&obs[j]!=obs[j] for h in a) for a in others)
            alt=max(others,key=lambda a:len(set(a)&set(L)))
            line=next(h for h in alt if h&b==b)
            name=f"{x}{j}"
            print(name,len(answers),letters(L[j-1]),letters(line))
            drop[name]={"count":len(answers),"line":letters(line),
                        "lines":sorted(map(letters,alt))}
    print("Frequencies",sorted(Counter(t['count'] for t in drop.values()).items()))
    return drop

def whole():
    good6=set()
    print("Whole tests | all good, total | without test 13 good, total")
    for n in range(14):
        all_n=list(subsets(n))
        good={s for s in all_n if separate(s)}
        print(n,len(good),len(all_n),sum(s<4096 for s in good),sum(s<4096 for s in all_n))
        if n<6:
            assert not good
        elif n==6:
            good6=good
            assert len(good)==1170
            print("Six-line degree profiles",sorted(Counter(typecounts(s) for s in good).items()))
            for s in good:
                forced=[L[i] for i in indices(s)]
                rem=all_pairs
                for b in forced:
                    rem^=possible[b]
                extra, = extend(rem)
                assert set(forced+list(extra))==set(L)
        else:
            assert all(any(s&t==t for t in good6) for s in good)
            assert n<8 or len(good)==len(all_n)
    assert bits(j-1 for j in CLUES) in good6
    # Distinct planes sharing seven full lines give a witness at distance five.
    swapped=[(h^4097 if (h&4097).bit_count()==1 else h) for h in L]
    assert len(set(swapped)&set(L))==7
    diffs=[j+1 for j,(a,b) in enumerate(zip(L,swapped)) if a!=b]
    assert diffs==[1,2,5,9,12,13]
    print("A and M exchanged. Changed tests",*diffs)
    print("Visible unchanged tests",*(j for j in range(1,13) if j not in diffs))

if __name__=="__main__":
    assert len(pairs)==78 and len(possible)==715
    assert all((x&y).bit_count()==1 for x,y in combinations(L,2))
    assert all((x^y).bit_count()==6 for x,y in combinations(P,2))
    drop=test_clues()
    whole()
    with open(sys.argv[1],"w",encoding="utf-8") as f:
        json.dump({"clues":CLUES,"drop":drop,"lines":list(map(letters,L))},f,indent=2)
        f.write("\n")
