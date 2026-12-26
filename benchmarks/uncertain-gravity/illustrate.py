"""Generate the offline two-law experiment and verify its rounded data."""

import argparse
import json
from pathlib import Path

import numpy as np

from collision import T, W, example, integrate, w


def build(n):
    s, c = np.sin(np.pi / n), np.cos(np.pi / n)
    delta = 0.001 if n == 256 else s / 12.5
    r = delta / 100
    _, a, b, r0 = example(n, delta, r)
    g = 5 + c / W
    trace = integrate(
        np.array([s, -s, s]), g, r, a, b, np.array([-1.0, 1.0, 1.0]), np.linspace(0, T, 301)
    ) * [1.0, W]
    separation = np.linalg.norm(trace[:, 0] - trace[:, 1], axis=1) / r0
    assert separation[-1] < 1.0e-9
    # In units of the nominal tolerance, except the endpoint and parameters.
    sensor = (trace[-1] @ w) / (np.linalg.norm(w) * r0)
    weight = 5 / g
    scores = sensor[:2] - weight * sensor[[0, 2]] + weight * s / (np.linalg.norm(w) * r0)
    assert min(scores[0], -scores[1]) > (1 + weight) * 0.25
    return {
        "n": n,
        "radius": r * r0,
        "force": (a + abs(b)) * 100,
        "weight": weight,
        "endpoint": (r * trace[-1, 0]).tolist(),
        "separation": separation.round(6).tolist(),
        "references": sensor[[0, 2]].tolist(),
        "scores": scores.tolist(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    root = Path(__file__).resolve().parent
    data = [build(n) for n in [256, 512, 1024]]
    text = (
        (root / "view.html.in")
        .read_text()
        .replace("/*CASES*/", json.dumps(data, separators=(",", ":")))
    )
    if args.write:
        (root / "explore.html").write_text(text)
    else:
        assert text == (root / "explore.html").read_text()
