"""Check the binary end cases directly. Does not import the search program.
Polynomial convolution and long division, with Cartesian words in lexicographic order.
Each record is checked against a separate enumeration of the admissible tuples."""
from pathlib import Path
from itertools import product
from collections import Counter

def functional(c,x):
    return sum((x>>i&1)*(c>>i&1) for i in range(3))%2

def times(a,b,d,poly):
    c=[0]*(2*d-1)
    for i,j in product(range(d),repeat=2):
        c[i+j]+=(a>>i&1)*(b>>j&1)
    for k in reversed(range(d,2*d-1)):
        if c[k]%2:
            for i in poly:c[k-d+i]+=1
    return sum(c[i]%2<<i for i in range(d))

def test():
    degrees=(1,2,3,3)
    polynomials=((0,1),(0,1,2),(0,1,3),(0,2,3))
    wanted=set()
    for mask in range(512):
        c=mask&1,mask>>1&3,mask>>3&7,mask>>6
        if sum(c)%2:wanted.add(c+(1,))
        else:
            if mask:wanted.add(c+(0,))
            wanted.add(c+(2,))
    assert len(wanted)==767
    cells=0
    dims=Counter()
    for line in Path('data/binary.txt').read_text().splitlines():
        z=list(map(int,line.split()))
        c=z[:4]
        b=z[4]
        wanted.remove(tuple(z[:5]))
        k=sum(d for i,d in enumerate(degrees) if c[i])+b-2
        assert k>=0 and len(z)==5+2*k
        dims[k]+=1
        words=[]
        for u in product(*(range(2**d if a else 1) for d,a in zip(degrees,c)),
                         *([range(2)]*b)):
            if 1 in u[:4]:continue
            if (sum(functional(c[i],u[i]) for i in range(4))+(u[-1] if b else 0))%2==0:
                words.append(u)
        assert all(0<=j<len(words) for j in z[5:])
        for i in range(k):
            x=words[z[5+2*i]]
            for j in range(i,k):
                y=words[z[6+2*j]]
                a=sum(functional(c[h],times(x[h],y[h],degrees[h],polynomials[h]))
                      for h in range(4))
                a+=sum(x[4+t]*y[3+b-t] for t in range(b))
                assert a%2==int(i==j)
                cells+=1
    assert not wanted
    print("Binary cores by witness size",sorted(dims.items()))
    print("Verified",sum(dims.values()),"cases and",cells,"diagonal or upper entries")

if __name__=='__main__':test()
