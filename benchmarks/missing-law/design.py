"""Independent streams for training, model selection, calibration and evaluation."""

from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SIZES = np.array([8, 10, 12, 16, 20, 24, 32, 64, 128, 96, 192], float)
PAIRS = tuple(combinations(range(3), 2))
LAWS = ("power", "exponential", "exponential_area")
NOISE = ((4, 0.6), (20, 0.35))
SPLIT = ("train", "validation", "calibration", "present", "missing", "novel", "near", "bend")
LOOKS = (9, 10)


def shape(x, beta):
    x = np.asarray(x, dtype=float)
    b = np.asarray(beta, dtype=float)
    z = np.log(x / 8)
    # centering at 8 and dividing by the growth by 32
    u = np.where(b == 0, 1.0, b)
    return np.where(b == 0, z / np.log(4.0), np.expm1(u * z) / np.expm1(u * np.log(4.0)))


def cells(split):
    for k, (a, b) in enumerate(PAIRS):
        omitted = 3 - a - b
        for j, (n, sd) in enumerate(NOISE):
            if split in ("train", "validation"):
                per = 640 if split == "train" else 160
                truths = [(a, per), (b, per), (omitted, 2 * per)]
            elif split == "calibration":
                truths = [(a, 1999), (b, 1999)]
            elif split == "present":
                truths = [(a, 500), (b, 500)]
            elif split == "missing":
                truths = [(omitted, 500)]
            elif split == "novel":
                truths = [(beta, 160) for beta in (0.5, 1.5, 2.5)]
            elif split == "near":
                truths = [(a + 0.01, 100), (b + 0.01, 100)]
            elif split == "bend":
                truths = [(-99, 120)]
            else:
                raise KeyError(split)
            for s, (beta, m) in enumerate(truths):
                yield k, j, s, beta, m


def groups(split):
    """Returns one independently generated block at a time. Noise is iid in log space."""
    for k, j, s, beta, m in cells(split):
        n, sd = NOISE[j]
        rng = np.random.default_rng([231226821, SPLIT.index(split), k, j, s])
        level = rng.uniform(np.log(10), np.log(100), size=m)
        growth = np.exp(rng.uniform(np.log(0.15), np.log(1.45), size=m))
        if split == "bend":
            # A continuous broken trend. Exponential up to 32 and then slower.
            u = np.where(SIZES <= 32, (SIZES - 8) / 24, 1 + 0.20 * np.log(SIZES / 32))
        else:
            u = shape(SIZES, beta)
        means = level[:, None] + growth[:, None] * u
        logs = means[:, :, None] + rng.normal(0, sd, (m, len(SIZES), n))
        yield k, j, beta, logs


def moments(logs):
    return logs.mean(-1), logs.var(-1, ddof=1) / logs.shape[2]
