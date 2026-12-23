"""A quick rebuild of the headline number of golden-spectrum note 59 (the two 401-group panels with determinant
2^400 * 3^512), from pages 10, 12 and 13 of depth.pdf alone.  A look, not a full check: it tests the integer matrices
only, not the decoding of prime responses.   Run: python rebuild512.py"""
import itertools
import numpy as np
import cypari2
pari = cypari2.Pari(); pari.allocatemem(800 * 10 ** 6)


def block(a, r):
    k = a + 2; pts = [v for v in itertools.product(range(3), repeat=k) if any(v) and next(x for x in v if x) == 1]; t = len(pts); assert t == (3 ** k - 1) // 2 and 1 <= r < t
    P = np.array(pts); H = ((P @ P.T) % 3 == 0).astype(np.int64)
    assert np.array_equal(H.T @ H, 3 ** a * np.eye(t, dtype=np.int64) + (3 ** a - 1) // 2 * np.ones((t, t), dtype=np.int64))        # page 12
    n = t + r + 1; A = np.zeros((n, n), dtype=np.int64)
    A[:t, :t] = np.eye(t, dtype=np.int64); A[:t, t:t + r] = H[:, :r]; A[t:, :t] = H[:, :r + 1].T; A[t:, n - 1] = 1
    for i in range(1, r): A[t + i - 1, t + i] = 1
    return A, t, r


def rank3(M):
    M = (M % 3).copy(); rk = 0; rows, cols = M.shape
    for c in range(cols):
        pv = next((i for i in range(rk, rows) if M[i, c]), None)
        if pv is None: continue
        M[[rk, pv]] = M[[pv, rk]]
        if M[rk, c] == 2: M[rk] = (2 * M[rk]) % 3
        f = M[:, c].copy(); f[rk] = 0; M = (M - np.outer(f, M[rk])) % 3; rk += 1
    return rk


def det(M): return int(pari.matrix(M.shape[0], M.shape[1], [int(x) for x in M.flatten()]).matdet())
def v3(x):
    e = 0
    while x % 3 == 0: x //= 3; e += 1
    return e, x


if __name__ == "__main__":
    spec = [(3, 120), (2, 39), (2, 37)]; blocks = [block(a, r) for a, r in spec]; n = sum(len(A) for A, t, r in blocks); print(f"blocks of size {[len(A) for A, t, r in blocks]}, total {n}")
    for (a, r), (A, t, _) in zip(spec, blocks):
        e, rest = v3(abs(det(A))); print(f"  block a = {a}, r = {r}: |det| = 3^{e} x {rest}; nullity modulo 3: {len(A) - rank3(A)}   (the note: one exponent {a * r})")
    for linked in (False, True):
        M = np.zeros((n, n), dtype=np.int64); off = 0; starts = []
        for A, t, r in blocks: M[off:off + len(A), off:off + len(A)] = A; starts.append(off); off += len(A)
        if linked:
            for (A, t, r), s0, (A2, t2, r2), s1 in zip(blocks, starts, blocks[1:], starts[1:]): M[s0 + t + r - 1, s1 + t2] = 1          # row t + r of one block to column t' + 1 of the next
        S = np.zeros((n + 1, n + 1), dtype=np.int64); S[:n, :n] = M; S = 1 - 2 * S; dS = abs(det(S)); two = 0
        while dS % 2 == 0: dS //= 2; two += 1
        e, rest = v3(dS); print(f"{'linked' if linked else 'separate'}: binary matrix nullity modulo 3 = {n - rank3(M)}; sign panel of {n + 1} groups: |det| = 2^{two} x 3^{e} x {rest}, rank modulo 3 = {rank3(S)}; distinct rows: {len({tuple(x) for x in S.tolist()}) == n + 1}")
    import math
    print("upper bound (4) at r = 401: 3^e <= 401^(401/2) / 2^400 gives e <=", math.floor((200.5 * math.log(401) - 400 * math.log(2)) / math.log(3)))
