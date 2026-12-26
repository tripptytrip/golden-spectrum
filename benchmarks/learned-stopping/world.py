"""Synthetic hidden questions. Only the evaluator uses path and depth."""

from dataclasses import dataclass

import numpy as np

# None is a question ending the investigation. Both alternatives are hidden.
FORK = (None, None)
COMB = (None, (None, FORK))
BALANCED = (FORK, FORK)
SMALL = (None, FORK)
SHORT = (None, None)


def size(t):
    return 1 if t is None else 1 + size(t[0]) + size(t[1])


def words(n, base=4):
    return ((np.arange(base**n, dtype=np.int64)[:, None] // base ** np.arange(n)) % base).astype(
        np.int8
    )


@dataclass
class Task:
    children: np.ndarray
    code: np.ndarray

    @property
    def n(self):
        return len(self.code)

    def truth(self, x):
        """Map a batch of complete objects to labels, and paths for scoring."""
        paths = np.full_like(x, -1)
        sign = np.ones(len(x), dtype=np.int8)
        ids = np.arange(len(x))
        node = np.full(len(x), self.start)
        j = 0
        while len(ids):
            paths[ids, j] = node
            response = self.code[node, x[ids, node]]
            sign[ids] *= 1 - 2 * (response % 2)
            node = self.children[node, response // 2]
            ids = ids[node >= 0]
            node = node[node >= 0]
            j += 1
        return sign, paths

    start: int


def build(n, shape, seed):
    rng = np.random.default_rng(seed)
    order = iter(rng.permutation(n))
    children = np.full((n, 2), -1, dtype=np.int16)
    code = rng.permuted(np.tile(np.arange(4, dtype=np.int8), (n, 1)), axis=1)

    def add(t):
        i = next(order)
        if t is not None:
            children[i] = add(t[0]), add(t[1])
        return i

    return Task(children, code, int(add(shape)))


def split(task, seed, frac=0.5):
    """One random terminal guess per calibration object. No stage feedback."""
    rng = np.random.default_rng(seed)
    x = words(task.n)
    rng.shuffle(x)
    m = int(frac * len(x))
    train = x[:m]
    labels, _ = task.truth(train)
    guesses = 2 * rng.integers(0, 2, size=m, dtype=np.int8) - 1
    reward = (guesses == labels).astype(np.int8)
    return (train, guesses, reward), x[m:]
