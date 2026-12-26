"""Exploratory comparison of hard versus soft partner choice on new draws."""

import json
from math import comb

import numpy as np

from evaluate import criterion, moments, select, weights
from policy import hidden, masked, scores
from tasks import calibrate, layouts
from train import ROOT


def test(family, depth, folder=ROOT / "data"):
    fitted, _, zero = weights(folder)
    n = 6
    r = 2 * (n - 1)
    seed = (970000 if family == "equal" else 980000) + depth
    rng = np.random.default_rng(seed)
    groups = {}
    for _ in range(16):
        t, root = layouts(rng, 16, n, family)
        z = calibrate(rng, t, depth)
        truth = (np.sign(z) * t).mean(axis=-1)

        def assess(choice, follow):
            return criterion(choice, follow, truth, root)

        base = masked(np.abs(z).mean(axis=-1))
        direct = assess(base.max(axis=-1).mean(axis=-1), base)
        groups.setdefault("empirical", []).append(direct)
        for name, mats in (("fit", fitted), ("zero", zero), ("symmetric", zero)):
            soft = []
            hard = []
            for w in mats:
                x = hidden(z, w)
                if name == "symmetric":
                    x = (x + hidden(-z, w)) / 2
                before, after, alpha, u = scores(x, w)
                # Use each answer's most highly attended partner. Tie average.
                attention = masked(x @ w[3])
                top = (select(attention) * u).sum(axis=-1).mean(axis=-1)
                soft.append(assess(before, after))
                hard.append(assess(top, after))
                if name == "symmetric":
                    np.testing.assert_allclose(hard[-1], direct, atol=1e-10, rtol=0)
            groups.setdefault(name, []).append(np.mean(soft, axis=0))
            groups.setdefault(name + "_hard", []).append(np.mean(hard, axis=0))
    vals = {k: np.concatenate(v) for k, v in groups.items()}
    diff = vals["fit_hard"] - vals["fit"]
    return dict(
        family=family,
        n=n,
        layouts=len(diff),
        depth=depth,
        seed=seed,
        calibration=comb(n, 2) * depth * r * r,
        policies=moments(vals),
        hard_minus_soft=dict(
            delta=float(diff[:, 1].mean()), se=float(diff[:, 1].std(ddof=1) / np.sqrt(len(diff)))
        ),
    )


def suite(folder=ROOT / "data"):
    for family in ("equal", "partial"):
        for d in (8, 128, 2048):
            row = test(family, d, folder)
            print(
                family,
                d,
                *[f"{k} {v['root']:.3f}/{v['accuracy']:.6f}" for k, v in row["policies"].items()],
                flush=True,
            )
            yield row


if __name__ == "__main__":
    (ROOT / "data" / "follow.json").write_text(
        json.dumps(list(suite()), indent=1, sort_keys=True) + "\n"
    )
