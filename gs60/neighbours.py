"""All 401 x 401 single sign changes. See GS60 pp. 9-10 for the two by two proof.
Columns are ordered with the common sign first. Row 0 is the positive group.
"""
from collections import Counter
from operator import mul
from pathlib import Path
from design import construction
import sys

N = 401
K = 3**10

def inverse(A):
    """Gauss-Jordan in Z/3^10 using only unit pivots."""
    n = len(A)
    aug = [row+[int(i == j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        h = next(i for i in range(j,n) if aug[i][j] % 3)
        aug[h],aug[j] = aug[j],aug[h]
        unit = pow(aug[j][j], -1, K)
        piv = [(x*unit) % K for x in aug[j][j:]]
        aug[j][j:] = piv
        for i,row in enumerate(aug):
            if i != j and row[j]:
                t = row[j]
                row[j:] = [(x-t*y) % K for x,y in zip(row[j:],piv)]
    out = [row[n:] for row in aug]
    # Independently multiply the original matrix by the computed inverse.
    for j,col in enumerate(zip(*out)):
        for i,row in enumerate(A):
            assert sum(map(mul,row,col)) % K == int(i == j)
    return out

def order(x):
    # 10 is a lower bound if the residue vanishes.
    v = 0
    while v < 10 and x % 3 == 0:
        v += 1
        x //= 3
    return v

def sweep():
    M = [[1]+[1-2*((row >> j) & 1) for j in range(400)]
         for row in [0]+construction(Path('inputs'))]
    assert M[0] == [1]*N and M[1] == [1]+[-1]*400
    # Delete row 0 and column u. Extend E^-1 by a zero row and column.
    u = 105
    rows = inverse([r[:u]+r[u+1:] for r in M[1:]])
    R = [[0]+row for row in rows]
    R.insert(u, [0]*N)
    column = [row[u] for row in M]
    right = [(int(j==u)-sum(map(mul,row,column))) % K for j,row in enumerate(R)]
    left = [(int(i==0)-sum(map(mul,col,M[0]))) % K for i,col in enumerate(zip(*R))]
    assert all(sum(map(mul,row,right)) % K == 0 for row in M)
    assert all(sum(map(mul,col,left)) % K == 0 for col in zip(*M))
    a,b = list(map(order,left)),list(map(order,right))
    assert max(a) == 9 and max(b[1:]) == 6 and b[0] == 10
    assert a[:2] == [0,0]
    # Two invalid replacements in the common column. The remaining 399
    # are integral row additions using the first two rows.
    grid = []
    hist = Counter()
    for i,row in enumerate(M):
        out = []
        for j in range(1,N):
            t = a[i]+b[j]
            lo = min(a[i], b[j], order(1-2*row[j]*R[j][i]))
            hi = t-lo
            assert 0 <= lo <= hi <= 15
            hist[lo,hi] += 1
            out.append((lo,hi))
        grid.append(out)
    return grid, hist, a, b

def report():
    grid,hist,a,b = sweep()
    depth = Counter()
    for (lo,hi),freq in hist.items():
        depth[hi] += freq
    assert sum(depth.values()) == 160400 and depth[15] == 3 and depth[0] == 56358
    print('Common column, depth 831 retained in 399 changes and 2 invalid panels')
    print('All other sign changes',sum(depth.values()))
    print('Row valuations',sorted(Counter(a).items()))
    print('Column valuations excluding common column',sorted(Counter(b[1:]).items()))
    print('Depth and count',sorted(depth.items()))
    print('Two positive exponents',sum(n for (lo,hi),n in hist.items() if lo))
    print('At depth 15',[(i,j) for i,row in enumerate(grid)
                          for j,(_,hi) in enumerate(row,1) if hi == 15])
    print('Last two exponents and frequency, excluding common column')
    for (lo,hi),n in sorted(hist.items()):
        print(lo,hi,n)
    if len(sys.argv) == 2:
        # One hex digit each for the two exponents. The common column is omitted.
        Path(sys.argv[1]).write_text(''.join(''.join(f'{lo:x}{hi:x}' for lo,hi in row)+'\n'
                                            for row in grid))

if __name__ == '__main__':
    report()
