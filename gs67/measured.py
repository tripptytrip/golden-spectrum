"""Rank test on hidden ternary answers from the GS66 panels."""
from collections import Counter
import sys
from pathlib import Path
from observe import hidden, verify
from panels import panels
from rank import centre, eliminate, visible
from recover import axes


def columns(rows):
    normalized = [
        x if x.bit_count() <= 200 else x ^ (2**401 - 1)
        for x in (r ^ rows[0] for r in rows)
    ]
    return {int("".join(t), 2) for t in zip(*(format(x, "0401b") for x in normalized))}


def run(full):
    root = Path("inputs")
    data = list(panels())
    targets = [[r if r>>400==0 else r^((1<<401)-1) for r in rows]
               for _,_,_,rows in data]
    table, listing, groups, perms, qs = hidden(root,401,targets)
    # The tests below only see masked member names and the panel lists.
    obs = centre(table["answers"])
    pooled = sorted(set().union(*table["panels"]))
    assert eliminate((obs[j] for j in pooled),401)[0] == 401
    print(len(pooled),"target groups, pooled rank 401")
    result = [visible(obs,401,p) for p in table["panels"]]
    # Infer the source and, for multiplier-only losses, the step and gap residue.
    def decode(rank,support):
        h = len(support)
        if rank==401:
            return "neither",0,0
        if h==11:
            return "gap",0,0
        assert h>=13
        return "multiplier",(h-11)//2,2 if h%2 else 1
    decoded = [decode(*r) for r in result]
    # Unmask only for scoring.
    move = sum(1<<i for i in range(1,400,2))
    keys = {x^move:i for i,x in enumerate(groups)}
    counts = Counter()
    for (rank,support), j, guess in zip(result,listing,decoded,strict=True):
        g,b,e,_ = data[j]
        assert rank == 401 - (g*pow(b,e,3)%3 == 0)
        expected = 'gap' if g==3 else 'multiplier' if b==3 else 'neither'
        is_multi = expected=='multiplier'
        assert guess == (expected,e if is_multi else 0,g%3 if is_multi else 0)
        counts[expected,rank,len(support),guess[1],guess[2]] += 1
        idx = [keys[x] for x in targets[j]]
        if g==3:
            assert set(support)=={x for i,x in enumerate(idx[:16],1) if i%3}
        assert (eliminate((obs[i] for i in idx[:16]),401)[0]==15) == (g==3)
    print("cause rank support step residue count (0 for unspecified)")
    for k,v in sorted(counts.items()):
        print(*k,v)
    print("All 255 classifications match, including 40 multiplier steps and gap residues.")
    if full:
        masks,n,_ = axes(dict(answers=table['answers'],reference=table['reference']))
        assert n==401 and len(masks)==len(groups)
        assert len(columns(masks))==401 and columns(masks)==columns(groups)
        print("Reference-assisted recovery matches all 401 sign columns.")
        verify(root,401,table,groups,perms,qs)


if __name__=="__main__":
    run("--full" in sys.argv)
