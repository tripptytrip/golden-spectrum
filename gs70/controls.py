"""Measure two changes to the model with small, fixed recurrence catalogues."""
from pathlib import Path
from itertools import product,combinations
from collections import Counter
import csv,sys
from source import clock,prime,saved,gen,mul,make,forward,hits

QS,OLD=saved(9)
GAPS=(0,6,18,60,2520)


def sample(lo,hi):
    for p in range(lo,hi+1):
        if p>5 and p%5 in (1,4) and p not in QS and prime(p):
            yield p,clock(p)


def pair_starts(gens):
    rows=[]
    for i in range(8):
        v=(1,0)
        for j,(x,y) in enumerate(gens):v=mul(v,(x,-y if i>>j&1 else y))
        z=mul(v,mul(v,v))
        row=[]
        for hu in [(1,0),(1,1),(3,1)]:
            a,b=mul(z,hu)
            c,d=mul((a,b),(2,1))
            row.append((a*a+5*a*b+5*b*b,c*c+5*c*d+5*d*d))
        rows.append(row)
    return rows


def folded(D):
    # Wren's fourth generator, with conjugation for the negative exponent.
    a,b,c=map(gen,QS[:3])
    e=D//2-1
    t=b
    for _ in range(abs(e)):t=mul(t,a if e>=0 else (a[0],-a[1]))
    return pair_starts([a,b,c,t])


