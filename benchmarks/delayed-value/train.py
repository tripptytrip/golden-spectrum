"""Policy gradient with a single sampled terminal success bit per layout."""

import argparse
import json
from math import comb
from pathlib import Path

import numpy as np

from policy import action, gradient, hidden, init
from tasks import calibrate, layouts

ROOT = Path(__file__).resolve().parent
SEEDS = tuple(range(201, 206))


def fit(seed, steps=600, batch=64):
    rng = np.random.default_rng(seed)
    w = init(rng)
    initial = w.tolist()
    m = np.zeros_like(w)
    v = m.copy()
    log = []
    wins = 0
    for t in range(1, steps + 1):
        n = 3 + (t - 1) % 3
        truth, _ = layouts(rng, batch, n, "route")
        x = calibrate(rng, truth, 8)
        h = hidden(x, w)
        path = action(rng, h, w)
        # A fresh target sampled conditionally on the two chosen answers.
        # Empirical majority makes the guess. Only right/wrong reaches the update.
        guess = np.sign(x[path])
        guess = np.where(guess == 0, rng.choice([-1, 1], size=batch), guess)
        label = np.where(rng.random(batch) < (1 + truth[path]) / 2, 1, -1)
        credit = guess * label
        g = gradient(x, h, w, path, credit)
        m = 0.9 * m + 0.1 * g
        v = 0.999 * v + 0.001 * g * g
        w += 0.025 * (m / (1 - 0.9**t)) / (np.sqrt(v / (1 - 0.999**t)) + 1e-8)
        wins += int((credit > 0).sum())
        if t % 60 == 0:
            log.append(wins)
            wins = 0
    return dict(
        seed=seed,
        initial=initial,
        weights=w.tolist(),
        correct_per_3840=log,
        layouts=steps * batch,
        calibration=steps // 3 * batch * sum(comb(n, 2) * 8 * (2 * n - 2) ** 2 for n in (3, 4, 5)),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("--out", type=Path, default=ROOT / "data")
    args = p.parse_args()
    result = fit(args.seed)
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out / f"fit-{args.seed}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(args.seed, result["correct_per_3840"])


if __name__ == "__main__":
    main()
