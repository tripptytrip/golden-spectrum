"""How many extra groups distinguish the possible responses?
The tests at 401 check the sign construction. The response classes here
are finite congruences and need no prime existence assumption.
"""
from functools import lru_cache
from panels import frame, BASES, panels, STEPS


def options(depth):
    return [(0,0)]+[(j,t) for j in range(depth) for t in (1,2)]


def read(label,level):
    j,t = label
    # Subtract a fixed full extension and orient the query to have
    # lambda/3^level equal to 1 modulo 3.
    if j>level:
        return '-'
    if j<level:
        return 0
    return t


def search(depth,label):
    left,right = 0,depth-1
    probes = []
    while left<=right:
        mid = (left+right)//2
        probes.append(mid)
        answer = read(label,mid)
        if answer=='-':
            left=mid+1
        elif answer:
            return (mid,answer),probes
        elif not mid:
            return (0,0),probes
        else:
            right=mid-1
    raise ValueError("Impossible observations")


@lru_cache(None)
def minimax(states):
    """Enumerate all informative next levels, with no restriction on adaptivity."""
    if len(states)<=1:
        return 0
    best = len(states)
    for level in range(min(j for j,t in states),1+max(j for j,t in states)):
        branches = {}
        for state in states:
            branches.setdefault(read(state,level),[]).append(state)
        if len(branches)>1:
            best = min(best,1+max(minimax(tuple(part)) for part in branches.values()))
    return best


def audit():
    supports,k,controllers = frame()
    j = 1 + STEPS*(BASES[0]+2)
    positions = [0]+[j+5*i+4 for i in range(STEPS)]
    assert [k[i] for i in positions]==[3**e for e in range(11)]
    print("External positions P0 through P10",*positions)
    # The actual bottom rows give the relations on 2e_j. Since g=3
    # and the path triples, the cokernel has order 3^(1+e).
    for g,b,e,rows in panels():
        if g!=3 or b not in (1,3):
            continue
        anchor = rows[6]
        assert anchor>>15==0
        for i,S in enumerate(supports,1):
            assert rows[i+15]^anchor==sum(1<<(15+t) for t in S)
            assert i==max(S) and sum(k[t] for t in S)==0
        coeff = [sum(i*(1-2*(r>>(15+t)&1)) for i,r in enumerate(rows[:16],1))
                 for t in range(len(k))]
        assert sum(a*x for a,x in zip(coeff,k))==2*3**(e+1)
        assert all(a==6 if t in (0,*controllers[3][:e]) else a==0
                   for t,a in enumerate(coeff))
        targets = {min(r,r^(2**401-1)) for r in rows}
        probes = [anchor^(1<<(15+t)) for t in positions[:e+1]]
        assert all(min(r,r^(2**401-1)) not in targets for r in probes)
        assert len(set(probes))==e+1
        depth = e+1
        worst = minimax(tuple(options(depth)))
        print("Depth",depth,"classes",len(options(depth)),"worst case",worst)
        assert worst==depth.bit_length()
    for d in range(1,129):
        cost = 0
        for case in options(d):
            found,path = search(d,case)
            assert found==case
            cost = max(cost,len(path))
        assert cost==d.bit_length()
    print("Every permitted class distinguished in the predicted worst case to depth 128.")


if __name__=='__main__':
    audit()
