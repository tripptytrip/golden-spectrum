"""New gravitational systems for a numerical check of all six instrument settings."""

import csv

import numpy as np

from eccentric import BIT_SETTINGS, SETTINGS
from physics import DATA, H, U, Z


def draw():
    rng = np.random.default_rng(26001253)
    e = rng.uniform(0, 0.0214, 2048)
    phase = rng.uniform(0, 2 * np.pi, 2048)
    return e, phase


def test_field(row, steps):
    t, shift, _, clock, *bits = map(float, row)
    e, phase = draw()
    movement = e * np.sin(phase) / (2 * (1 - e * np.cos(phase)))
    # Four boundary labels, both centre extremes, both clock extremes.
    s, v0, d, c = [x.reshape((-1, 1)) for x in np.meshgrid(*([[-1, 1]] * 4), indexing="ij")]
    end = t + clock * c
    ell = t / 2
    switch = end - ell
    scale = np.hypot(1, ell)
    x = (s + 0.05 * d) * H + np.zeros_like(e)
    v = U * v0 + np.zeros_like(e)
    phi = phase + np.zeros_like(x)

    def rhs(phi, x, eta):
        a = (1 - e * np.cos(phi)) / 2
        return 1 / (2 * a), -(Z + x) * (1 + eta) / (a * a + (Z + x) ** 2) ** 1.5

    for length, correction in [(switch, 0.001 * s), (ell, -0.001 * s)]:
        dt = length / steps
        for _ in range(steps):
            w1, k1 = rhs(phi, x, correction)
            w2, k2 = rhs(phi + w1 * dt / 2, x + v * dt / 2, correction)
            w3, k3 = rhs(phi + w2 * dt / 2, x + (v + k1 * dt / 2) * dt / 2, correction)
            w4, k4 = rhs(phi + w3 * dt, x + (v + k2 * dt / 2) * dt, correction)
            phi = phi + dt / 6 * (w1 + 2 * w2 + 2 * w3 + w4)
            x = x + dt / 6 * (6 * v + dt * (k1 + k2 + k3))
            v = v + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    value = s * (x - ell * v) / (scale * H) - 0.25
    if bits:
        # Evaluate both sensor errors, including both possible bits if ambiguous.
        return np.stack(
            [
                value + s * np.where(movement + sign * bits[0] >= 0, shift, -shift)
                for sign in (-1, 1)
            ]
        )
    return value - s * shift


def run():
    for row in SETTINGS + BIT_SETTINGS:
        coarse = test_field(row, 8)
        fine = test_field(row, 16)
        err = np.max(abs(fine - coarse))
        assert err < 1.0e-8 and np.min(fine) > 0
        yield {
            "time": row[0],
            "requires_bit": int(len(row) == 5),
            "trials": fine.size,
            "failed": int(np.sum(fine <= 0)),
            "min_signed_h": f"{fine.min():.10f}",
            "grid_delta_h": f"{err:.3g}",
        }


if __name__ == "__main__":
    data = list(run())
    with (DATA / "sample.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
