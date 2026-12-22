"""Finite checks for the tree classification, independent of the prime scan."""
from collections import Counter
from itertools import combinations
from math import comb
from cubes import FACES,possibilities
from basics import positions
import json


def cube_splits():
    # In each compatible cube, an edge direction may receive conflicting
    # signs from its two incident faces. Check all 512 homogeneous cases.
    profiles=Counter()
    for z in possibilities():
        tags={}
        for F,a in zip(FACES,z):
            for i,j in combinations(range(4),2):
                p,q=F[i],F[j]
                if p^q in (1,2,4):
                    tags.setdefault((p,q),[]).append(1 if a[i]!=a[j] else -1)
        assert len(tags)==12 and all(len(v)==2 for v in tags.values())
        diffs=tuple(sum(a!=b for (p,q),(a,b) in tags.items() if p^q==i)
                    for i in [1,2,4])
        profiles[diffs]+=1
    assert profiles==Counter({(0,0,0):128,(4,0,0):128,(0,4,0):128,(0,0,4):128})
    return sorted(profiles.items())


def canonical(V):
    return min(tuple(sorted(a^x for x in V)) for a in V)


def expand(V,d):
    # Split one vertex and distribute the branches between the two ends
    # of a new edge. Hold the first incident branch fixed to avoid reflection.
    z=1<<(d-1)
    for a in V:
        incident=[b^a for b in V if (b^a).bit_count()==1]
        halves=[0]
        for i in incident[1:]:halves+=[v^i for v in halves]
        for mask in halves:
            yield canonical([v^(z if mask&(v^a) else 0) for v in V]+[a^z])


def marked_count(d,k):
    return comb(d+1,k)*k**(d-k)*(d+1-k)**(k-1)//(d+1)


def profile(V,d):
    # Each direction is an edge of the tree. Recover the signs at an
    # endpoint of the folded cube from the missing pair on every square.
    faces={}
    for i,j in combinations(range(d),2):
        found=0
        for x in V:found|=1<<(((x>>i)&1)*2+((x>>j)&1))
        assert found.bit_count()==3
        u=(found^15).bit_length()-1
        faces[i,j]=u>>1
        faces[j,i]=u&1
    key=[]
    for i in range(d):
        row=[faces[i,j] for j in range(d) if j!=i]
        key.append(sum((b^row[0])<<j for j,b in enumerate(row)))
    return tuple(key)


def min_collision(V,d,colour):
    # Test each possible folded displacement by evaluating the characters
    # on its support. Proportional rows mean a fixed permutation of labels.
    M=[v for v in V if v.bit_count()%2==colour]
    a=M[0]
    parts=[v^a for v in M[1:]]
    m=(1<<d)-1
    bad=[min(t.bit_count(),d-t.bit_count()) for t in range(1,(m+1)//2)
         if not any((t&x).bit_count()%2 for x in parts)]
    assert len(bad)==2**(d-len(M))-1
    degrees=[sum((v^w).bit_count()==1 for w in M) for v in V if v not in M]
    assert sum(degrees)==d
    assert (min(bad) if bad else d)==min(degrees)
    return len(M),min(bad) if bad else 0


def verify():
    report={'cube_splits':cube_splits()}
    trees={(0,1,2)}
    for d in range(3,11):
        theoretical=[marked_count(d,k) for k in range(1,d+1)]
        assert sum(theoretical)==2*(d+1)**(d-2)
        record=dict(marked_by_size=theoretical,total=sum(theoretical))
        if d<=7:
            trees={W for V in trees for W in expand(V,d)}
            assert len(trees)==(d+1)**(d-2)
            classes={profile(V,d) for V in trees}
            assert len(classes)==len(trees)
            census=Counter()
            for V in trees:
                for flag in (0,1):
                    census[min_collision(V,d,flag)]+=1
            assert [sum(v for (c,r),v in census.items() if c==k)
                    for k in range(1,d+1)]==theoretical
            record.update(trees_enumerated=len(trees),histogram=sorted(census.items()))
        report[d]=record
    return report


if __name__=='__main__':
    assert __debug__
    print(json.dumps(verify(),indent=2))
