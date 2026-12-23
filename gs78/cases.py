"""Construct reserved trials. The two stress cohorts are selected for genuine difficulty."""
from pathlib import Path
import sys,json
from itertools import combinations
from random import Random
from collections import Counter
from panels import key,view_of,possible,random_table,planted,trade,rename,sweep
from reference import reference

ORIGINAL=tuple(sorted("100111001 110000011 011101011 000110111 111100101 001000110 111001100".split()))
PARTNER=tuple(sorted("100110101 110000011 011100111 000111011 111101001 001000110 111001100".split()))
FANO=tuple(sorted("".join(str(int((j-i)%7 in [0,1,3])) for j in range(7)) for i in range(7)))
FOUR=trade((1,2,2,2),2,(35,))
SMALL=tuple(sorted(["1000000","0110000","0001100"]))

def group(rows,r=2):
    return tuple(sorted(possible(view_of(rows,r),len(rows[0]))))

def fingerprint(rows):
    return key(rows)

def reversal(a,b):
    return any((a[i]-a[j])*(b[i]-b[j])<0 for i,j in combinations(range(len(a)),2))

def stress(rng,t,seen):
    layouts={3:[(1,2,2),(1,2,3),(2,2,2),(1,3,3),(2,2,3)],
             4:[(1,2,2,2),(1,2,2,3),(2,2,2,2),(2,2,2,3)]}
    n=tried=raw=0
    while n<24 and raw<5000:
        raw+=1
        d=rng.choice((9,10))
        block=rng.choice(layouts[t])
        tail=d-sum(block)
        if tail<=0:continue
        rows=planted(rng,block,tail,rng.choice((3,4,5) if t==3 else (1,2,3)))
        if not rows or key(rows) in seen:continue
        same=group(rows)
        if any(key(x) in seen for x in same):continue
        match=tuple(w for w in same if view_of(w,t-1)==view_of(rows,t-1))
        assert len(match)>=2
        tried+=1
        a=reference(rows)[0]
        if not any(reversal(a,reference(x)[0]) and view_of(rows,t)!=view_of(x,t)
                   for x in match if x!=rows):continue
        seen.update(key(x) for x in same)
        n+=1
        yield "order"+str(t),rows
    assert n==24
    print("Stress",t,"draws",raw,"eligible trials evaluated",tried,"retained",n,flush=True)

def trials(training):
    rng=Random(781145)
    seen={key(h['rows']) for g in training for h in g}
    for rows in (ORIGINAL,PARTNER,FOUR[0],FOUR[1],FANO,SMALL):
        seen.update(key(x) for x in group(rows))
    for d in (9,10):
        for k in (7,8,9):
            n=0
            while n<16:
                rows=random_table(rng,d,k)
                if key(rows) in seen:continue
                same=group(rows)
                if any(key(x) in seen for x in same):continue
                seen.update(key(x) for x in same)
                yield "fresh",rows
                n+=1
    print("Random 96 panels accepted before stress selection",flush=True)
    rng=Random(781209)
    for t in (3,4):yield from stress(rng,t,seen)
    yield "original",ORIGINAL
    yield "partner",PARTNER
    yield "known4a",FOUR[0]
    yield "known4b",FOUR[1]
    yield "fano",FANO
    yield "singles",SMALL
    # Same permutations and answer reversals on both members of each pair.
    for i in range(4):
        for j,rows in enumerate([ORIGINAL,PARTNER,*FOUR]):
            yield "shuffle",rename(rows,Random(780501+i))

def main(folder,out):
    data=json.loads((folder/"training.json").read_text())
    answer={}
    obs={}
    tally=Counter()
    for cohort,rows in trials(data):
        tally[cohort]+=1
        label=cohort+"-"+str(tally[cohort]).zfill(2)
        answer[label]=rows
        for c in ([1,0,5] if cohort=='fresh' else [1]):
            obs[label+"-"+str(c)]=dict(words=sweep(rows,c),clean=c,start=1 if cohort=="singles" else 2)
    print("Tables",len(answer),"archives",len(obs),sorted(tally.items()))
    for name,content in [("key",answer),("archives",obs)]:
        (out/(name+".json")).write_text(json.dumps(content,separators=(',',':'))+'\n')

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
