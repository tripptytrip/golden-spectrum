"""Surround the nested balances by binary rows that change depth one step at a time.
Masks have a one at the negative signs, with column 0 in the least significant bit.
"""
from doubling import make, signs


def mask(js):
    return sum(1 << j for j in js)


def path_data(n, E, order=None, variant="standard"):
    assert E >= 0
    if order is None:
        order = n+1+3*E
    assert order >= n+1+3*E
    b = make(n, variant)
    assert b.weights[:2] == (1,2)
    base = next(c for c in b.columns if {1,2,3} <= c)
    L = order - n + 1
    # External positions S, P0, then X_i,Y_i,P_(i+1), then any padding.
    k = [-1,1]
    supports = [(0,1)]
    debit = [0]
    for i in range(E):
        p = 1+3*i
        debit.extend([p+1,p+2])
        supports.extend([(p,p+1), (p,p+2), (*debit,p+3)])
        k.extend([-3**i, -3**i, 3**(i+1)])
    for j in range(len(k), L):
        k.append(0)
        supports.append((j,))
    # The (L-1) x L support matrix has a triangular unit minor after dropping S.
    assert len(k) == L and len(supports) == L-1
    for j,s in enumerate(supports,1):
        assert len(set(s)) == len(s) and min(s) >= 0 and max(s) == j
        assert sum(k[i] for i in s) == 0
    rows = []
    for i,r in enumerate(signs(b),1):
        m = mask(j for j,s in enumerate(r) if s < 0)
        if i not in base:
            m |= ((1<<L)-1) << (n-1)
        rows.append(m)
    assert rows[2] == 0
    rows += [mask(n-1+j for j in s) for s in supports]
    rows[0] ^= 1 << (n-1+1+3*E)
    for i in range(E):
        rows[1] ^= 1 << (n-1+2+3*i)
    return b, k, rows


def path(n, E, order=None, variant="standard"):
    b,k,rows = path_data(n,E,order,variant)
    size = len(rows)
    assert all(0 <= row < 1 << size for row in rows)
    m = [sum(w * (1-2*((row >> j)&1)) for w,row in zip(b.weights,rows[:n],strict=True))
         for j in range(n-1,size)]
    assert all(z % 2 == 0 for z in m)
    mask_all = (1 << size)-1
    for e in range(E+1):
        assert sum(a*c for a,c in zip(m,k,strict=True)) == -2*3**e
        assert len({min(r,r^mask_all) for r in rows}) == size
        yield tuple(rows)
        if e < E:
            j = 2+3*e
            bit = 1 << (n-1+j)
            assert rows[1]&bit and m[j] == -4
            m[j] += 4
            rows[1] ^= bit


def verify_restrictions(rows,n):
    # Decode the local row types up to sign by making column zero positive.
    m = (1 << (n-1))-1
    norm = lambda r: (r ^ (m if r&1 else 0)) & m
    expected = {norm(mask(j for j,s in enumerate(r) if s<0)) for r in signs(make(n))}
    assert len(expected) == n
    assert {norm(r) for r in rows} == expected
    assert all(norm(r)==0 for r in rows[n:])


def experiments(report=True):
    union = set()
    for n in [8,16,32,64,128,256]:
        E = (401-n-1)//3
        previous = None
        for e,rows in enumerate(path(n,E,401)):
            if previous is None:
                m = 8
                while m <= n:
                    verify_restrictions(rows, m)
                    m *= 2
            else:
                assert rows[0] == previous[0] and rows[2:] == previous[2:]
                bit = rows[1]^previous[1]
                assert bit.bit_count() == 1 and bit.bit_length() >= n
            previous = rows
            # The GS62 table uses the last sign for row orientation.
            union.update(r if r>>400 == 0 else r ^ ((1<<401)-1) for r in rows)
        assert e == E
        if report:
            print(n,"weights",n-1,"local columns",e+1,"panels of depths 0 through",e)
    if report:
        print("Distinct groups before adding references",len(union))
    return union


if __name__ == "__main__":
    for n in (8,16,32):
        for E in (0,1,2):
            assert len(list(path(n,E))) == E+1
    experiments()
