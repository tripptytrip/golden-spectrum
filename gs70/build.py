from pathlib import Path
import json,csv,sys


def payload():
    bent=[]
    for line in Path('data/corners.txt').read_text().splitlines():
        p,T,*v=map(int,line.split())
        assert len(v)==16
        bent.append([p,T,[3*j+u for u,j in zip(v[::2],v[1::2])]])
    folds={}
    for row in list(csv.reader(Path('data/folds.csv').open()))[1:]:
        p,T,D,u,j,v,k,a=map(int,row)
        assert (u+v)%3==0 and (j+k+1+(u+v)//3)%T==a
        folds.setdefault(p,[T,[]])[1].append([D,u,j,v,k,a])
    trials=[]
    for r,name in zip(json.loads(Path('data/single.json').read_text()),('development','holdout')):
        ps=map(int,(Path('data')/(name+'-primes.txt')).read_text().splitlines()[0].split())
        ts=[int(x.split()[0]) for x in (Path('data')/(name+'.txt')).read_text().splitlines()]
        trials.append([[p,T,a['distinct'],a['counts']] for p,T,a in zip(ps,ts,r['batch'],strict=True)])
    return dict(bent=bent,folds=folds,trials=trials)


if __name__=='__main__':
    s=Path('viewer.in').read_text()
    Path(sys.argv[1]).write_text(s.replace('@@TABLE@@',json.dumps(payload(),separators=(',',':'))))
