"""Check the finite part of the one-column obstruction from proof.md."""
from collections import Counter
from itertools import combinations
from math import comb
from codes import read_catalogue, DIST

def connected(words,d):
    todo=set(range(1,len(words)))
    order=[0]
    for i in order:
        new={j for j in todo if (words[i]^words[j]).bit_count()==d}
        todo.difference_update(new)
        order.extend(new)
    return len(order)

def main():
    # Slicing a 12-bit distance-two code by three selected unit questions.
    capacity2=2**(12-3-1)
    # A 15-bit distance-three code would give this many disjoint radius-one words.
    capacity3=2**(15-5)
    for d,n,t,cap,weight_limit,needed in [
        (2,12,3,capacity2,3*512,1536),
        (3,15,5,capacity3,(15-1)*5*512+5*1536,16*1536)]:
        minimum=0
        for j in range(t+1):
            count=min(needed,cap*comb(t,j))
            minimum+=count*j
            needed-=count
        assert needed==0 and minimum>weight_limit
        print('distance',d,'length',n,'maximum weight allowed',weight_limit,'minimum needed',minimum)
    data=read_catalogue()
    for name in ('base','p16','add17'):
        w=[int(r[name],2) for r in data]
        assert connected(w,DIST[name])==1536
        triple=Counter(sum(v.bit_count()%2 for v in w[j:j+3]) for j in range(0,len(w),3))
        assert triple=={1:256,2:256}
        print(name,'connected vertices',len(w),'one odd per triple',triple[1],'two odd per triple',triple[2])
    assert all(r['p18'].startswith(r['p16']) and r['add13'].startswith(r['base'])
               and r['add17'].startswith(r['base']) for r in data)
    print('All three prefix relationships passed.')
    bymask=[int(row['p16'][:11],2) for row in data[::3]]
    assert len(set(bymask))==512
    def supports(v):
        return {data[3*v+i]['p16'][11:] for i in range(3)}
    for i,j in combinations(range(512),2):
        x=bymask[i]^bymask[j]
        assert len({(x>>7).bit_count()%2,((x>>3)&15).bit_count()%2,(x&7).bit_count()%2})==1
        if x.bit_count()==2:
            g=i^j
            assert sum(((g>>k)^(g>>6))&1 for k in (0,5,9))==2
            assert supports(i).isdisjoint(supports(j))
    for i,row in enumerate(data):
        mask=i//3
        sign=[1-2*((mask>>k)&1) for k in range(10)]
        F=sign[2]+sign[3]-sign[5]+sign[6]-sign[8]
        selectors=[F+sign[0],F-sign[0],F+sign[6]+sign[5],F+sign[6]-sign[5],
                   F-sign[6]+sign[9],F-sign[6]-sign[9]]
        assert row['p18'][11:16]+row['p18'][17]==''.join(str(int(v%3==i%3)) for v in selectors)
    print('All sign blocks, normalized sign changes and six unit selectors passed.')
if __name__=='__main__':main()
