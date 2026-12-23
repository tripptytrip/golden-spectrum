"""Render the interactive order experiment with the saved opening scores."""
from pathlib import Path
import json,sys
from audit import read
from panels import sweep,signed

def build(folder,out):
    keys=read(folder/'key.json')
    bench=read(folder/'benchmark.json')
    weight=read(folder/'weights.json')
    def setting(x,y,t,cols):
        obs=[keys[x+'-01'],keys[y+'-01']]
        scores=[bench[tag+'-01-1']["costs"] for tag in (x,y)]
        return dict(rows=obs,order=t,cols=cols,costs=scores)
    base=setting("original","partner",3,[2,7,8])
    same=setting("known4a","known4b",4,[1,2,4,6])
    source=[base,*read(folder/'openings.json'),same]
    panels=[]
    for i,p in enumerate(source):
        a,b=p['rows']
        t=p['order']
        start=2 if i in (0,4) else 3
        d=len(a[0])
        histories=[sweep(rows) for rows in (a,b)]
        levels=[]
        for q in range(start,t+1):
            cols=p["cols"][:q]
            s=[signed(x,[j-1 for j in cols]) for x in histories]
            assert (s[0]==s[1])==(q<t)
            levels.append(dict(order=q,cols=cols,even=[(v+len(histories[0]))//2 for v in s]))
        choice=[[1,8],[1,6],[5,9],[1,8],[4,5]][i]
        wins=[[j+1 for j,x in enumerate(row) if x==min(row)] for row in p["costs"]]
        print("Panel",i+1,"order",t,"showing from",start,"counts",levels[-1]["even"],"openers",wins)
        panels.append(dict(d=d,k=len(a),n=len(histories[0]),levels=levels,cost=p["costs"],pair=choice))
    data=json.dumps(dict(panels=panels,head=weight["head"]),separators=(',',':'))
    out.write_text(Path(__file__).with_name('viewer.in').read_text().replace('@@DATA@@',data))
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
