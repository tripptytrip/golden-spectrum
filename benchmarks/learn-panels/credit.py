"""Local credit for a sole visible hit. The policy never gets the wiring."""

import json

import numpy as np

from train import BATCH, DATA, PRICE, STEPS, adam, samples


def environment(n, seed):
    wiring = np.random.default_rng([261226920, n, seed]).permutation(2 * n)
    r = np.random.default_rng([261226926, n, seed])

    # Draw only actions that could influence the any-hit reward.
    def counts(prob):
        i, j, x, y = samples(r, n, BATCH, 0.75)
        ids = wiring[np.column_stack((i, j, i + n, j + n))]
        on = np.column_stack((x & 1, y & 1, x >> 1, y >> 1))
        hits = on & (r.random(ids.shape) < prob[ids])
        only = hits & (hits.sum(axis=1) == 1)[:, None]
        return np.bincount(ids[only.astype(bool)], minlength=len(prob))

    return wiring, counts


def learn(k, seed, counts, steps):
    w = np.zeros(k)
    update = adam([w])
    expected = 0.0
    snapshots = {}
    for step in range(1, steps + 1):
        p = 1 / (1 + np.exp(-w))
        expected += float(p.sum() * BATCH)
        observed = counts(p)
        update([(1 - p) * (observed / BATCH - 2 * PRICE * p / k)], step)
        if step == STEPS or step == steps:
            snapshots[str(step)] = dict(logits=w.tolist(), expected_reads=expected)
    return snapshots


def main():
    fits = []
    for n in (8, 12, 16, 100):
        for seed in range(10):
            wiring, counts = environment(n, seed)
            snapshots = learn(2 * n, seed, counts, STEPS * (10 if n == 100 else 1))
            for step, f in snapshots.items():
                fits.append(dict(n=n, step=int(step), seed=seed, wiring=wiring.tolist(), **f))
                a, b = np.array(f["logits"])[wiring].reshape(2, n) > 0
                print(
                    n,
                    seed,
                    step,
                    int(a.sum()),
                    int(b.sum()),
                    int((a & b).sum()),
                    int((~a & ~b).sum()),
                    flush=True,
                )
    (DATA / "credit.json").write_text(json.dumps(fits, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
