"""A gate recurrently decides whether to put the next observations in the current message."""

import numpy as np


def features(rows):
    # rows ends in (two classes, repetitions). Everything is in target reading units.
    return np.concatenate(
        [np.min(rows, axis=-1), np.max(rows, axis=-1), np.mean(rows, axis=-1)], axis=-1
    )


def update(previous, add, size):
    mean = previous[..., 4:] + (add[..., 4:] - previous[..., 4:]) / (size[..., None] + 1)
    return np.concatenate(
        [
            np.minimum(previous[..., :2], add[..., :2]),
            np.maximum(previous[..., 2:4], add[..., 2:4]),
            mean,
        ],
        axis=-1,
    )


def rollout(weights, episodes):
    """Run every policy against full episodes. Only the cost at the end is returned."""
    num, length = episodes.shape[:2]
    inputs = features(episodes)
    count = len(weights)
    state = np.broadcast_to(inputs[None, :, 0], (count, num, 6))
    size = np.ones((count, num), int)
    codes = np.zeros((length, count, num), int)
    for i in range(1, length):
        add = inputs[None, :, i]
        merged = update(state, add, size)
        split = np.einsum("abc,ac->ab", merged, weights[:, :6]) + weights[:, 6, None] >= 0
        state = np.where(split[..., None], add, merged)
        size = np.where(split, 1, size + 1)
        codes[i] = codes[i - 1] + split
    # Fit a decoder at each group's end and evaluate its observed labels.
    # Use a second pass so the action has no access to this feedback.
    m = inputs[:, 0, :4]
    pool = np.broadcast_to(m, (count, num, 4))
    bounds = np.empty((length, count, num, 4))
    bounds[0] = pool
    for i in range(1, length):
        x = inputs[:, i, :4]
        pool = np.where(
            (codes[i] != codes[i - 1])[..., None],
            x,
            np.concatenate(
                (np.minimum(pool[..., :2], x[:, :2]), np.maximum(pool[..., 2:], x[:, 2:])), axis=-1
            ),
        )
        bounds[i] = pool
    errors = np.zeros((count, num), bool)
    q = None
    for i in range(length - 1, -1, -1):
        centre = (bounds[i, :, :, 2] + bounds[i, :, :, 1]) / 2
        q = centre if i == length - 1 else np.where(codes[i] == codes[i + 1], q, centre)
        errors |= (inputs[:, i, 2] >= q) | (inputs[:, i, 1] <= q)
    return codes[-1] + 1, errors


def normalise(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def train(episodes, seed, rounds=90, population=72, batch=128):
    """Cross-entropy method with independent Gaussian proposals."""
    rng = np.random.default_rng(seed)
    mu = np.zeros(7)
    spread = np.ones(7)
    history = []
    for j in range(rounds):
        w = normalise(mu + spread * rng.standard_normal((population, 7)))
        pick = rng.integers(0, len(episodes), batch)
        count, bad = rollout(w, episodes[pick])
        cost = (count + (episodes.shape[1] + 1) * bad).mean(1)
        top = w[cost.argsort()[: population // 8]]
        mu = normalise(top.mean(0))
        spread = np.maximum(0.00003, 0.8 * top.std(0) + 0.2 * spread)
        if j % 10 == 0 or j == rounds - 1:
            history.append([j + 1, float(cost.min()), float(np.mean(cost)), float(spread.max())])
    return mu, history
