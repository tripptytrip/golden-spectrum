"""Fit two scorers using only observed outcomes on random panels."""

import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"
WIDTH = 24
D = 16
K = 9
BINS = 8
STEPS = 3500
RATE = 0.005
SCALE = 1000000
ARCHES = ("joint", "individual")


def fresh(rng, n):
    # Latent laws used only in this simulator. The odd and even arms share each marginal.
    kind = rng.integers(0, 4, n)
    odd = rng.integers(0, 2, n).astype(bool)
    lengths = rng.integers(1, 10, n)
    labels = rng.random((n, D)).argsort(axis=-1)
    a, b = np.triu_indices(D, 1)
    order = rng.random((n, len(a))).argsort(axis=-1)[:, :20]
    edges = np.stack([a[order], b[order]], axis=-1)
    edges[kind == 0, 0, :] = [0, 1]
    edges[kind == 1, :3, :] = [[0, 1], [2, 3], [4, 5]]
    edges[kind == 2, :5, :] = [[0, 1], [0, 2], [1, 3], [1, 2], [2, 4]]
    mass = rng.exponential(size=(n, 20)) * (np.arange(20) < np.array([1, 3, 5, 20])[kind, None])
    cdf = np.cumsum(mass, axis=1)
    cdf /= cdf[:, [-1]]
    pick = (rng.random((n, 10, 1)) > cdf[:, None, :]).sum(axis=-1)
    sites = edges[np.arange(n)[:, None], pick]
    sites = labels[np.arange(n)[:, None, None], sites]
    choose = rng.integers(0, 2, (n, 10))
    on = np.where(odd[:, None, None], choose[:, :, None] == np.arange(2), choose[:, :, None] == 1)
    bits = np.zeros((n, 10, D), dtype=bool)
    bits[np.arange(n)[:, None, None], np.arange(10)[None, :, None], sites] = on
    mask = rng.random((n, 10, D)).argsort(axis=-1)[:, :, :K]
    hits = np.take_along_axis(bits, mask, axis=-1)
    return mask, hits, lengths


