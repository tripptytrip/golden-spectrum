"""Check the fixed panels, every centre of the folded cube and blind four-set recovery."""
import csv, sys, random
from collections import Counter
from itertools import product, combinations
from pathlib import Path
from witnesses import neighbours

bounds=(10_000_000,50_000_000,250_000_000)
panels=[(0,), (0,1), (0,1,2), (0,1,2,3), (0,1,2,4), (0,1,2,4,8), tuple(range(16))]
labels=('single','pair','triple','square','four','five','full')
def select(w,panel):
    return ''.join(w[i] for i in panel)

def signs(i):
    return tuple(1-2*((i>>j)&1) for j in range(5))

def fullword(a):
    return ''.join(str(sum(x*y for x,y in zip(signs(i),a))%3) for i in range(16))

words={fullword(a) for a in product(range(3),repeat=5)}
codes=[{select(w,S) for w in words} for S in panels]
ranks=(1,2,3,3,4,5,5)
assert list(map(len,codes))==[3**k for k in ranks]

def rank(mat,mod):
    # Integral elimination without division for Q. In the other case reduce modulo three.
    a=[list(row) for row in mat]
    k=0
    for j in range(len(a[0])):
        r=next((r for r in range(k,len(a)) if a[r][j]),None)
        if r is None: continue
        a[k],a[r]=a[r],a[k]
        for i in range(k+1,len(a)):
            if not a[i][j]: continue
            z=[a[k][j]*x-a[i][j]*y for x,y in zip(a[i],a[k])]
            a[i]=[v%mod for v in z] if mod else z
        k+=1
    return k

def geometry():
    for size in range(1,6):
        kinds=Counter()
        lost=set()
        for S in combinations(range(16),size):
            M=[signs(i) for i in S]
            a,b=rank(M,0),rank(M,3)
            kinds[a,b]+=1
            if b<a: lost.add(S)
        if size==5:
            assert len(lost)==16 and lost=={tuple(sorted(neighbours(z))) for z in range(16)}
        else: assert not lost
        print('Groups',size,'rank pairs (rational, ternary)',dict(sorted(kinds.items())))

def blind(observations):
    # No prime, group, original row or member information in this function.
    votes=[0]*48
    for quartet,multiplicity in observations:
        assert len(set(quartet))==4
        for x in quartet:
            votes[x]+=multiplicity
    ranked=sorted(range(48),key=lambda i:-votes[i])
    return set(ranked[:16]),votes

def recover(vectors,tag):
    perm=list(range(48))
    random.Random('GS58-'+tag).shuffle(perm)
    obs=[]
    for w,f in vectors:
        if w.count('-')==12:
            obs.append((tuple(sorted(perm[3*i+int(x)] for i,x in enumerate(w) if x!='-')), f))
    answer=[]
    for mode in ('primes','distinct'):
        picked,votes=blind(obs if mode=='primes' else [(ids,1) for ids,_ in obs])
        truth=set(perm[::3])
        a=min(votes[i] for i in truth)
        b=max(votes[i] for i in range(48) if i not in truth)
        if a>b: assert picked==truth
        answer.append((mode,len(obs),sum(v for _,v in obs),a,b,a-b,
                       'pass' if a>b else 'tie' if a==b else 'fail'))
    return answer

def summary(path):
    raw={c:[] for c in 'ABCD'}
    for line in (path/'patterns.txt').read_text().splitlines():
        name,w,p,*f=line.split()
        raw[name].append((w,tuple(map(int,f))))
    def writer(file,cols):
        f=(path/file).open('w',newline='')
        streams.append(f)
        dump=csv.writer(f,lineterminator='\n').writerow
        dump(cols.split())
        return dump
    streams=[]
    regular=writer('panels.csv','book cutoff panel rank total zero share_pct limit_pct seen allowed min_other max_other')
    star=writer('neighbours.csv','book cutoff full full_zero panel_zero_pairs partial covered total_possible conditional_ppm limit_ppm measured_ratio_per_pattern expected_ratio')
    score=writer('blind.csv','book cutoff counting distinct occurrences min_true max_other gap result')
    totals=[0]*4
    for book,items in raw.items():
        for j,cut in enumerate(bounds):
            vectors=[(w,f[j]) for w,f in items if f[j]]
            for name,panel,code,r in zip(labels,panels,codes,ranks):
                freq=Counter()
                for w,f in vectors:
                    u=select(w,panel)
                    if '-' not in u:
                        freq[u]+=f
                assert set(freq)<=code
                zero='0'*len(panel)
                n=sum(freq.values())
                R=len(code)
                other=[freq[v] for v in code if v!=zero]
                regular((book,cut,name,r,n,freq[zero],f'{100*freq[zero]/n:.6f}',
                         f'{900*R/(10*R-1):.6f}',len(freq),R,min(other),max(other)))
            full=sum(f for w,f in vectors if '-' not in w)
            f0=sum(f for w,f in vectors if w=='0'*16)
            stop=Counter()
            panel_zero=0
            for w,f in vectors:
                if w.count('-')>11:continue
                for z in range(16):
                    u=select(w,neighbours(z))
                    if '-' in u:continue
                    if u=='00000':panel_zero+=f
                    check=(sum(map(int,u[:4]))-int(u[4]))%3
                    if check:
                        assert w.count('-')==11
                        stop[z,u]+=f
                    else:
                        assert w in words
            k=sum(stop.values())
            ppm=1e6*k/(16*full+k)
            ratio=(16*full-panel_zero)*162/(80*k) if k else None
            star((book,cut,full,f0,panel_zero,k,len(stop),16*162,f'{ppm:.5f}',f'{2e6/21863:.5f}',
                  f'{ratio:.3f}' if ratio else '',2187))
            for row in recover(vectors,book):
                score((book,cut,*row))
            if j==2:
                for i,x in enumerate((full,f0,k,panel_zero)):totals[i]+=x
    for f in streams:f.close()
    F,Z,K,P0=totals
    print('Pooled at 250 million. Full, full zero, five only',F,Z,K)
    print('Per million eligible pairs, observed and limit',round(1e6*K/(16*F+K),5),round(2e6/21863,5))
    print('Per other regular vs rare assignment, measured ratio and limit',
          round((16*F-P0)*162/(80*K),4),2187)

if __name__=='__main__':
    geometry()
    summary(Path(sys.argv[1]))
