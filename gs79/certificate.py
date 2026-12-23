"""Follow-up. Enumerate all distance-three tables for the GS78 pair counts.
No parity family assumption and no information above order two during enumeration."""
from fractions import Fraction
from itertools import combinations,product
from math import gcd,lcm
from pathlib import Path
import json,sys

N=13
J=range(N)
E=range(2,12,2)
def sign(x,j):
    return 1-2*((x>>(12-j))&1)

V=[tuple(sign(x,j) for j in J) for x in range(4096)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def distant(x,y):return (x^y).bit_count()>=3

def gram(view):
    assert view['n']==507 and view['d']==12
    G=[[39]*N for _ in J]
    for (i,j),a in zip(combinations(J,2),view['sums'],strict=True):
        f=9 if i else 11
        assert a%f==0
        G[i][j]=G[j][i]=a//f
    return G

def subtract(G,rows):
    cols=list(zip(*(V[x] for x in rows)))
    return [[G[i][j]-dot(cols[i],cols[j]) for j in J] for i in J]

def positive(G):
    # Successive Schur complements, rescaled by positive integers.
    while G:
        a=G[0][0]
        if a<0:return False
        if a==0:
            if any(G[0]):return False
            G=[row[1:] for row in G[1:]]
        else:
            H=[
                [a*y-row[0]*v for y,v in zip(row[1:],G[0][1:])] for row in G[1:]]
            div=gcd(*(z for r in H for z in r)) or 1
            G=[[z//div for z in row] for row in H]
    return True

def inverse(G):
    A=[[Fraction(v) for v in row]+[Fraction(int(j==i)) for j in J] for i,row in enumerate(G)]
    for i in J:
        pivot=A[i][i]
        assert pivot>0
        A[i]=[x/pivot for x in A[i]]
        for j in J:
            if i!=j:A[j]=[x-A[j][i]*y for x,y in zip(A[j],A[i])]
    q=lcm(*(x.denominator for row in A for x in row))
    Q=[[int(q*x) for x in row[N:]] for row in A]
    assert all(dot(G[i],Q[j])==q*(i==j) for i in J for j in J)
    return q,Q

def slices(G):
    # Seven rows where question 12 is one. Their column sums are fixed.
    target=[(G[0][j]-G[12][j])//2 for j in J]
    assert target[0]==7 and target[4]==-7
    q,Q=inverse(G)
    pool={}
    for x in range(1,4096,2):
        if V[x][4]!=-1:continue
        w=[dot(row,V[x]) for row in Q]
        gap=q-dot(V[x],w)
        if gap>=0:pool[x]=(gap,w)
    adj={x:set() for x in pool}
    for x,y in combinations(pool,2):
        a,u=pool[x]
        b,v=pool[y]
        if distant(x,y) and dot(u,V[y])**2<=a*b:adj[x].add(y)
    print('Single-row candidates',len(pool),'compatible pairs',sum(map(len,adj.values())))
    def walk(chosen,rem,total):
        need=7-len(chosen)
        if len(rem)<need or any(abs(z)>need for z in total):return
        if not need:
            yield chosen
            return
        for x in sorted(rem):
            yield from walk(chosen+(x,),rem&adj[x],[a-b for a,b in zip(total,V[x])])
    yield from walk((),set(pool),target)

def small(H):
    # All labelled fillings with r<=4 rows. Repetitions of row orders are harmless.
    r=H[0][0]
    assert 0<=r<=4
    if any(abs(z)>r for row in H for z in row):return
    cols=[(1,)*r]
    def visit():
        j=len(cols)
        if j==N:
            yield tuple(sum((u<0)<<(12-i) for i,u in enumerate(row)) for row in zip(*cols))
            return
        for v in product((-1,1),repeat=r):
            if all(dot(v,w)==H[i][j] for i,w in enumerate(cols)):
                cols.append(v)
                yield from visit()
                cols.pop()
    yield from visit()

def finish(G,seven,H):
    # A row with bit 12 zero is regular when 2=3, 4=5, 6=7, 8=9 and 10=11.
    violations={i:(32-H[i][i+1])//2 for i in E}
    assert H[0][0]==32 and H[0][12]==32 and violations[2]==violations[4]==0
    overlap=(H[8][10]-H[8][11]-H[9][10]+H[9][11])//4
    assert overlap==violations[8]==violations[10]
    bound=violations[6]+violations[8]
    assert bound<=4
    regular=[[],[]]
    for x in range(0,4096,2):
        if any(V[x][i]!=V[x][i+1] for i in E):continue
        if not all(distant(x,y) for y in seven):continue
        parity=sum(V[x][i]<0 for i in [1,*E])%2
        regular[parity].append(x)
    # With at most four holes the 5-cube on the repeated bits is connected.
    # Within occupied vertices, distance >=3 forces bit 1 to flip along every edge.
    print('Slice',*seven,'at most',bound,'irregular. Regular candidates per parity',*map(len,regular))
    for options in regular:
        for r in range(bound+1):
            for core in combinations(options,32-r):
                for rest in small(subtract(H,core)):
                    rows=tuple(sorted(seven+core+rest))
                    if all(distant(x,y) for x,y in combinations(rows,2)):
                        assert len(rows)==39 and all(not any(a) for a in subtract(G,rows))
                        yield rows

def identify(view):
    G=gram(view)
    all7=list(slices(G))
    possible=set()
    survived=0
    for seven in all7:
        H=subtract(G,seven)
        if positive(H):
            survived+=1
            possible.update(finish(G,seven,H))
    print('Cliques with correct sums',len(all7),'positive semidefinite remainders',survived)
    print('Distinct distance-three completions from pairs',len(possible))
    return sorted(possible)

if __name__=='__main__':
    base,out=map(Path,sys.argv[1:3])
    v=json.loads((base/'low.jsonl').read_text().splitlines()[2])
    worlds=identify(v)
    assert len(worlds)==2
    (out/'worlds.json').write_text(json.dumps(worlds,separators=(',',':'))+'\n')
