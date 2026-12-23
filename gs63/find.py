"""Optional numerical search for an integer certificate.
The replay needs only the saved certificate. The search may vary with BLAS.
"""

import numpy as np
from scipy.optimize import minimize
from design import construction, special, picks
from pathlib import Path
from scipy.linalg import cho_factor, cho_solve
from quadratic import inequality
from corners import B as group, candidate_sets
import json, tempfile

root = Path("inputs")
k = list(map(int, (root / "cofactors.txt").read_text().split()))
b = sum(max(x, 0) for j, x in enumerate(k) if j not in special)
N = 3**833 / b
U = np.array([x / b for x in k])
K = U[:396]
D = np.full(396, 78.0)
X = construction(root, 833)
W = np.array([[(r >> j) & 1 for j in range(396)] for r in X[:396]], dtype=float)
B = np.linalg.inv(W.T)
x0 = np.array(json.loads((root / "witness833.json").read_text())["digits"], float)
V = np.array([j for j in range(396) if j not in special])


def centre():
    d = [4, 4, 4, 3]
    sig = 0
    t = 1
    L = 9
    T = N * t + sig * sum(U)
    y = t * x0[:396] + sig
    a = K.copy()
    a[list(picks)] = 0
    C = np.zeros(396) + L / 2
    C[list(picks)] = d[:3]
    Z = np.zeros(396)
    Z[V] = L
    budget = L * a.clip(min=0).sum() + U[list(special[:4])] @ d[:4] - T
    strength = 2000
    w = np.r_[C + np.clip(a * strength / 2, -L / 2, L / 2), [strength / 250]]

    def f(w, eps):
        c = w[:396]
        p = w[-1] * 250
        u = c - C
        g = B @ (c - y)
        aa = g - np.floor(g) - 0.5
        Y = -2 * u + p * a
        soft = lambda x: np.hypot(x, eps)
        h1, h2 = soft(aa), soft(Y)
        val = (
            (u @ u)
            + (Z @ Z) / 4
            + 0.5 * (Z @ h2)
            + p * (budget - 0.5 * L * abs(a).sum())
        ) - D @ (aa**2 + 0.25 - h1)
        gr = 2 * u - Z * Y / h2 - B.T @ (D * (2 * aa - aa / h1))
        gp = 250 * (0.5 * (Z * Y / h2) @ a + budget - 0.5 * L * abs(a).sum())
        return val, np.r_[gr, gp]

    for eps in [0.064, 0.004, 1e-4, 2.0e-6]:
        g = minimize(
            f,
            w,
            args=(eps,),
            jac=True,
            method="L-BFGS-B",
            options={"ftol": 1e-10, "maxiter": 150, "maxcor": 14},
        )
        w = g.x
    return w


def dual(C):
    n = 397
    l = 396
    L = np.full(n, 9.0)
    L[list(picks)] = 1
    low = np.zeros(n)
    low[list(picks)] = 4
    price = C[-1] * 250
    a = np.r_[C[:396], 0.0]
    ke = np.r_[K, -sum(U)]
    ke[list(picks)] += U[396] / 2
    P = ke * price
    off = price * (ke @ a - 3 * U[396] - N)
    R = 10 * np.column_stack([B, -B @ np.ones(396)])
    y0 = B @ (a[:396] - x0[:396])
    g = y0.round()
    Q = np.vstack([R, R])
    y1 = 10 * (y0 - g)
    shift = np.r_[y1 + 5, y1 - 5]

    def f(w, mu, der=True):
        b = w[:n]
        r1 = w[n : n + l]
        r2 = w[n + l :]
        r = r1 + r2
        if min(w) <= 0:
            return 1e25
        M = np.diag(b) - (R.T * r) @ R
        try:
            fac = cho_factor(M)
        except np.linalg.LinAlgError:
            return 1e25
        v = P / 2 + b * (L * 0.5 - (a - low)) + Q.T @ (w[n:] * shift)
        x = cho_solve(fac, v)
        z = Q @ x + shift
        u = x + (a - low)
        grad = np.r_[u * (L - u), z * z - 25]
        bare = grad @ w + off + P @ x
        val = bare - mu * (np.log(w).sum() + 2 * np.log(fac[0].diagonal()).sum())
        if not der:
            return val
        H = cho_solve(fac, np.eye(n))
        J = Q @ H
        G = J @ Q.T
        grad += mu * np.r_[-H.diagonal(), G.diagonal()] - mu / w
        Kmat = np.block([[H, J.T], [J, G]])
        S = np.r_[L * 0.5 - u, z]
        A = 2 * (Kmat * S) * S[:, None]
        Kmat **= 2
        Kmat[:n, n:] *= -1
        Kmat[n:, :n] *= -1
        A += mu * Kmat
        A.flat[:: (1 + len(w))] += mu / (w * w)
        return val, bare, grad, A, x

    w = np.r_[np.maximum(1, abs(P) / L), 0.04 * np.ones(l * 2)]
    for mu in [10.0, 2.0, 0.6, 0.15, 0.025, 0.003]:
        for it in range(50):
            val, bare, grad, A, x = f(w, mu)
            if bare < -140:
                break
            dw = cho_solve(
                cho_factor((A + A.T) * 0.5 + np.diag(1.0e-10 * A.diagonal())), -grad
            )
            dec = -grad @ dw
            if dec < mu * 0.01:
                break
            alpha = min(1.0, -0.995 / (dw / w).min()) if (dw / w).min() < 0 else 1.0
            while (
                f(w + alpha * dw, mu, False) > val - 0.05 * alpha * dec
                and alpha > 1e-10
            ):
                alpha *= 0.5
            w += alpha * dw
        print(
            "mu",
            mu,
            "its",
            it,
            "bound",
            round(bare, 3),
            "minmax",
            np.round([w.min(), w.max(), w[n:].mean()], 4),
            "x",
            np.linalg.norm(x),
            flush=True,
        )
        if bare < -140:
            break
    return bare, w, g, price


def search():
    val, w, g, p = dual(centre())
    box, r, h = np.split(w, [397, 793])
    F = 10**10

    def scale(x):
        return np.rint(F * x).astype(int).tolist()

    result = dict(
        unit=F,
        price=scale(p),
        g=g.astype(int).tolist(),
        box=scale(box),
        plus=scale(100 * r),
        minus=scale(100 * h),
    )
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "witness833.json").write_bytes((root / "witness833.json").read_bytes())
        (work / "inequality.json").write_text(json.dumps(result))
        inequality(work, k, [d for p, d in candidate_sets(k) if p == group])
    print("New coefficients pass the full integer inequality check.")
    print(
        "Same integers as the saved proof",
        result == json.loads((root / "inequality.json").read_text()),
    )


if __name__ == "__main__":
    search()
