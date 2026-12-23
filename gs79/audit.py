"""Exhaustive audit only, after commitment. Rebuild histories and compare raw cells."""
from collections import Counter
from itertools import combinations,product
from pathlib import Path
from math import comb
import json,sys,csv

def recount(widths,extras):
    def core(bits):
        return ''.join(str(bit)*n for n,bit in zip(widths,bits))+'0'
    rows=[[core(bits) for bits in product((0,1),repeat=len(widths)) if sum(bits)%2==side] for side in (0,1)]
    d=len(rows[0][0])
    for side in rows:
        side.extend(format(x,'0%db'%d) for x in extras)
    return d,rows

def reports(rows):
    obs=[]
    for r in rows:
        obs.append(int(r,2))
        for j,s in enumerate(r):
            obs.append(int(r[:j]+('0' if s=='1' else '1')+r[j+1:],2))
    assert len(obs)==len(set(obs))
    return obs

def recheck(out,save):
    guesses=list(map(json.loads,(out/'proposals.jsonl').read_text().splitlines()))
    views=list(map(json.loads,(out/'low.jsonl').read_text().splitlines()))
    examples=[([1,2,2,3],[166,485,431,107,137,83]),
              ([1,2,2,2,2],[717,559,327,177,283,951,881]),
              ([1,2,2,2,2,2],[421,351,3575,885,2539,2331,1831])]
    # Independent construction with the first and last roles interchanged.
    boundary=[int('0'+''.join('01' if b else '10' for b in v)+'1',2)
              for v in product((0,1),repeat=5) if sum(v)%2==0]
    examples.extend([([1,2,2,2,2,2],boundary)]*2)
    rows_out=[]
    supports=[]
    for index,((widths,extra),slot) in enumerate(zip(examples,[0,1,2,-2,-1])):
        d,pair=recount(widths,extra)
        if slot==-1:pair=[[x[-1]+x[1:-1]+x[0] for x in r] for r in pair]
        t=len(widths)
        hist=[reports(side) for side in pair]
        def signal(h,g):
            mask=sum(1<<(d-j) for j in g if j)
            return sum((-1)**((x&mask).bit_count()) for x in h)
        for h in hist:
            v=views[slot]
            assert v['n']==len(h) and v['d']==d
            assert [signal(h,e) for e in combinations(range(d+1),2)]==v['sums']
        guess=guesses[slot]
        for i,j,z in guess['trace']:assert signal(hist[0],[i,j])==z
        below=0
        for q in range(1,t):
            for group in combinations(range(1,d+1),q):
                mask=sum(1<<(d-i) for i in group)
                a,b=[Counter(x&mask for x in h) for h in hist]
                assert a==b
                below+=1
        print('Identical lower-order histograms',below)
        support=set()
        for group in combinations(range(1,d+1),t):
            mask=sum(1<<(d-i) for i in group)
            a,b=[Counter(x&mask for x in h) for h in hist]
            if a==b:continue
            support.add(group)
            change=Counter(a[x]-b[x] for x in set(a)|set(b))
            den=d+1-2*t
            assert change=={-den:1<<(t-1),den:1<<(t-1)}
            A,B=[signal(h,group) for h in hist]
            assert A-B==(1<<t)*den
            if slot==2:rows_out.append([' '.join(map(str,group)),a[0],b[0],A,B,(len(hist[0])+A)//2,(len(hist[1])+B)//2])
        supports.append(support)
        proposed=set()
        if len(guess['pick'])==t:
            proposed={tuple(sorted(g)) for g in product(*guess['blocks'])}
        print('Audit case',index+1,'true',len(support),'of',comb(d,t),'proposed',len(proposed),
              'false positives',len(proposed-support),'missed',len(support-proposed))
        if slot in (1,2):
            assert proposed==support and tuple(guess['pick']) in support
        else:assert not proposed and support
    assert len(rows_out)==32 and not supports[-1]&supports[-2] and views[-1]==views[-2]
    (save/'audit-groups.json').write_text(json.dumps([sorted(s) for s in supports[2:]],separators=(',',':'))+'\n')
    print('Boundary supports disjoint. All single and pair sums agree.')
    print('Order six signed pairs',sorted(Counter((r[3],r[4]) for r in rows_out).items()))
    with (save/'groups.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('questions all_no_A all_no_B signed_A signed_B even_A even_B'.split())
        writer.writerows(rows_out)

if __name__=='__main__':recheck(Path(sys.argv[1]),Path(sys.argv[2]))
