"""Outcome simulator. Neither learner receives the parameters of this generator."""

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
NOISE = {4: 0.60, 20: 0.35}


def field(x, base, order=12):
    """A unit variance trigonometric polynomial with independent Gaussian coefficients."""
    u = np.log(np.asarray(x, float)) / np.log(base)
    theta = 2 * np.pi * u[:, None] * np.arange(1, order + 1)
    return np.column_stack([np.cos(theta), np.sin(theta)]) / np.sqrt(order)


def draw(rng, x, count, base, n, beta=0, order=12):
    # Difference of log means in a pair of independent specimens. Common smooth growth cancels.
    design = field(x, base, order)
    sd = 0.5 * (np.array(x) / 100) ** beta
    signal = np.sqrt(2) * (rng.normal(size=(count, design.shape[1])) @ design.T) * sd
    noise = rng.normal(0, np.sqrt(2 / n) * NOISE[n], size=signal.shape)
    return signal + noise, signal


def train_grid():
    return np.r_[65:84, 92:128], np.r_[144:162, 195:249]


def old_records(random_key, count):
    x, t = train_grid()
    pairs = np.vstack([np.tile(x, len(t)), np.repeat(t, len(x))]).T
    rng = np.random.default_rng(random_key)
    logs, _ = draw(rng, np.r_[x, t], count, 2, 20)
    signs = np.sign(logs)
    # Fraction of measured changes in agreement over the full historical archive.
    probability = 0.5 + 0.5 * (signs[:, len(x) :].T @ signs[:, : len(x)]) / count
    return pairs, probability.ravel()
