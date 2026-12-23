"""Minimax for policies completing one column at a time. M is never queried."""
from collections import defaultdict
import json, sys
from functools import lru_cache
from itertools import permutations, product
from plane import bits, indices, letters, subsets
from certify import all_pairs, extend, possible

@lru_cache(None)
def signatures(lines):
    return tuple(bits(j for j,b in enumerate(lines) if (b>>i)&1) for i in range(13))

@lru_cache(None)
def rename(lines):
    # Rename tests first. Keep M and sort the twelve other signatures.
    rows=signatures(lines)
    tied=defaultdict(list)
    for b in lines:
        key=(b>>12,tuple(sorted(rows[i].bit_count() for i in indices(b))))
        tied[key].append(b)
    best=None
    for cols in product(*(permutations(tied[k]) for k in sorted(tied))):
        seq=sum(cols,())
        sig=signatures(seq)
        code=tuple(sorted(sig[:12]))+sig[12:]
        if best is None or code<best:
            best=code
            order=tuple(sorted(range(12),key=lambda i:sig[i]))+(12,)
    return tuple(bits(i for i,x in enumerate(best) if x>>j&1) for j in range(len(lines))),order

def canonical(lines):return rename(lines)[0]

def allowed(lines,b):
    if any((b&h).bit_count()!=1 for h in lines):
        return False
    left=all_pairs
    for h in lines+(b,):left^=possible[h]
    return next(extend(left),None) is not None

def options(lines):
    # Every permutation inside a visible signature class preserves the state.
    buckets=defaultdict(int)
    for i,s in enumerate(signatures(lines)[:12]):buckets[s]|=1<<i
    groups=tuple(buckets.values())+(4096,)
    orbits=defaultdict(list)
    for b in subsets(4):
        orbits[b if check_all else tuple((b&g).bit_count() for g in groups)].append(b)
    candidates={}
    for orbit in orbits.values():
        b=orbit[0]
        if not allowed(lines,b):continue
        child=lines+(b,)
        cost=0 if len(set(signatures(child)))==13 else solve(canonical(child))
        for c in orbit:candidates[c]=cost
    return candidates,tuple(1<<i for i in range(12)) if check_all else groups[:-1]

check_all=False
records={}
policy={}
@lru_cache(None)
def solve(lines):
    assert len(lines)<=7
    cand,groups=options(lines)
    # Bit t at a node stands for the t-th possible next line.
    prices=list(cand.values())
    yes=[bits(t for t,b in enumerate(cand) if b>>i&1) for i in range(12)]
    terminal=defaultdict(int)
    if len(lines)>=5:
        for t,b in enumerate(cand):
            if prices[t]==0:
                left=all_pairs
                for h in lines+(b,):left^=possible[h]
                extra,=extend(left)
                terminal[tuple(sorted(extra+(b,)))]|=1<<t
    choices={}
    @lru_cache(None)
    def tree(pool):
        if pool.bit_count()==1:
            return prices[pool.bit_length()-1]
        if any(pool & end==pool for end in terminal.values()):return 0
        best=1000
        for g in groups:
            # Any two unqueried rows with the same earlier responses can be
            # interchanged. Skip constant rows and keep one informative split.
            for i in indices(g):
                hit=pool&yes[i]
                if hit and hit!=pool:
                    value=1+max(tree(hit),tree(pool^hit))
                    if value<best:best=value;choices[pool]=(i,hit)
                    break
        assert best<1000
        return best
    result=tree((1<<len(cand))-1)
    records[lines]=(len(cand),min(prices),max(prices),tree.cache_info().misses,result)
    if not check_all:
        # Export a strategy for the interactive experiment. Prefer completing
        # the last line as well if that has the same cost.
        line_names=list(cand)
        def export(pool):
            if pool in choices:
                i,hit=choices[pool]
                return [i,export(pool^hit),export(hit)]
            b=line_names[(pool&-pool).bit_length()-1]
            if not tree(pool):
                result,=[v for v,m in terminal.items() if pool&m==pool]
                return {"done":list(result)}
            assert pool.bit_count()==1
            state,order=rename(lines+(b,))
            return {"b":b,"next":list(records).index(state),"order":order}
        policy[lines]=export((1<<len(cand))-1)
    tree.cache_clear()
    return result

if __name__=='__main__':
    check_all=sys.argv[1]=="--all"
    value=solve(())
    assert value==54 and len(records)==46
    if not check_all:
        entries=[{"lines":state,"cost":rec[-1],"tree":policy[state]} for state,rec in records.items()]
        assert entries[-1]["lines"]==()
        with open(sys.argv[1],"w",encoding="utf-8") as f:
            json.dump(entries,f,separators=(",",":"))
            f.write("\n")
    print("known | full lines | options | min child | max child | pools | cost")
    for state in sorted(records,key=lambda x:(len(x),x)):
        print(len(state),','.join(map(letters,state)) or '-',*records[state])
    print("Nonterminal states",len(records),"answer pools",sum(d[3] for d in records.values()))
    print("Optimal worst case with full successive tests",value)
