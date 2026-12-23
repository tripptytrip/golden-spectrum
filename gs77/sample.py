"""Incomplete histories. Seven patterns are known, the clean records are hidden."""
import sys,csv,json
from random import Random
from pathlib import Path
from itertools import combinations
from collections import Counter
from learn import clusters,decode
from score import panel

def around(a):
    return (a,)+tuple(a^(1<<i) for i in range(9))
B=[sum(1<<n for n in around(a)) for a in range(512)]
def bits(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask^=bit
def placements(observed,k=7):
    """Exact search for disjoint balls covering all observations. Stop after two covers."""
    assert k==7
    target=sum(1<<int(w,2) for w in observed)
    options=sorted((x for x in range(512) if B[x]&target),key=lambda x:-(B[x]&target).bit_count())
    order={v:i for i,v in enumerate(options)}
    choices={v:sorted(around(v),key=order.__getitem__) for v in bits(target)}
    results=set()
    def visit(rem,used,centers):
        left=k-len(centers)
        if not rem:
            # With <7 balls chosen, fewer than 7*46 vertices are forbidden.
            if left:
                for x in range(512):
                    if not B[x]&used:
                        visit(rem,used|B[x],centers+(x,))
                        if len(results)>1:return
            else:results.add(tuple(sorted(centers)))
            return
        if rem.bit_count()>10*left:return
        m=0
        cap=0
        for x in options:
            if B[x]&used:continue
            cap+=(B[x]&target).bit_count()
            m+=1
            if m==left:break
        if cap<rem.bit_count():return
        # A pivot must be covered by exactly one ball.
        pivot=choices[(rem&-rem).bit_length()-1]
        for x in pivot:
            if not B[x]&used:
                visit(rem&~B[x],used|B[x],centers+(x,))
                if len(results)>1:return
    visit(target,0,())
    return results

def draws(archive):
    for i in range(70):
        yield 69,i,archive[:i]+archive[i+1:]
    rng=Random(772021)
    for n in (63,56,49,42,35,28):
        for i in range(100):yield n,i,sorted(rng.sample(archive,n))

def main(folder,out):
    archive=json.loads((folder/'history.json').read_text())["original"]
    answer=tuple(sorted(int(w,2) for w in panel(json.loads((folder/'key.json').read_text())['original'])))
    counter=Counter()
    with (out/'samples.csv').open("w") as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['size','index','unique','recovers','valid','loss','max_error','start','observed_indices'])
        for n,i,sample in draws(archive):
            seed=17
            w,owner,loss,radius,attempt=clusters(sample,seed,units=7)
            proposed=tuple(sorted(int(w,2) for w in decode(w)))
            hit=proposed==answer
            valid=radius<=1 and all((x^y).bit_count()>=3 for x,y in combinations(proposed,2))
            solutions=placements(sample)
            assert solutions
            unique=len(solutions)==1
            if unique:assert answer in solutions and (not valid or hit)
            assert valid or not hit
            counter[n,unique,hit,valid]+=1
            wr.writerow([n,i,int(unique),int(hit),int(valid),loss,radius,attempt," ".join(str(archive.index(w)) for w in sample)])
            if (n,i)==(69,69) or i==99:
                print(n,"reports | forced recovered, failed | ambiguous recovered, other, failed",
                    *[counter[n,u,h,v] for u,h,v in [(1,1,1),(1,0,0),(0,1,1),(0,0,1),(0,0,0)]],flush=True)

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