def folds(dest):
    # Retain primes covering the three independent switches and all five variants.
    base=make(QS[:3],range(4))
    src=[folded(D) for D in GAPS]
    ok=[]
    count=0
    sep=Counter()
    raw=[]
    for p,ts in sample(7,20000):
        count+=1
        if any(len(hits(row,p,ts))!=1 for row in base.values()):continue
        records=[[hits(row,p,ts) for row in rows] for rows in src]
        if any(len(a)!=1 for record in records for a in record):continue
        T=len(ts)
        angles=[]
        for D,rows,record in zip(GAPS,src,records):
            # (+,-,+,+) and (+,-,-,+), keeping the fourth sign positive.
            (u,j),=record[2]
            (v,k),=record[6]
            assert (u+v)%3==0
            assert forward(rows[2],p,T)==[(u,j)] and forward(rows[6],p,T)==[(v,k)]
            delta=(j+k+1+(u+v)//3)%T
            if delta:sep[D]+=1
            angles.append(delta)
            raw.append((p,T,D,u,j,v,k,delta))
        assert all(a==D//6*angles[1]%T for D,a in zip(GAPS,angles))
        ok.append((p,T,angles))
    assert len(ok)>20
    with (dest/'folds.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['prime','period','gap','u','j','v','k','ticks'])
        writer.writerows(raw)
    print('Split-prime candidates',count,'jointly full',len(ok))
    for D in GAPS:
        print('Gap',D,'changed marks after reversal 0, changed times',sep[D],'aliases with zero',len(ok)-sep[D])
    print('Gap scaling checked',len(raw),'pairs. Two-period forward checks',6*len(raw))
    distinct=[(p,T,angles) for p,T,angles in ok if len(set(angles))==len(GAPS)]
    print('Five distinct readings',len(distinct),'of',len(ok))
    print('First fully separating examples',distinct[:3])
    for p,T,angles in ok:
        if p in OLD:print('Earlier prime',p,'period',T,'ticks',*angles)


def rank(words):
    # Difference rank from equality classes. Assign names in first-observation order.
    names=[list(dict.fromkeys(c)) for c in zip(*words)]
    piv={}
    for w in words[1:]:
        a=[m.index(v) for m,v in zip(names,w)]
        for j in range(len(a)):
            c=a[j]
            if c:
                if j not in piv:
                    piv[j]=[c*t%3 for t in a]
                    break
                a=[(v-c*u)%3 for u,v in zip(piv[j],a)]
    return len(piv)


def grid(bent):
    # 7 free signs. The ninth sign is always positive.
    return [(i&3)+((i&1)^((i>>1)&1))*4*bent+(i>>2)*8 for i in range(128)]


def dist(v,m):
    return min(v%m,(-v)%m)


def gs69_reader(words):
    # Use the published decoder on 14 measured positions of a putative
    # eight-dimensional model. The tiny pair list can be exhausted directly.
    from reader69 import extract
    ids=[(1<<j)-1 for j in range(8)]+[1<<j for j in range(1,7)]
    parts=[]
    for i in ids:
        column=[v[i] for v in words]
        names=list(dict.fromkeys(column))
        parts.append(''.join(str(names.index(t)) for t in column))
    candidates=''.join(f'{a} {b}\n' for a,b in combinations(range(14*13),2))
    try:
        result=extract(parts,candidates,8,False)
    except ValueError as error:
        return str(error)
    assert len(result)==14
    return 'accepted'


def trial(label,rows):
    across=[(p,T) for p,T,y in rows]
    for bent in (0,1):
        positions=grid(bent)
        mark=[[y[g][0] for g in positions] for p,T,y in rows]
        if label=='GS59':
            verdict=gs69_reader(mark)
            print('GS69 on the 14 standard positions',verdict)
            assert verdict==('Rank exceeds panel size' if bent else 'accepted')
        local=[rank([w[i:i+4] for w in mark]) for i in range(0,128,4)]
        print(label,'bent' if bent else 'flat','rank',rank(mark),'corner ranks',sorted(Counter(local).items()))
        assert rank(mark)<=8+bent and max(local)<=3+bent
        if label!="fresh":assert rank(mark)==8+bent and set(local)=={3+bent}
        # Each entry of y is the actual member and first position in catalogue order.
        fails=[Counter(),Counter(),Counter()]
        unsigned=[Counter(),Counter()]
        planted=[]
        for p,T,y in rows:
            records=[y[g] for g in positions]
            tot=[0,0,0]
            for lo,hi in combinations(range(7),2):
                a,b=1<<lo,1<<hi
                for i in range(128):
                    if i&(a|b):continue
                    corner=[records[t] for t in (i,i+a,i+b,i+a+b)]
                    u,j=zip(*corner)
                    t=[3*h+v for h,v in zip(j,u)]
                    def diff(x):return x[0]-x[1]-x[2]+x[3]
                    bad=[diff(u)%3!=0,dist(diff(j),T)>1,diff(t)%(3*T)!=0]
                    for d,flag in enumerate(bad):
                        if flag:fails[d][lo,hi]+=1
                    if (lo,hi)==(0,1):
                        for d,flag in enumerate(bad):tot[d]+=flag
                        # Forget the orientation of the four corners altogether.
                        for mode,w in enumerate(([6*h+5 for h in j],[2*h+3 for h in t])):
                            good=any(dist(sum(c*x for c,x in zip((1,*sg),w))//2,3*T)<=(4 if mode==0 else 0)
                                     for sg in product((-1,1),repeat=3))
                            if not good:unsigned[mode][p]+=1
            assert all(z in (0,32) for z in tot)
            planted.append([p,T]+[z//32 for z in tot])
        assert all(set(f)<=({(0,1)} if bent else set()) for f in fails) and (not bent or fails[2])
        print('Failures for member, position alone, ordered clock',*[sum(f.values()) for f in fails],
              'out of',32*len(rows),'on pair 1,2. Off-pair failures 0 of',20*32*len(rows))
        print('Position and ordered readings ruling out every orientation',*[sum(u.values()) for u in unsigned])
        if bent:
            print('Failure indicators on first five primes',planted[:5])
            print('Additional failures found by position alone',sum(not u and j for p,T,u,j,t in planted),'primes')
            print('First prime ruling out every orientation on all 32 squares',
                  *[next((p for p,T in across if u[p]==32),None) for u in unsigned])
            yield from planted


def bend(dest):
    base=make(QS,range(256))
    tiny=make(QS[:3],range(8))
    control=0
    misses=0
    batches=[]
    corners=[]
    for label,samples in [('GS59',((p,clock(p)) for p in OLD)),('fresh',sample(4862,50000))]:
        rows=[]
        for p,ts in samples:
            T=len(ts)
            obs=[hits(base[g],p,ts) for g in range(256)]
            if any(len(a)!=1 for a in obs):
                assert label=='fresh'
                continue
            y=[a[0] for a in obs]
            if label=='fresh':
                for g in (0,1,2,3,5,6,255):
                    assert obs[g]==forward(base[g],p,T)
            rows.append((p,T,y))
            if len(rows)==30:break
        assert len(rows)==(10 if label=='GS59' else 30)
        print(label,'primes',len(rows),'range',rows[0][0],rows[-1][0])
        for p,T,y in rows:
            corners.append([p,T]+[a for b in (0,1) for m in grid(b)[:4] for a in y[m]])
        bends=list(trial(label,rows))
        batches.extend([[label,*b] for b in bends])
        for p,T,y in rows:
            ts=clock(p)
            # With no spectator (a,b,ab) and (b,a,1) represent the same group.
            for i in range(4):
                toggle=(i&1)^((i>>1)&1)
                b=i+toggle*4
                f=(i>>1)+2*(i&1)
                left=hits(tiny[b],p,ts)
                right=hits(tiny[f],p,ts)
                a=sorted((3*j+u)%(3*T) for u,j in left)
                z=sorted((3*k+v)%(3*T) for v,k in right)
                assert a== (sorted((-r-3)%(3*T) for r in z) if toggle else z)
                if not a:misses+=1
                control+=1
    print('No-spectator reorientation checks',control,'including misses',misses)
    (dest/'corners.txt').write_text(''.join(' '.join(map(str,line))+'\n' for line in corners))
    with (dest/'bend.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['sample','prime','period','mark_failure','time_failure','ordered_failure'])
        writer.writerows(batches)


if __name__=='__main__':
    dest=Path(sys.argv[1])
    folds(dest)
    bend(dest)
