"""Count distinct owners of GS13's exclusive primes in its ten-factor example.
Build a temporary copy of the previous scanner with one additional tally.
"""
import csv
import os
from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).resolve().parent
src=root/'inputs'/'primes.cpp'
def inject(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b,1)
code=src.read_text()
code=inject(code,'struct Counts{','struct Counts{\n    int owners[512][3]={};')
code=inject(code,'total+=b.total;',"""total+=b.total;
        for(int j=0;j<512;j++)for(int k=0;k<3;k++)owners[j][k]+=b.owners[j][k];""")
code=inject(code,'int last=-1, count=0;','int owner=-1, last=-1, count=0;')
code=inject(code,'++count;last=a;','++count;last=a;owner=j;')
code=inject(code,'assert(m>=i+1);',"""assert(m>=i+1);
            if(i==9)++c.owners[owner][last];""")
code=inject(code,'if(hi==bound)break;',"""if(hi==bound){
            cerr<<"mask,unit0,unit1,unit2\\n";
            for(int j=0;j<512;j++)cerr<<j<<','<<all.owners[j][0]<<','<<all.owners[j][1]<<','<<all.owners[j][2]<<'\\n';
            break;
        }""")
# At step i the low i sign bits of j are exactly the conjugate choices.
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)
    (path/'coverage.cpp').write_text(code)
    subprocess.run(['g++','-O3','-march=native','-Wall','-Wextra','-Werror','-fopenmp','-std=c++20',
                    'coverage.cpp','-o','owners'],cwd=tmp,check=True)
    out=subprocess.run(['./owners'],cwd=tmp,env={'OMP_NUM_THREADS':'8',**os.environ},capture_output=True,check=True)
    assert out.stdout==(src.parent/'counts.csv').read_bytes()
    counts=list(csv.reader(out.stderr.decode().splitlines()))[1:]
    assert len(counts)==512
    a=[int(z[1]) for z in counts]
    b=[int(v) for z in counts for v in z[2:]]
    assert (sum(a),sum(b))==(5664,585)
    Path('owners.csv').write_bytes(out.stderr)
    for name,col in [('odd',a),('even',b),('both',a+b)]:
        print(name,sum(col),'exclusive primes cover',len(col)-col.count(0),'of',len(col),'pairs. Uncovered',col.count(0))
