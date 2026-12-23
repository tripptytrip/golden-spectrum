"""Numerical checks of the exact identities and the finite-observation obstruction."""

import json

import numpy as np

from design import DATA, LOOKS, NOISE, SIZES, groups, moments, shape
from detector import comparison, forward, pair_info, read_model
from predict import check_freeze


def run():
    check_freeze()
    x = 8.0 * 2 ** np.arange(5)
    grid = np.linspace(-0.5, 3.0, 701)[:, None]
    difference = np.diff(4.5 + 0.7 * shape(x, grid), axis=1)
    ratios = difference[:, 1:] / difference[:, :-1]
    assert np.allclose(ratios, 2**grid, rtol=1e-10, atol=0)
    for b, expected in enumerate(
        (np.log(SIZES / 8) / np.log(4), (SIZES - 8) / 24, (SIZES**2 - 64) / 960)
    ):
        assert np.allclose(shape(SIZES, b), expected, rtol=1e-12, atol=1e-14)
    weights, cut = read_model(DATA / "model.json")
    shift = np.log(2) * np.maximum(0, (SIZES - 128) / 64) ** 2
    count = alarms = 0
    samples = []
    for k, j, truth, original in groups("present"):
        twin = original + shift[None, :, None]
        assert np.array_equal(original[:, :10], twin[:, :10])
        assert np.allclose(twin[:, 10] - original[:, 10], np.log(2), rtol=0, atol=2e-14)
        bits = []
        for m in LOOKS:
            obs = moments(original[:, :m])
            before = comparison(k, NOISE[j][0], *obs, weights)
            after = comparison(k, NOISE[j][0], *moments(twin[:, :m]), weights)
            assert all(np.array_equal(a, b) for a, b in zip(before, after, strict=True))
            bits.append(before[0][:, 0] > cut[f"{k}-{j}"][0])
        count += len(original)
        alarms += int(np.logical_or(*bits).sum())
    # Save one high and one low scoring input at each look for a small standard-library replay.
    for k, j, truth, logs in groups("novel"):
        if k != 0 or j != 1 or truth != 1.5:
            continue
        for m in LOOKS:
            obs = moments(logs[:, :m])
            x = pair_info(k, NOISE[j][0], *obs)[0]
            score = forward(x, weights)
            for idx in (int(np.argmin(score)), int(np.argmax(score))):
                samples.append(
                    dict(
                        x=x[idx].tolist(),
                        k=k,
                        j=j,
                        settings=m,
                        logit=float(score[idx]),
                        alarm=bool(score[idx] > cut[f"{k}-{j}"][0]),
                    )
                )
    assert len(samples) == 4
    summary = dict(twins=count, common_alarms=alarms, ratio_checks=ratios.size, forward=samples)
    print("Twin checks", count, "common alarms", alarms, "ratio checks", ratios.size)
    (DATA / "identities.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run()
