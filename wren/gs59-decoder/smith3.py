"""Exponents of 3 in the Smith normal form of an integer matrix, two ways.
  exponents_padic(M, P): elimination over the integers modulo 3^P, always pivoting on an entry of least valuation
                         (units first; when none is left the remaining block is divided by 3).  Exact for exponents < P.
  exponents_pari(M):     PARI's Smith normal form, for comparison.
Zero invariant factors (a missing rational direction) are reported as None."""
import numpy as np
import cypari2
pari = cypari2.Pari(); pari.allocatemem(1200 * 10 ** 6)


def exponents_padic(M, P=700):
    mod = 3 ** P; A = np.array([[int(x) % mod for x in row] for row in np.asarray(M).tolist()], dtype=object); out = []; level = 0
    while A.size:
        r3 = (A % 3).astype(np.int8); pos = np.argwhere(r3 != 0)
        if len(pos) == 0:
            if not A.any(): out += [None] * min(A.shape); break            # everything is 0 modulo 3^P at this level
            A = A // 3; mod //= 3; level += 1
            if mod == 1: out += [None] * min(A.shape); break
            continue
        i, j = (int(x) for x in pos[0]); inv = pow(int(A[i, j]), -1, mod); row = (A[i] * inv) % mod; col = A[:, j].copy(); col[i] = 0
        A = (A - np.outer(col, row)) % mod; A = np.delete(np.delete(A, i, axis=0), j, axis=1); out.append(level)
    return sorted(out, key=lambda x: (x is None, x))


def exponents_pari(M):
    M = np.asarray(M); d = pari.matrix(M.shape[0], M.shape[1], [int(x) for x in M.flatten()]).matsnf(); out = []
    for x in d:
        x = abs(int(x))
        if x == 0: out.append(None); continue
        e = 0
        while x % 3 == 0: x //= 3; e += 1
        out.append(e)
    return sorted(out, key=lambda x: (x is None, x))


if __name__ == "__main__":
    import sys, time
    sys.path.insert(0, "../gs59-look")
    from rebuild512 import block
    blocks = [block(a, r) for a, r in ((3, 120), (2, 39), (2, 37))]; n = sum(len(A) for A, t, r in blocks)
    for linked in (False, True):
        M = np.zeros((n, n), dtype=np.int64); off = 0; starts = []
        for A, t, r in blocks: M[off:off + len(A), off:off + len(A)] = A; starts.append(off); off += len(A)
        if linked:
            for (A, t, r), s0, (A2, t2, r2), s1 in zip(blocks, starts, blocks[1:], starts[1:]): M[s0 + t + r - 1, s1 + t2] = 1
        S = np.zeros((n + 1, n + 1), dtype=np.int64); S[:n, :n] = M; S = 1 - 2 * S
        t0 = time.time(); e1 = exponents_padic(S); t1 = time.time(); print(f"{'linked' if linked else 'separate'}: own elimination modulo 3^700: positive exponents {[x for x in e1 if x]}, zeros {e1.count(0)}  ({t1 - t0:.0f} s)", flush=True)
        if "pari" in sys.argv:
            t0 = time.time(); e2 = exponents_pari(S); print(f"   PARI Smith form: positive exponents {[x for x in e2 if x]}, zeros {e2.count(0)}  ({time.time() - t0:.0f} s); same: {e1 == e2}", flush=True)
