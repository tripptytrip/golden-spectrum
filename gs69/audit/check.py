"""Score a finished answer on the original GS62 design. Run inside audit/."""
from pathlib import Path
import json
import sys
from hashlib import sha256
from design import catalogue
from observe import hidden, verify
from truth import authority
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare import strip


def score():
    root=Path('inputs')
    obs,order,groups,perms,qs=hidden(root,401,catalogue(root))
    blind=json.loads(Path('../inputs/anonymous.json').read_text())
    assert strip(obs)==blind
    print('Anonymous table and shuffled panel memberships agree with GS62.')
    out=json.loads(Path('../data/decoded.json').read_text())
    x=list(map(int,out['values']))
    assert [e for e,w in out['results']]==order
    dot=authority()
    q=3**max(order)
    expected=[]
    move=sum(1<<j for j in range(1,400,2))
    for i,r in enumerate(groups):
        name=next(int(w[i]) for w in obs['answers'] if w[i]!=obs['answers'][0][i])
        slope=perms[i].index(name)-perms[i].index(int(obs['answers'][0][i]))
        expected.append(dot(r^move)*(1 if slope%3==1 else -1)%q)
    j=next(j for j,t in enumerate(expected) if t%3)
    unit=pow(expected[j],-1,q)*x[j]%q
    assert unit%3 and all((a*unit-b)%q==0 for a,b in zip(expected,x,strict=True))
    print(len(order),'depths correct.',len(x),'values agree up to one unit modulo 3^833.')
    common=set.intersection(*map(set,blind['panels']))
    table={}
    for panel,(e,w) in zip(blind['panels'],out['results'],strict=True):
        ids=sorted(set(panel)-common)
        if e<833:
            table[e]=[ids,w,[str(x[i]) for i in ids]]
    text=json.dumps([table[e] for e in range(833)],separators=(',',':'))+'\n'
    assert sha256(text.encode()).hexdigest()=='0773d1dfd1188433cf54febb472d6b4cb8c431cacdcafb101a2df498f10a60cf'
    print('All 3332 weighted contributions reproduce the GS68 quartet file digest.')
    if '--full' in sys.argv:
        verify(root,401,obs,groups,perms,qs)


if __name__=='__main__':
    score()
