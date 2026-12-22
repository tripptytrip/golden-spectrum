"""Anonymous incidence reconstruction. This module never reads a prime,
the original row permutation, a generator or a withheld response."""
from itertools import combinations,product
from collections import Counter,defaultdict
from pathlib import Path
import json,sys
from basics import missing,forced_triangles,frame,moves,Kernel
from shapes import rule,accepts,counts


def matchings(size,sets):
    # Union pairs which would have to be parallel edges if either were an edge.
    edges={p:set() for p in combinations(range(size),2)}
    for row in sets:
        S=set(row)
        for pair in combinations(sorted(S),2):
            edges[pair].add(tuple(sorted(S-set(pair))))
    graph=[set() for _ in range(size)]
    sizes=Counter()
    while edges:
        todo={next(iter(edges))}
        found=set()
        while todo:
            p=todo.pop()
            found.add(p)
            todo.update(edges.pop(p)-found)
        if len({a for p in found for a in p})==2*len(found):
            sizes[len(found)]+=1
            for a,b in found:
                graph[a].add(b)
                graph[b].add(a)
    assert all(len(N)==size.bit_length() for N in graph)
    return graph,dict(sorted(sizes.items()))


def peel(graph):
    # Record a failure of the original GS55 peeling test explicitly.
    try:
        return forced_triangles(graph)
    except AssertionError as e:
        if str(e)!='the missing pairs did not force a unique cover by this test':raise
        return None


def anchors(rows,n,absent,report):
    # The frequency heuristic only chooses a proposed transversal.
    # Every pair must then be witnessed together before we rely on it.
    freq=Counter(x for row in rows for x in row)
    candidates=sorted(range(3*n),key=lambda x:(-freq[x],x))
    A=sorted(candidates[:n])
    assert all(not (absent[a]>>b&1) for a,b in combinations(A,2))
    report['degree_boundary']=[freq[candidates[n-1]],freq[candidates[n]]]
    pos={x:i for i,x in enumerate(A)}
    trans=[tuple(pos[i] for i in row) for row in rows if all(i in pos for i in row)]
    graph,sizes=matchings(n,trans)
    report.update(anchor_only_sets=len(trans),matching_sizes=sizes)
    A=frame(A,graph)
    domain=[({A.index(i)} if i in pos else
              {g for g,a in enumerate(A) if absent[i]>>a&1}) for i in range(3*n)]
    steps=[]
    delta=set(moves(n))
    for _ in range(3*n*n):
        assert all(domain)
        fixed=Counter(next(iter(v)) for v in domain if len(v)==1)
        steps.append(sum(fixed.values()))
        assert max(fixed.values())<=3
        if steps[-1]==3*n:break
        before=sum(map(len,domain))
        for C in domain:
            if len(C)>1:
                C.difference_update(g for g in list(C) if fixed[g]==3)
        for row in rows:
            for a,b in combinations(row,2):
                if len(domain[a])!=1 or len(domain[b])!=1:continue
                u,v=next(iter(domain[a])),next(iter(domain[b]))
                assert u!=v
                i,j=sorted(set(row)-{a,b})
                for x,y in [(i,j),(j,i)]:
                    D=domain[x]
                    D.difference_update((u,v))
                    if u^v in delta:
                        D.intersection_update({w^u^v for w in domain[y]})
                    else:
                        D.difference_update(w for w in list(D) if
                            ((w^u in delta or w^v in delta) and w^u^v not in domain[y]))
                    assert D
        assert sum(map(len,domain))<before
    assert all(len(t)==1 for t in domain)
    report['forced_by_pass']=steps
    B=[[i for i,t in enumerate(domain) if t=={g}] for g in range(n)]
    assert all(len(t)==3 for t in B)
    return B


def group_rows(n,rows,out):
    absent=missing(3*n,[sum(1<<x for x in r) for r in rows])
    out['absent_source_pairs']=sum(t.bit_count() for t in absent)//2
    peeled=peel(absent)
    out['triangle_method']=bool(peeled)
    if not peeled:return anchors(rows,n,absent,out)
    groups,total,rounds=peeled
    out.update(candidate_triangles=total,peel_steps=rounds)
    key={x:g for g,grp in enumerate(groups) for x in grp}
    graph,sizes=matchings(n,[tuple(key[i] for i in row) for row in rows])
    out['matching_sizes']=sizes
    return frame(groups,graph)


