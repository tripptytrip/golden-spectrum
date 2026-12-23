"""Elimination in F3. Rows index tests, columns index groups.
The baseline and the names of the three members can be arbitrary.
"""
from recover import bits, add, pm, val


def centre(words):
    return [bits(int(x) - int(c[0]) for x in c[1:]) for c in zip(*words, strict=True)]


def eliminate(columns, n, track=False):
    # Include the identity below the matrix to keep a basis of relations.
    mask = (1 << n) - 1
    basis, relations = {}, []
    for j, (a,b) in enumerate(columns):
        if track:
            a |= 1 << (n+j)
        while (r := (a|b) & mask):
            i = (r & -r).bit_length()-1
            k = 1 if a >> i & 1 else -1
            if i not in basis:
                basis[i] = pm((a,b),k)
                break
            a,b = add((a,b),pm(basis[i],-k))
        else:
            if track:
                relations.append((a >> n,b >> n))
    return len(basis), relations


def visible(columns, n, panel):
    size, rels = eliminate((columns[i] for i in panel), n, True)
    if size == len(panel):
        return size, []
    assert len(rels)==1
    v, = rels
    support = [j for j in range(len(panel)) if val(v,j)]
    # Check the certificate against every test.
    s = (0,0)
    for j in support:
        s = add(s,pm(columns[panel[j]],val(v,j)))
    assert s == (0,0)
    return size, [panel[j] for j in support]
