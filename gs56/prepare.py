"""Observer, kept separate from inference. Sets are deduplicated by scan.cpp."""
from pathlib import Path
from random import Random
import sys

def prepare(stage,raw,out):
    panels={d:[] for d in (5,6,7)}
    rng=Random(5601)
    keys={}
    for d in panels:
        ids=list(range(3<<(d-1)))
        rng.shuffle(ids)
        keys[d]=ids
        if stage=='early':
            (out/f'key{d}.txt').write_text(' '.join(map(str,ids))+'\n')
    with raw.open() as f:
        for line in f:
            d,p,s=line.split()
            d=int(d)
            assert len(s)==len(keys[d])
            hit=sorted(keys[d][k] for k,x in enumerate(s) if x=='1')
            assert len(hit)==(4 if stage=='early' else 1<<(d-1))
            panels[d].append((int(p),hit))
    for d,rows in panels.items():
        rng.shuffle(rows)
        (out/f'{stage}{d}.txt').write_text(''.join(' '.join(map(str,w))+'\n' for p,w in rows))
        (out/f'{stage}{d}.primes').write_text(''.join(str(p)+'\n' for p,w in rows))
        if stage=='early':
            (out/f'first{d}.txt').write_text(''.join(' '.join(map(str,w))+'\n' for p,w in rows if p<=100000000))

if __name__=='__main__':
    prepare(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]))
