"""The learning function sees anonymous on/off buttons and one scalar payoff."""

import json

import numpy as np

from train import BATCH, DATA, PRICE, STEPS, adam, samples


def environment(n, seed):
    r = np.random.default_rng([261226920, n, seed])
    wiring = r.permutation(2 * n)

    def reward(mask):
        i, j, x, y = samples(r, n, len(mask), 0.75)
        rows = np.arange(len(mask))
        a = wiring[:n]
        b = wiring[n:]
        hit = (
            (mask[rows, a[i]] & (x & 1) > 0)
            | (mask[rows, a[j]] & (y & 1) > 0)
            | (mask[rows, b[i]] & (x >> 1) > 0)
            | (mask[rows, b[j]] & (y >> 1) > 0)
        )
        cost = mask.sum(axis=1)
        return hit.astype(float) - PRICE * cost / n

    return wiring, reward


def learn(k, seed, reward):
    r = np.random.default_rng([261226921, k, seed])
    w = np.zeros(k)
    update = adam([w])
    reads = 0
    trace = []
    for step in range(1, STEPS + 1):
        # Independent Bernoulli decisions. The batch baseline is centred leave-one-out.
        mask = r.random((BATCH, k)) < 1 / (1 + np.exp(-w))
        value = reward(mask)
        reads += int(mask.sum())
        update([(value - value.mean()) @ mask / (BATCH - 1)], step)
        if step == 1 or step % 100 == 0:
            trace.append([step, float(value.mean()), int(mask.sum())])
    return dict(logits=w.tolist(), reads=reads, curve=trace)


def main():
    fits = []
    for n in (8, 12, 16, 100):
        for seed in range(10):
            wiring, reward = environment(n, seed)
            f = learn(2 * n, seed, reward)
            fits.append(dict(n=n, seed=seed, wiring=wiring.tolist(), **f))
            a, b = np.array(f["logits"])[wiring].reshape(2, n) > 0
            print(
                n,
                seed,
                int(a.sum()),
                int(b.sum()),
                int((a & b).sum()),
                int((~a & ~b).sum()),
                flush=True,
            )
    (DATA / "scramble.json").write_text(json.dumps(fits, indent=1, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
