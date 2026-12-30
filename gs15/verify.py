"""Independent occurrence counts and exhaustive corruption checks for GS15."""
import csv,sys
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations
from math import isqrt,comb
from codes import *
from families import M

def independent(pairs):
    """Trace the zero line backwards until its first exact projective return."""
    states=[first_terms(v) for _,_,pair,_ in pairs for v in pair]
    result=[]
    for p,d in ALL:
        assert p%5 in (1,4) and all(p%q for q in range(2,isqrt(p)+1))
        den=defaultdict(list)
        for i,(a,b) in enumerate(states):
            assert a%p or b%p
            den[p if a%p==0 else (b*pow(a,-1,p))%p].append(i)
        pos=[-1]*len(states)
        a,b=0,1
        for j in range(d):
            if j:assert a
            z=p if j==0 else b*pow(a,-1,p)%p
            for i in den.get(z,()):
                assert pos[i]<0
                pos[i]=j
            a,b=(18*a-b)%p,a
        assert not a and b
        flags=[int(m>=0) for m in pos]
        assert flags[::2]==flags[1::2]
        assert all(hit(x,y,(p,d))==z for (x,y),z in zip(states,flags))
        result.append([p,d,sum(flags)//2,*flags[::2]])
    print(len(ALL),'test primes and',len(ALL)*len(states),'individual occurrence checks passed.')
    return result

def save(file,head,rows):
    with open(file,'w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)

def classify(out):
    rows=[]
    for p,d,count,*bits in out:
        z=[bits[i:i+3] for i in range(0,len(bits),3)]
        if count==768:
            assert all(a==b==c for a,b,c in z)
            b=bits[0]
            mask=sum((z[1<<j][0]^b)<<j for j in range(9))
            assert all((b^((m&mask).bit_count()%2))==v[0] for m,v in enumerate(z))
            rows.append([p,d,'sign',count,b,mask,''])
        else:
            assert count==512 and all(sum(v)==1 for v in z)
            u=[v.index(1) for v in z]
            f=[(u[1<<i]-u[0])%3 for i in range(9)]
            f.append((u[0]-sum(f))%3)
            assert all(sum((1-2*(m>>j&1))*c for j,c in enumerate(f))%3==v for m,v in enumerate(u))
            rows.append([p,d,'unit',count,'','',' '.join(map(str,f))])
    save('questions.csv','prime window type hit_pairs offset mask ternary',rows)

def corruptions(n,k):
    for v in combinations(range(n),k):yield sum(1<<j for j in v)

def exercise(words,n,d,name):
    """For each erasure pattern generate every accepted string.
    Require a disjoint decoding ball for every original pair.
    """
    stats=[]
    for s in range(d):
        counts=Counter()
        for lost in corruptions(n,s):
            received=set()
            for e in range((d-1-s)//2+1):
                for flips in corruptions(n,e):
                    if lost&flips:continue
                    for w in words:
                        received.add((w^flips)&~lost)
                    counts[e]+=len(words)
            assert len(received)==len(words)*sum(comb(n-s,j) for j in range((d-1-s)//2+1))
        for e,count in sorted(counts.items()):
            assert count==len(words)*comb(n,s)*comb(n-s,e)
            stats.append([name,e,s,count,count])
    return stats

def test():
    data=list(make())
    assert len(data)==1536
    old=Path(__file__).resolve().parent.parent/'gs14'/'catalog.csv'
    with old.open() as f:baseline=list(csv.DictReader(f))
    assert len(baseline)==1536
    for (m,u,pair,row),r in zip(data,baseline):
        assert (3*m+u+1,m,u,row['base'])==(int(r['id']),int(r['mask']),int(r['unit']),r['fixed'])
        assert [v for t in pair for v in t]==[int(r[k]) for k in ['t','w','reflected_t','reflected_w']]
    out=independent(data)
    classify(out)
    save('catalogue.csv','id mask unit t w reflected_t reflected_w '+' '.join(DIST),
         ([3*m+a+1,m,a,*pair[0],*pair[1],*[row[k] for k in DIST]] for m,a,pair,row in data))
    save('panels.csv','name position test window',
         ([name,j+1,p,d] for name,tests in PANELS.items() for j,(p,d) in enumerate(tests)))
    stats=[];dist=[];bad=[]
    rows=read_catalogue()
    for name,d in DIST.items():
        w=[int(row[name],2) for row in rows]
        n=len(rows[0][name])
        freq=Counter((x^y).bit_count() for i,x in enumerate(w) for y in w[:i])
        assert sum(freq.values())==comb(1536,2) and min(freq)==d
        dist.extend([name,j,c] for j,c in sorted(freq.items()))
        tests=exercise(w,n,d,name)
        stats.extend(tests)
        print(name,'length',n,'distance',d,'patterns',sum(v[3] for v in tests),'minimum-distance pairs',freq[d])
        # Deliberately go one error beyond the guarantee, with no erasures.
        radius=(d-1)//2
        near={x^z for x in w for j in range(radius+1) for z in corruptions(n,j)}
        wrong=sum(x^z in near for x in w for z in corruptions(n,radius+1))
        total=len(w)*comb(n,radius+1)
        bad.append([name,radius+1,total,wrong,total-wrong])
        print('   beyond radius',wrong,'wrong owners,',total-wrong,'no match')
        sample=rows[1001][name]
        for lost in range(d):
            for flip in range((d-1-lost)//2+1):
                obs='?'*lost+''.join(str(1-int(v)) for v in sample[lost:lost+flip])+sample[lost+flip:]
                res=decode(name,obs,rows)
                assert res['pair']==1002 and res['filled']==list(range(1,lost+1)) and len(res['changed'])==flip
    save('trials.csv','name wrong missing cases recovered',stats)
    save('distances.csv','name distance pairs',dist)
    save('beyond.csv','name wrong cases misidentified rejected',bad)
    print('Every distance check used all',comb(1536,2),'unordered pairs.')
    print('All',sum(v[3] for v in stats),'in-budget cases passed including clean words.')
if __name__=='__main__':test()
