"""Create the offline demonstration with the recovered integer certificate."""
from pathlib import Path
from blind import intersections,decode_counts,decode_loci
from collect import TESTS,M
from observe import order
import sys,json


def main(dst):
    p=order(68,'chain',TESTS)
    words={int(q):w for q,w in (line.split() for line in Path('data/answers.txt').read_text().splitlines())}
    w=[words[q] for q in p]
    matrix=intersections(w)
    ls,sizes=decode_counts(matrix,M)
    _,heights=decode_loci(w)
    permutation=sorted(range(7),key=lambda i:ls[i])
    groups=[heights.index(i) for i in range(7)]
    rows=[''.join(row[i] for row in w) for i in groups]
    data=dict(primes=p,pairs=matrix,sizes=sizes,order=permutation,groups=groups,rows=rows)
    cert=Path('data/quartets.json').read_text()
    q=3**833
    examples=json.loads(cert)
    assert len(examples)==833
    for j,(ids,w,vals) in enumerate(examples):
        assert len(ids)==len(set(ids))==len(vals)==4
        assert sorted(map(abs,w))==[1,2,4,8]
        assert sum(c*int(x) for c,x in zip(w,vals))%q==3**j
    template=Path('viewer.in').read_text()
    assert template.count('@@TABLE@@')==template.count('@@QUARTETS@@')==1
    Path(dst).write_text(template.replace('@@TABLE@@',json.dumps(data)).replace('@@QUARTETS@@',cert.strip()))


if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'explore.html')
