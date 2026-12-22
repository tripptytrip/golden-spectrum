"""Separate observer. Save chronological trials on randomly renamed rows."""
from pathlib import Path
from random import Random
import gzip,sys


def save(path,lines):
    with path.open('wb') as f,gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as out:
        for s in lines:
            out.write((s+'\n').encode('ascii'))


def batch(raw,out,d):
    n=1<<(d-1)
    order=list(range(3*n))
    Random(550000+d).shuffle(order)
    name='observed' if d>=8 else 'witness'
    series={k:[] for k in (('early','sparse','reserved') if d>=8 else ('four',))}
    late={}
    cnt=0
    with (raw/f'{name}{d}').open() as f:
        for line in f:
            prime,word=line.split()
            p=int(prime)
            if d<8:
                row=int(word,16)
                assert row.bit_count()==4
                keys=['four']
            else:
                w=word.count('1')
                if p>21000000:
                    assert w==n
                    cnt+=1
                    if word in late:continue
                    late[word]=p
                    keys=['reserved']
                else:
                    if w in (0,n,3*n):continue
                    keys=[]
                    if p<=91099:keys.append('early')
                    if 2*w<n and w%3:keys.append('sparse')
                row=int(word[::-1],2)
            assert row.bit_length()<=3*n
            bits=0
            while row:
                i=row&-row
                bits|=1<<order[i.bit_length()-1]
                row-=i
            for key in keys:series[key].append((p,bits))
    for key,items in series.items():
        save(out/f'{key}{d}.txt.gz',(f'{v:0{3*n//4}x}' for p,v in items))
        (out/f'{key}{d}.primes').write_text(''.join(f'{p}\n' for p,v in items))
    (out/f'key{d}.txt').write_text(' '.join(map(str,order))+'\n')
    if cnt:print(d,'factors,',cnt,'withheld primes,',len(late),'distinct patterns.')


if __name__=='__main__':
    assert __debug__
    raw,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    for d in (10,8,5,6):batch(raw,out,d)
