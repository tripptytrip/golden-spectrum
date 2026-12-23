"""Export the four-term examples and the 833 actual sets of values for offline use."""
from pathlib import Path
import json,sys
from relations import extract,entries
from decode import dot


def payload():
    doc=json.loads(Path('inputs/anonymous.json').read_text())
    out=json.loads(Path('data/decoded.json').read_text())
    c=doc['groups']
    rel=extract(c,Path('data/candidates.txt').read_text(),401,False)
    piv={a.bit_length()-1:j for j,(a,b) in enumerate(rel) if not b and a.bit_count()==1}
    short=[]
    def length(i):
        a,b=rel[i]
        return (a|b).bit_count()
    for i in range(len(c)):
        if length(i)==3:
            short.append([i,sorted([piv[k],v] for k,v in entries(rel[i]))])
    used={j for j in range(len(c)) if length(j)<=3}
    assert len(used)==800 and len(short)==399
    x=out['values']
    fixed=set.intersection(*map(set,doc['panels']))
    assert set.union(*map(set,doc['panels']))==set(range(len(c)))-used
    q={}
    for panel,(e,w) in zip(doc['panels'],out['results'],strict=True):
        if e==833:continue
        ids=sorted(set(panel)-fixed)
        vals=[x[i] for i in ids]
        assert dot(w,list(map(int,vals)))%(3**833)==3**e
        q[e]=[ids,w,vals,[length(i) for i in ids]]
    assert [int(t)%3!=0 for t in q[832][2]]==[True]*4
    return {'groups':{i:c[i] for i in sorted(used)},'short':short,'quartets':[q[e] for e in range(833)]}


if __name__=='__main__':
    page=Path('viewer.in').read_text()
    Path(sys.argv[1]).write_text(page.replace('@@DATA@@',json.dumps(payload(),separators=(',',':'))))
