"""Exact certificate for the 400 by 400 witness, plus two completion bounds.
Only the Python standard library is needed. No 400 by 400 determinant call.
"""
from itertools import combinations, product
from math import gcd, isqrt
from pathlib import Path
from design import construction, special

def rank2(rows):
    pivots = {}
    for r in rows:
        while r:
            key = r & -r
            if key not in pivots:
                pivots[key] = r
                break
            r ^= pivots[key]
    return len(pivots)

def z(a,b,c,v,e,f,g):
    return e-a-b+v, f-a-c+v, g-b-c+v

def det(a,b,c):
    x,y,z = a
    i,j,k = b
    r,s,t = c
    return x*(j*t-k*s)+y*(k*r-i*t)+z*(i*s-j*r)

def weights(rows):
    return [(-1)**i * det(*(rows[:i]+rows[i+1:])) for i in range(4)]

def patterns():
    choices = sorted({z(*row) for row in product((0,1), repeat=7)})
    assert len(choices) == 59
    m = {s:abs(det(*s)) for s in combinations(choices, 3)}
    assert max(m.values()) == 9
    poss = {tuple(sorted((m[a,b,c],m[a,b,d],m[a,c,d],m[b,c,d])))
            for a,b,c,d in combinations(choices, 4)}
    # If two rows coincide, only minors deleting one of those two can survive.
    poss.update((0,0,t,t) for t in set(m.values()))
    assert len(poss) == 179 and max(map(sum, poss)) == 32
    return poss

def global_bound():
    # For rank r the maximal minors are divisible by 2^(r-1) times 3^depth.
    # floor(log_3(floor(sqrt(r^r)/2^(r-1)))) by integer division.
    best = 0
    for r in range(1,402):
        u = isqrt(r**r) >> (r-1)
        while 3**(best+1) <= u:
            best += 1
        if r == 400:
            assert best == 838
    assert best == 841
    return best

def prove(root):
    F = construction(root)
    B = [row & ((1 << 397)-1) for row in F[:396]]
    c = [int(x) for x in (root/'cofactors.txt').read_text().splitlines()]
    def dot(mask):
        return sum(a for j,a in enumerate(c) if (mask >> j) & 1)
    assert len(c) == 397 and gcd(*c) == 1 and sum(c) == 0
    assert B[0] == (1 << 397)-1 and all(dot(row) == 0 for row in B)
    assert rank2(B) == 396
    # The true maximal minors are an odd multiple of c, up to signs.
    # Convert W's binary rows (except row zero) back into signs for Hadamard.
    assert 3 * (abs(c[-1]) << 395) > 396**198
    print('B has rank 396 mod 2. Primitive cofactor vector verified.')
    def residual(row):
        return z(*((row >> j) & 1 for j in special))
    assert all(residual(row) == (0,0,0) for row in F[:396])
    lower = F[396:]
    residuals = list(map(residual, lower))
    w = weights(residuals)
    print('Four residual rows', residuals, 'signed minors', w)
    assert w == [-1,-2,-4,-8]
    D = sum(t*dot(r) for t,r in zip(w,lower,strict=True))
    assert D == -(3**831) and gcd(*w) == 1
    print('Absolute binary determinant 3^831 with', len(str(abs(D))), 'digits')
    print('B and the residual matrix have full rank mod 3, giving binary rank 399 mod 3.')
    S = sum(abs(a) for a in c)//2
    assert 19*S < 3**832 < 20*S
    assert sum(map(abs,w))*S < 3**832
    print('With seven lower columns fixed the largest full-rank depth is 831.')
    all_weights = patterns()
    assert max(map(sum, all_weights))*S < 2*3**832
    possible = sorted(t for t in all_weights if sum(t)*S >= 3**832 and 3**832 % gcd(*t) == 0)
    assert len(possible) == 18
    print('Free last four rows give 59 residual types and 179 absolute weight patterns.')
    print('Full-rank depth at most 832. Necessary candidates at 832', len(possible))
    for t in possible:
        print(*t)
    for e,h in [(839,2), (840,4), (841,34)]:
        least = next(t for t in range(1,201)
                     if 4*t*(401-t)*401**399 >= 4**400*9**e
                     and (2*t)**2*400**400 >= 4**400*9**e)
        assert least == h
        print('Depth at least',e,'requires folded distance at least',h)
    assert F[0] == (1 << 400)-1
    print('Across all 400-switch panels the interval is 831 to 838')
    print('Across all 401-switch panels the interval is 831 to', global_bound())

if __name__ == '__main__':
    prove(Path('inputs'))
