"""Recover geometry from sets of exactly four positive rows."""
from collections import defaultdict,Counter
from itertools import combinations
from geometry import missing,forced_triangles,project


def four_method(n,sets):
    assert all(c.bit_count()==4 for c in sets)
    absent=missing(3*n,sets)
    groups,total,rounds=forced_triangles(absent)
    # For a pair {a,b}, collect the possible companions of each c.
    # Two different companions rule out a single sign flip from a to b.
    rest=defaultdict(dict)
    blocked={}
    for i,S in enumerate(project(groups,sets)):
        for a,b in combinations(sorted(S),2):
            if (a,b) in blocked:continue
            c,e=sorted(set(S)-{a,b})
            prev=rest[a,b]
            for z,w in ((c,e),(e,c)):
                if z in prev and prev[z][0]!=w:
                    blocked[a,b]=[prev[z][1],i]
                prev[z]=(w,i)
    graph=[set() for _ in range(n)]
    for a,b in combinations(range(n),2):
        if (a,b) not in blocked:
            graph[a].add(b)
            graph[b].add(a)
    info=dict(missing_pairs=sum(z.bit_count() for z in absent)//2,
              candidate_triples=total,forced_rounds=rounds,
              ruled_out=len(blocked),graph_edges=sum(map(len,graph))//2,
              degree_histogram=dict(sorted(Counter(map(len,graph)).items())))
    return groups,graph,info