def faces(n):
    for i,j in combinations(moves(n),2):
        for x in range(n):
            S=x,x^i,x^j,x^i^j
            if x==min(S):yield S,j==n-1


def infer(groups,rows,out):
    n=len(groups)
    d=n.bit_length()
    byrow={x:(g,v) for g,grp in enumerate(groups) for v,x in enumerate(grp)}
    bucket=defaultdict(list)
    for row in rows:
        E={byrow[x][0]:x for x in row}
        assert len(E)==4
        bucket[tuple(sorted(E))].append(E)
    out['supports']=len(bucket)
    hist=Counter()
    local=Counter()
    K={h:Kernel(groups) for h in (1,-1)}
    for S,fold in faces(n):
        four=bucket.get(tuple(sorted(S)),[])
        hist[len(four)]+=1
        tuples=[]
        for F in four:
            a,b,c,e=(F[i] for i in S)
            tuples.append([byrow[j][1] for j in (a,b,c,e)])
            for h in K:
                if fold and h==-1:K[h].impose(a,c,b,e)
                else:K[h].impose(a,e,b,c)
        choices=sum(len({(a+u*b+v*c+w*e)%3 for a,b,c,e in tuples})<=1
                    for u,v,w in product((1,-1),repeat=3))*(1 if tuples else 3)
        assert choices
        local[choices]+=1
    out.update(square_sizes=dict(sorted(hist.items())),
               local_options=dict(sorted(local.items())),
               dimensions={str(h):k.free.bit_count() for h,k in K.items()})
    assert K[1].free.bit_count()==1 and K[-1].free.bit_count()==d+1
    labels=K[-1].labels(groups)
    # Test every observed support, including those never used in alignment.
    cnt=[0,0]
    for t,examples in bucket.items():
        k=rule(t)
        assert k!=0
        cnt[k==1]+=len(examples)
        for F in examples:
            assert accepts(k,[labels[F[i]] for i in t])
    out.update(rectangles=cnt[0],unrestricted=cnt[1])
    return labels


def predict(groups,labels):
    n=len(groups)
    lookup=[[next(v for v in g if labels[v]==j) for j in range(3)] for g in groups]
    words=set()
    for w in product(range(3),repeat=n.bit_length()):
        targets=[sum((-v if x>>i&1 else v) for i,v in enumerate(w))%3 for x in range(n)]
        words.add(tuple(sorted(lookup[x][u] for x,u in enumerate(targets))))
    assert len(words)==3**n.bit_length()
    return sorted(words)


def solve(rows):
    universe=set().union(*map(set,rows))
    n=len(universe)//3
    assert universe==set(range(3*n)) and n>=16 and n&(n-1)==0
    assert len(rows)==len(set(rows)) and all(len(set(r))==len(r)==4 for r in rows)
    report=dict(rows=3*n,sets=len(rows))
    groups=group_rows(n,rows,report)
    labels=infer(groups,rows,report)
    predicted=predict(groups,labels)
    report['global_patterns']=len(predicted)
    return report,groups,labels,predicted


def read(path):
    return [tuple(map(int,l.split())) for l in path.read_text().splitlines()]


def run(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    summary={}
    for d in [5,6,7]:
        for stage in ('first','early'):
            key=f'{stage}{d}'
            info,groups,labels,words=solve(read(folder/(key+'.txt')))
            summary[key]=info
            (out/(key+'.map')).write_text(''.join(' '.join(str(next(x for x in g if labels[x]==k))
                                  for k in range(3))+'\n' for g in groups))
            text=''.join(' '.join(map(str,w))+'\n' for w in words)
            target=out/f'predicted{d}.txt'
            if stage=='early':assert target.read_text()==text
            target.write_text(text)
            print(key,info,flush=True)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':
    assert __debug__
    run(Path(sys.argv[1]),Path(sys.argv[2]))
