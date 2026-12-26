"""Imports and simulation panels shared with the three earlier studies."""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "physics-of-order"
sys.path.insert(1, str(PREVIOUS))
import physics


def generate(name, jobs):
    if name == "new":
        grid, radii, n = physics.panel("new")
    elif name in ("blind", "stress"):
        grid = physics.sample(26001233 if name == "blind" else 26001234, 96)
        radii, n = physics.simulate.R, 512
        if name == "stress":
            grid[:, 0] *= 0.55 / 0.35
            radii = np.array([0.02, 0.05, 0.1])
    elif name == "probe":
        grid = physics.sample(26001232, 128)
        radii, n = physics.simulate.R, 512
    else:
        assert name == "rotation"
        grid = physics.sample(26001231, 80)
        radii, n = physics.simulate.R, 4096
    raw = physics.cubic(grid, jobs=jobs)
    _, jac, _, z = physics.simulate.sitnikov(4096, n, jobs, grid, radii)
    assert np.allclose(jac.reshape(-1, 4, 4), raw[:, :, 2:6], rtol=1.0e-12, atol=1.0e-11)
    return raw, radii, z