def encode(count_i, count_j, hits_i, hits_j, total, singles):
    # Sort the two individual reports by hit count, then exposure.
    v = 10 * hits_i + count_i
    w = 10 * hits_j + count_j
    m, M = np.minimum(v, w), np.maximum(v, w)
    return np.stack([m % 10, m // 10, M % 10, M // 10, total, singles], axis=-1)


def blind_batch(mask, hits, lengths):
    # This routine has no access to a hidden support, parity, or unmeasured bits.
    early = np.arange(10)[None, :] < lengths[:, None]
    ok = ~(early & (hits.sum(axis=2) > 1)).any(axis=1)
    mask, hits, lengths, early = (x[ok] for x in (mask, hits, lengths, early))
    n = len(mask)
    ii = np.arange(n)
    arms = mask[ii, lengths, :]
    rewards = hits[ii, lengths, :]
    # Align the earlier observations for the nine links in the final panel.
    measured = np.zeros((n, 10, D), dtype=np.int8)
    np.put_along_axis(measured, mask, 1 + hits.astype(np.int8), axis=2)
    readings = np.take_along_axis(measured, arms[:, None, :], axis=2)
    readings *= early[:, :, None]
    total = (hits.sum(axis=2) * early).astype(np.int8)
    a, b = np.triu_indices(K, 1)
    seen = (readings > 0).astype(np.int8)
    flip = (readings == 2).astype(np.int8)
    code = (
        seen[:, :, a] + seen[:, :, b] + 3 * total[:, :, None] + 2 * (flip[:, :, a] + flip[:, :, b])
    )
    # Codes are 0,1,2 on blank rows, 3,4,5 on outside hits, 6,7 on inside hits.
    j = np.stack(
        [((code == v) & early[:, :, None]).sum(axis=1, dtype=np.int8) for v in range(8)], axis=2
    )
    count = seen.sum(axis=1, dtype=np.int8)
    hit = flip.sum(axis=1, dtype=np.int8)
    z = encode(
        count[:, a],
        count[:, b],
        hit[:, a],
        hit[:, b],
        np.broadcast_to(lengths[:, None], (n, len(a))),
        np.broadcast_to(total.sum(axis=1)[:, None], (n, len(a))),
    )
    y = np.stack(
        [
            rewards[:, a] & rewards[:, b],
            np.broadcast_to((rewards.sum(axis=1) >= 2)[:, None], (n, len(a))),
        ],
        axis=2,
    )
    assert np.all(j.sum(axis=2) == lengths[:, None])
    return (
        j.reshape(-1, 8),
        z.reshape(-1, 6).astype(np.int8),
        y.reshape(-1, 2).astype(np.int8),
        int(lengths.sum() + n),
    )


def dataset(n, seed):
    rng = np.random.default_rng(seed)
    blocks = []
    spent = 0
    for _ in range(n // 2000):
        mask, hits, lengths = fresh(rng, 2000)
        first = np.where(hits.sum(axis=-1) > 1, np.arange(1, 11), 11).min(axis=1)
        spent += int(np.minimum(first, lengths + 1).sum())
        blocks.append(blind_batch(mask, hits, lengths))
    j, m, y = [np.concatenate([z[k] for z in blocks]) for k in range(3)]
    meta = dict(
        proposed=n,
        kept=len(y) // 36,
        pair_rows=len(y),
        positive=y.sum(axis=0).tolist(),
        observed_panels=spent,
        kept_panels=sum(z[3] for z in blocks),
        observed_bits=K * spent,
    )
    print(meta, flush=True)
    return [j, m], y, meta


def compress(x, y):
    # Aggregate validation counts by the entire input, keeping the exact loss.
    ids = np.ascontiguousarray(x).view(np.dtype((np.void, x.shape[1]))).ravel()
    _, rows, inv, num = np.unique(ids, return_index=True, return_inverse=True, return_counts=True)
    ys = np.column_stack([np.bincount(inv, weights=c) for c in y.T])
    return x[rows].astype(float), num[:, None], ys


def forward(w, x):
    a, b, c, d = w
    h = np.maximum(0.0, x @ a + b)
    return h, h @ c + d


def loss(w, valid):
    x, n, y = valid
    pred = forward(w, x)[1]
    return ((n * np.logaddexp(pred, 0) - y * pred).sum(axis=0) / n.sum()).tolist()


def gradient(w, x, y):
    h, z = forward(w, x)
    dz = (1 / (1 + np.exp(-z)) - y) / len(x)
    dh = (dz @ w[2].T) * (h > 0)
    return [x.T @ dh, dh.sum(axis=0), h.T @ dz, dz.sum(axis=0)]


def fit(x, y, valid, seed):
    rng = np.random.default_rng([261226403, seed, x.shape[1]])
    p = y.mean(axis=0)
    w = [
        rng.normal(0, 0.35, (x.shape[1], WIDTH)),
        rng.normal(0.1, 0.25, WIDTH),
        rng.normal(0, 0.1, (WIDTH, 2)),
        np.log(p / (1 - p)),
    ]
    g1, g2 = [[np.zeros_like(a) for a in w] for _ in range(2)]
    best = float("inf")
    curve = []
    for step in range(1, STEPS + 1):
        ids = rng.integers(0, len(x), 1024)
        grad = gradient(w, x[ids].astype(float), y[ids])
        lr = RATE if step <= 2600 else RATE * 0.25
        for i, g in enumerate(grad):
            g1[i] = 0.9 * g1[i] + 0.1 * g
            g2[i] = 0.999 * g2[i] + 0.001 * g * g
            w[i] -= lr * (g1[i] / (1 - 0.9**step)) / (np.sqrt(g2[i] / (1 - 0.999**step)) + 1e-8)
        if step % 100 == 0:
            vals = loss(w, valid)
            curve.append([step, *vals])
            if sum(vals) < best:
                best = sum(vals)
                selected = dict(seed=seed, step=step, loss=vals, weights=[a.tolist() for a in w])
    print(x.shape[1], seed, selected["step"], selected["loss"], flush=True)
    return dict(**selected, curve=curve)


def main():
    x, y, info = dataset(160000, 261226401)
    v, t, hold = dataset(24000, 261226402)
    obj = dict(training=info, validation=hold, width=WIDTH, steps=STEPS, logit_scale=SCALE, runs={})
    for name, a, b in zip(ARCHES, x, v, strict=True):
        valid = compress(b, t)
        runs = [fit(a, y, valid, seed) for seed in range(3)]
        key = min(range(3), key=lambda i: sum(runs[i]["loss"]))
        obj["runs"][name] = dict(selected=key, fits=runs)
    (DATA / "model.json").write_text(json.dumps(obj, allow_nan=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
