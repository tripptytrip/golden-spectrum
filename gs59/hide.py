"""Create the observations. The decoder operates in a different process."""
from pathlib import Path
import json,sys
from hashlib import sha256

sizes=(5,9,41,401)
def order(d,label,items):
    def key(x):
        return sha256(f'gs59/{d}/{label}/{x}'.encode('ascii')).digest()
    return sorted(items,key=key)

def block(d,chains,deficient=False):
    """Masks, last coordinate positive, before an overall sign translation."""
    n=(d-1)//4
    assert d==4*n+1 and 0<=sum(chains)<=n
    result=[0]+[1<<i for i in range(4*(n-sum(chains)))]
    for length in chains:
        for b in range(length):
            shift=len(result)-1
            for i in range(4):
                v=(15^(1<<i)) if not deficient or shift else (1<<i if i else 0)
                if i==0 and b+1<length:v|=16
                result.append(v<<shift)
    assert len(set(result))==len(result)==d
    return result

def targets(d):
    n=(d-1)//4
    yield 'unit',block(d,[]),[]
    for length in range(1,n+1):
        yield f'chain-{length}',block(d,[length]),[length]
    if n>=2:
        yield 'separate',block(d,[1]*n),[1]*n
        yield 'deficient',block(d,[n],True),None
    if n>2:
        for j,parts in enumerate([[n//2,n-n//2],[1,2,n-3],[2]*(n//2)]):
            yield f'mixed-{j}',block(d,parts),sorted(parts)

def construct(root,d):
    lines=(root/f'primes{d}.txt').read_text().splitlines()
    ref=[(1<<j)-1 for j in range(d)]+[1<<i for i in range(1,d-1)]
    assert len(set(ref))==2*d-2
    translate=sum(1<<i for i in range(0,d-1,2))
    panels={name:[x^translate for x in row] for name,row,_ in targets(d)}
    groups=order(d,'groups',set(ref).union(*panels.values()))
    index={x:i for i,x in enumerate(groups)}
    labels=[order(d,f'name-{x}',range(3)) for x in groups]
    names=order(d,'panels',panels)
    tests=order(d,'tests',lines[1:])
    answers=[]
    for line in tests:
        p,_,word=line.split()
        assert len(word)==d
        a=int(''.join('1' if c=='1' else '0' for c in reversed(word)),2)
        b=int(''.join('1' if c=='2' else '0' for c in reversed(word)),2)
        v=a.bit_count()-b.bit_count()
        answers.append(''.join(str(perm[(v+(a&x).bit_count()-(b&x).bit_count())%3])
                               for x,perm in zip(groups,labels)))
    hidden=dict(answers=answers,reference=sorted(index[x] for x in ref),
                panels=[sorted(index[x] for x in panels[name]) for name in names])
    info=dict(groups=groups,labels=labels,names=names,primes=[int(t.split()[0]) for t in tests])
    return hidden,info

if __name__=='__main__':
    for d in sizes:
        table,_=construct(Path(sys.argv[1]),d)
        Path(sys.argv[1],f'blind{d}.json').write_text(json.dumps(table,separators=(',',':'))+'\n')
        print(d,len(table['reference']),len(table['answers']),len(table['answers'][0]),len(table['panels']))
