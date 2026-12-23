"""Post-plan constructions. Only the selected prime rows are reused."""
from itertools import product
from pathlib import Path
import json,sys
from hide import order
from direct import make,orbit,prime
from survey import minors
from recover import decode

# Listed witnesses suffice. These were found in a separate search.
small={5:[0,14,13,11,7],
       6:[0,14,13,11,7,16],
       7:[0,41,58,27,14,53,35],
       8:[0,73,45,23,59,103,122,116],
       9:[0,60,35,185,214,142,151,164,77]}

def projective(a,r):
    pts=[x for x in product(range(3),repeat=a+2) if next((v for v in x if v),0)==1]
    t=len(pts)
    assert t==(3**(a+2)-1)//2 and 1<=r<t
    H=[sum(1<<j for j,y in enumerate(pts) if sum(u*v for u,v in zip(x,y))%3==0) for x in pts]
    assert all((x&y).bit_count()==(3**a-1)//2+3**a*(i==j)
               for i,x in enumerate(H) for j,y in enumerate(H))
    rows=[(1<<i)|((x&((1<<r)-1))<<t) for i,x in enumerate(H)]
    for i in range(r+1):
        rows.append(H[i]|(1<<(t+r))|((1<<(t+i+1)) if i+1<r else 0))
    return rows,t,t+r-1

def combined(link):
    out=[]
    prev=None
    for a,r in [(3,120),(2,39),(2,37)]:
        rows,first,last=projective(a,r)
        offset=len(out)
        if link and prev is not None:out[prev]|=1<<(offset+first)
        prev=offset+last
        out.extend(v<<offset for v in rows)
    assert len(out)==400 and len(set(out))==400
    return [0]+out

def hidden(root,d,panels):
    saved=(root/f'primes{d}.txt').read_text().splitlines()
    qs=list(map(int,saved[0].split()))
    subset=[(1<<i)-1 for i in range(d)]+[1<<i for i in range(1,d-1)]
    move=sum(1<<i for i in range(1,d-1,2))
    allm=order(d,'more groups',set(subset).union(*([x^move for x in p] for p in panels)))
    idx={x:i for i,x in enumerate(allm)}
    perms=[order(d,f'more-{x}',[0,1,2]) for x in allm]
    table=[]
    for line in order(d,'more tests',saved[1:]):
        p,_,w=line.split()
        assert prime(int(p))
        v=[int(z) for z in w]
        a=sum(1<<j for j,t in enumerate(v) if t==1)
        b=sum(1<<j for j,t in enumerate(v) if t==2)
        table.append(''.join(str(perm[(a.bit_count()-b.bit_count()+(x&a).bit_count()-(x&b).bit_count())%3])
                              for x,perm in zip(allm,perms)))
    listing=order(d,'target list',range(len(panels)))
    return (dict(answers=table,reference=sorted(idx[x] for x in subset),
                 panels=[sorted(idx[x^move] for x in panels[j]) for j in listing]),
            listing,allm,perms,qs)

def verify(root,d,obs,groups,perms,qs):
    tests=order(d,'more tests',(root/f'primes{d}.txt').read_text().splitlines()[1:])
    src=make(qs,groups)
    for row,line in zip(obs['answers'],tests,strict=True):
        p=int(line.split()[0])
        lines=orbit(p)
        for i,x in enumerate(groups):
            want=perms[i].index(int(row[i]))
            for j,(v,w) in enumerate(src[x]):
                assert ((v*pow(w,-1,p)%p if w%p else p) in lines)==(j==want)
    print(d,len(groups),'groups',3*len(groups)*len(tests),'recurrence answers checked')

def run(root,full):
    for d,targets,want in [(9,list(small.values()),[[1],[1],[2],[2],[3]]),
                            (401,[combined(True),combined(False)],[[512],[74,78,360]])]:
        table,listing,groups,perms,qs=hidden(root,d,targets)
        path=root/f'extra{d}.json'
        if full:
            verify(root,d,table,groups,perms,qs)
            path.write_text(json.dumps(table,separators=(',',':'))+'\n')
        else:assert json.loads(path.read_text())==table
        ans=decode(table)
        def normal(ms):
            return sorted(sum(((v^ms[0])>>i&1)<<j for j,v in enumerate(ms)) for i in range(d))
        corrected=[int(z,16)^(((1<<d)-1) if (p[1]-p[0])%3==2 else 0)
                   for z,p in zip(ans['masks'],perms,strict=True)]
        assert normal(corrected)==normal(groups)
        if d==401:assert len(set(targets[0])&set(targets[1]))==399
        for j,spectrum in sorted(zip(listing,ans['spectra'])):
            m=len(targets[j])
            if d==9:
                padded=targets[j]+[1<<i for i in range(m-1,8)]
                assert minors(padded)==[0]*8+want[j]
            assert spectrum==[0]*(m-len(want[j]))+want[j]
            print(d,'panel',j,'rank',len(spectrum),'depths',[x for x in spectrum if x])
if __name__=='__main__':run(Path(sys.argv[1]),'--full' in sys.argv)
