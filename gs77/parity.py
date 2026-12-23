"""Post-fit explanation. Recover all short parity checks directly from the report counts."""
from pathlib import Path
from collections import Counter
from itertools import combinations
import csv,sys
from score import read,panel
from evidence import witness
from reference import examples

def parities(obs):
    k=len(obs)//10
    # Tabulate signed counts by multiplying the signs of queried bits.
    checks={}
    signed={w:tuple(1-2*int(c) for c in w) for w in obs}
    for i in range(9):
        a=sum(s[i] for s in signed.values())
        assert a%8==0
        if abs(a)==8*k:checks[(i,)]=a
        for j in range(i+1,9):
            b=sum(s[i]*s[j] for s in signed.values())
            assert b%6==0
            if abs(b)==6*k:checks[i,j]=b
            for h in range(j+1,9):
                c=sum(s[i]*s[j]*s[h] for s in signed.values())
                assert c%4==0
                if abs(c)==4*k:checks[i,j,h]=c
    return checks

def verify(obs,words):
    answer=parities(obs)
    control={}
    for size in range(1,4):
        for indices in combinations(range(9),size):
            bits={sum(int(w[i]) for i in indices)%2 for w in words}
            if len(bits)==1:control[indices]=(1-2*bits.pop())*len(words)*(10-2*size)
    assert control==answer
    return [tri for tri in answer if len(tri)==3]

def main(folder):
    histories=read(folder/'history.json')
    keys=read(folder/'key.json')
    original,other=witness(keys["original"])
    for words in (original,other):
        obs=list(examples(words))
        checks=parities(obs)
        assert checks==({(1,6,7):28} if words==original else {})
        print("Exact checks of size at most three",[(tuple(1+i for i in t),a) for t,a in checks.items()])
        for cols in ("827","857"):
            def take(w):return "".join(w[int(j)-1] for j in cols)
            print(cols,"centres",*(take(w) for w in words))
            hist=Counter(map(take,obs))
            print(" reports 000 to 111",*[hist[f"{j:03b}"] for j in range(8)],"even",sum(n for w,n in hist.items() if w.count("1")%2==0))
    for prefix,rows in [("","scores.csv"),("extra-","pairs.csv")]:
        obs=read(folder/(prefix+"history.json"))
        key=read(folder/(prefix+"key.json"))
        checks={s:verify(h,panel(key[s])) for s,h in obs.items() if prefix or s.startswith("fresh")}
        print(rows,"number of parity triples",sorted(Counter(map(len,checks.values())).items()))
        with (folder/rows).open() as f:data=list(csv.DictReader(f))
        if prefix:
            counts=Counter()
            for r in data:
                name=r['archive']
                t=checks[name]
                i,j=int(r['lower'])-1,int(r['left'])+int(r['right'])-int(r['lower'])-1
                a,b=(sum(z in tri for tri in t) for z in (i,j))
                counts[(a>b)-(a<b),int(r['correct_pair'])]+=1
            for comparison in (1,0,-1):
                print(" cheaper belongs to", {1:"more",0:"as many",-1:"fewer"}[comparison],
                      "triples",sum(counts[comparison,h] for h in [0,1]),"network correct",counts[comparison,1])
        else:
            for value in (False,True):
                pool=[r for r in data if r['name'] in checks and bool(checks[r['name']])==value]
                print(" parity available",value,len(pool),"first optimal",sum(int(r['first_optimal']) for r in pool),"full optimum",sum(int(r['excess'])==0 for r in pool))
if __name__=="__main__":main(Path(sys.argv[1]))
