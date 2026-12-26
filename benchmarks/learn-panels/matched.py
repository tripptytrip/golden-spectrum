"""Same 100-link episodes and exact cost as credit.py, now with global hit credit."""

import json

import numpy as np

from train import BATCH, DATA, PRICE, STEPS, adam, samples


def environment(n, seed):
    wiring = np.random.default_rng([261226920, n, seed]).permutation(2 * n)
    r = np.random.default_rng([261226926, n, seed])
    other = np.random.default_rng([261226927, n, seed])
    k = 2 * n

    def record(p):
        i, j, x, y = samples(r, n, BATCH, 0.75)
        ids = wiring[np.column_stack((i, j, i + n, j + n))]
        on = np.column_stack((x & 1, y & 1, x >> 1, y >> 1))
        acts = r.random(ids.shape) < p[ids]
        hit = (acts & on).any(axis=1)
        hits = int(hit.sum())
        # Sample all remaining independent actions grouped by the observable outcome.
        # Every row contains four distinct indices in ids. Other buttons cannot hit.
        code = (ids + hit[:, None] * k).ravel()
        group = np.bincount(code, minlength=2 * k).reshape(2, k)
        fixed = np.bincount(code[acts.ravel()], minlength=2 * k).reshape(2, k)
        free = np.array([[BATCH - hits], [hits]]) - group
        misses, successes = fixed + other.binomial(free, p)
        return hits, misses, successes

    return wiring, record


def learn(k, record):
    w = np.zeros(k)
    update = adam([w])
    total = 0
    snapshots = {}
    for step in range(1, 10 * STEPS + 1):
        p = 1 / (1 + np.exp(-w))
        hits, miss, hit = record(p)
        total += int((miss + hit).sum())
        grad = (hit - hits / BATCH * (hit + miss)) / (BATCH - 1)
        update([grad - 2 * PRICE * p * (1 - p) / k], step)
        if step in (STEPS, 10 * STEPS):
            snapshots[step] = dict(logits=w.tolist(), reads=total)
    return snapshots


def main():
    fits = []
    n = 100
    for seed in range(10):
        wiring, record = environment(n, seed)
        for step, f in learn(2 * n, record).items():
            fits.append(dict(n=n, step=step, seed=seed, wiring=wiring.tolist(), **f))
            a, b = np.array(f["logits"])[wiring].reshape(2, n) > 0
            print(
                seed,
                step,
                int(a.sum()),
                int(b.sum()),
                int((a & b).sum()),
                int((~a & ~b).sum()),
                flush=True,
            )
    (DATA / "matched.json").write_text(json.dumps(fits, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
