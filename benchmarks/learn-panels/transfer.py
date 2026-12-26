"""Use the frozen pilots on new sizes. Baselines and expected rewards are evaluation only."""

from fractions import Fraction as F

import numpy as np

from theory import SIZES, optimum, read, score, write
from train import SWAP, mlp, softmax, states


def weights(f):
    return [np.array(x) for x in f["weights"]]


def policy(g, f, n):
    w = weights(f)
    a = b = overlap = 0
    for _ in range(n):
        z = mlp(w, np.array([[a, b], [b, a]], dtype=float) / n)[1]
        t = (z[0] + z[1, SWAP]) / 2 if g["symmetric"] else z[0]
        k = int(t.argmax())
        a += k & 1
        b += k >> 1
        overlap += int(k == 3)
    return a, b, overlap


def draws(g, f, n, rng, num, greedy):
    x, reverse = states(n)
    z = mlp(weights(f), x)[1]
    if g["symmetric"]:
        z = (z + z[reverse][:, SWAP]) / 2
    cdf = softmax(z, greedy).cumsum(axis=1)
    u = rng.random((n, num))
    s = np.zeros(num, dtype=int)
    mask = np.empty((num, n), dtype=np.int8)
    for t in range(n):
        k = (u[t] >= cdf[s, 0]).astype(int) + (u[t] >= cdf[s, 1]) + (u[t] >= cdf[s, 2])
        mask[:, t] = k
        s += (k & 1) * (n + 1) + (k >> 1)
    return mask


def stochastic(g, f, rng, num=16384, n=100):
    mask = draws(g, f, n, rng, num, False)
    a = (mask & 1).sum(1)
    b = (mask >> 1).sum(1)
    o = (mask == 3).sum(1)
    z = (mask == 0).sum(1)
    D = n * (n - 1) * num
    u = n - a
    v = n - b
    e = F(3, 4) - F(int((u * (u - 1) + v * (v - 1) + z * (z - 1)).sum()), 4 * D)
    d = 1 - F(int((u * v + (n - 2) * z).sum()), 2 * D)
    p = F(g["rate"])
    hit = p * e + (1 - p) * d
    return dict(
        n=n,
        count=num,
        first=int(a.sum()),
        second=int(b.sum()),
        omitted=int(z.sum()),
        repeated=int(o.sum()),
        complementary=int(((o + z) == 0).sum()),
        balanced_complement=int((((o + z) == 0) & (a == b)).sum()),
        mean_hit=str(hit),
        mean_net=str(hit - F(int((a + b).sum()), 3 * num * n)),
    )


def baselines(n, p):
    assert n % 2 == 0
    half = n // 2
    miss = F(1, 2) + F(half * (half - 1), 2 * n * (n - 1))
    hit = {
        "fair": 1 - p * F(25, 64) - (1 - p) * F(1, 4),
        "random_halves": 1 - p * miss**2 - (1 - p) * F(1, 4),
        "one_full": score(n, n, 0, 0, p)[0],
        "complement_halves": score(n, half, half, 0, p)[0],
    }
    return {k: dict(hit=str(v), net=str(v - F(1, 3))) for k, v in hit.items()}


def main():
    results = {}
    for name, g in read("pilots")["runs"].items():
        p = F(g["rate"])
        fits = []
        for f in g["fits"]:
            cases = []
            for n in SIZES:
                a, b, o = policy(g, f, n)
                hit, net = score(n, a, b, o, p)
                regret = optimum(n, p)[1] - net
                assert regret >= 0
                cases.append(
                    dict(
                        n=n,
                        first=a,
                        second=b,
                        repeated=o,
                        omitted=n - a - b + o,
                        hit=str(hit),
                        net=str(net),
                        regret=str(regret),
                    )
                )
            stats = stochastic(g, f, np.random.default_rng(261226932))
            fits.append(dict(seed=f["seed"], greedy=cases, stochastic=stats))
            print(
                name,
                f["seed"],
                cases[9]["first"],
                cases[9]["second"],
                cases[-1]["first"],
                sum(x["regret"] == "0" for x in cases),
                stats["complementary"],
                stats["balanced_complement"],
                float(F(stats["mean_net"])),
            )
        results[name] = dict(
            fits=fits,
            selected=g["selected"],
            controls={str(n): baselines(n, p) for n in SIZES if n % 2 == 0},
        )
    write("transfer", results)


if __name__ == "__main__":
    main()
