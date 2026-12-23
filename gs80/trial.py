"""Frozen transfer. No oracle for the target-order measurement is passed to inference."""
from pathlib import Path
from random import Random
import json,sys
from panels import draw,layout,systems,oracle
from network import run

def layouts():
    yield layout(6,range(5))
    rng=Random(800678)
    for t in (6,7,8):
        for r in [0,*range(2,t)]:
            for _ in range(8):yield draw(rng,t,r,'fork' if r else 'ordinary')

def starts(spec,read):
    t=spec['t']
    yield 'empty',[]
    if spec['kind']=='ordinary':return
    # The experimenter supplies different packets of prior evidence.
    def label(i):return spec['perm'].index(i)+1
    def bit(*ids):
        g=tuple(sorted(label(j) for j in ids))
        return g,read(g)
    junk=bit(0,1,2*t-1)
    yield 'distractor',[junk]
    support=[[1+2*i,2+2*i] for i in spec['split']]
    x=bit(0,*support[0])
    y=bit(2*t-1,*support[0])
    yield 'first',[x]
    yield 'last',[y]
    yield 'repeat',[x,bit(0,*support[1])]
    yield 'both',[x,y]

def collect(weights):
    for index,spec in enumerate(layouts()):
        d=2*spec['t']
        has={}
        calls=[]
        for tag,sides in systems(spec):
            # The target and all its possible roles include both archives.
            # In transfer, all counts accessible to inference coincide within each task.
            for side,rows in enumerate(sides if index==0 else sides[:1]):
                v,read,log=oracle(rows,d)
                if has:assert v==has
                else:has=v
                for source,prior in starts(spec,read):
                    for whole in (False,True):
                        before=len(log)
                        result=run(v,weights,read,whole,prior)
                        assert [(tuple(g),b) for g,b,_ in result['trace']]==log[before:]
                        calls.append([tag,side,source,int(whole),prior,result])
        yield dict(spec=spec,view=has,calls=calls)

if __name__=='__main__':
    w=json.loads(Path(sys.argv[1]).read_text())
    with Path(sys.argv[2]).open('w') as f:
        for obj in collect(w):print(json.dumps(obj,separators=(',',':')),file=f)
