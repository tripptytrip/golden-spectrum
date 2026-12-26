"""Learning the third measurement solely from paid outcomes on random pilots."""

import json

import numpy as np

from train import BATCH, DATA, PRICE, STEPS, adam, derivative, init, mlp, samples

BITS = np.array([[(j >> i) & 1 for i in range(6)] for j in range(64)], dtype=float)
REVERSE = np.array([(j >> 3) + 8 * (j % 8) for j in range(64)])


def observation(rng, n, num):
    mask = rng.integers(0, 4, size=(num, n), dtype=np.int8)
    i, j, x, y = samples(rng, n, num, 0.75)
    # Conditional on the previous two specimens, a new draw from the same hidden pair.
    # Equality x==y is exactly the hidden even class in this generator.
    p = rng.integers(0, 2, num)
    q = np.where(x == y, p, 1 - p)
    row = np.arange(num)
    seen = np.zeros_like(mask)
    seen[row, i] = mask[row, i] & x
    seen[row, j] = mask[row, j] & y
    pay = int(np.count_nonzero(mask & 1) + np.count_nonzero(mask & 2))
    events = (seen & 1).sum(axis=1)
    other = (seen >> 1).sum(axis=1)
    ok = (events < 2) & (other < 2)
    handles = (
        (mask & 1)
        + 2 * (seen & 1)
        + 4 * events[:, None]
        + 8 * (mask >> 1)
        + 16 * (seen >> 1)
        + 32 * other[:, None]
    )
    return handles[ok], (i[ok], j[ok], p[ok], q[ok]), pay


def outcome(selected, hidden):
    i, j, p, q = hidden
    rows = np.arange(len(i))
    return (selected[rows, i] & selected[rows, j] & p & q).astype(float)


def logits(w):
    h, z = mlp(w, BITS)
    return h, (z[:, 0] + z[REVERSE, 0]) / 2


def experiment(w, rng, n, num, greedy=False):
    ids, latent, pay = observation(rng, n, num)
    h, z = logits(w)
    prob = 1 / (1 + np.exp(-z))
    selected = (z[ids] > 0) if greedy else (rng.random(ids.shape) < prob[ids])
    hit = outcome(selected, latent)
    size = selected.sum(axis=1)
    reward = hit - PRICE * size / n
    info = (float(reward.mean()), len(ids), int(hit.sum()), int(size.sum()), pay)
    if greedy:
        return info
    err = (selected - prob[ids]) * (reward - reward.mean())[:, None] / (len(ids) - 1)
    dz = np.bincount(ids.ravel(), weights=err.ravel(), minlength=64)
    return info, derivative(w, BITS, h, ((dz + dz[REVERSE]) / 2)[:, None])


def fit(seed):
    rng = np.random.default_rng([261226911, seed])
    w = init(rng, 6, 1)
    update = adam(w)
    best = -np.inf
    reads = 0
    pilot = 0
    eligible = 0
    curve = []
    for t in range(1, STEPS + 1):
        n = [8, 10, 12][(t - 1) % 3]
        r, g = experiment(w, rng, n, BATCH)
        eligible += r[1]
        reads += r[3]
        pilot += r[4]
        update(g, t)
        if t % 100 == 0:
            measure = experiment(w, np.random.default_rng(261226912), 14, 16384, True)
            curve.append([t, *measure])
            if measure[0] >= best:
                best = measure[0]
                result = dict(seed=seed, reward=best, step=t, weights=[u.tolist() for u in w])
    return dict(
        **result,
        training_eligible=eligible,
        training_pilot_reads=pilot,
        training_final_reads=reads,
        curve=curve,
    )


def main():
    runs = [fit(k) for k in range(3)]
    obj = dict(fits=runs, selected=max(range(3), key=lambda i: runs[i]["reward"]))
    print([(r["step"], r["reward"]) for r in runs])
    (DATA / "reader.json").write_text(json.dumps(obj, allow_nan=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
