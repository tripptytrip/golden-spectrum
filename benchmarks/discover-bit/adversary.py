"""Adverse poses for the unrounded network and a direct error check on the late setting."""

import json
from math import cos, pi, sin

import numpy as np

from source import PREVIOUS
from world import DATA, LIMIT, NOISE, wiring

# Imports from the preceding proof. Keep them below the path setup.
# isort: split
from eccentric import DELTA, E, R, U, W, h, norm, tube, z0


def pose():
    # Maximise a projection of the two hidden responses at a fixed phase.
    # No certificate of maximality is needed. The stored pose is verified separately.
    model = json.loads((DATA / "models.json").read_text())["rank2"]
    p, s = wiring()
    w = np.empty((2, 16))
    w[:, p] = np.array(model["weights"]) * s
    e, phi = LIMIT, -0.0581
    angles = np.arange(4096) * 2 * pi / 4096
    vectors = np.stack([np.cos(angles), np.sin(angles)])
    reflection = np.array([[0, -1], [1, 0]])
    support = NOISE * abs(w.T @ vectors).sum(0)
    bins = []
    for m, ec, phase in [(w[:, :8], e, phi), (w[:, 8:], 0.0, 0.0)]:
        a, b, c, d = np.split(m, 4, axis=1)
        identity = np.eye(2)
        r = 1 - ec * cos(phase)

        def projection(sign, identity=identity, a=a, b=b, c=c, d=d, r=r, ec=ec, phase=phase):
            velocity = (ec * sin(phase) * identity + sign * np.sqrt(1 - ec**2) * reflection) / r
            return (a - b) * r / 2 + (c - d) @ velocity / 2

        mv = np.stack([projection(sign).T @ vectors for sign in (1, -1)])
        norms = np.linalg.norm(mv, axis=1)
        shifts = np.vstack(((a + b).T @ vectors, (c + d).T @ vectors))
        support += norms.max(0) + 0.5 * abs(shifts).sum(0)
        bins.append((mv, norms, shifts))
    j = support.argmax()
    frames = []
    for mv, norms, shifts in bins:
        hand = norms[:, j].argmax()
        frames.append(
            {
                "hand": 1 if hand == 0 else -1,
                "angle": float(np.arctan2(*mv[hand, ::-1, j])),
                "shift": np.sign(shifts[:, j]).astype(int).tolist(),
            }
        )
    return {
        "phase": phi,
        "frames": frames,
        "noise": np.sign(w.T @ vectors[:, j]).astype(int).tolist(),
    }


def margin(sign, phase, time, clock, shift, steps=512):
    # First integrate the smooth background with the zero-mean kernel at actual time.
    # Correct its mean for the fixed instrument tilt, then add the adverse disturbance.
    t, delta, shift = R(str(time)), R(str(clock)), R(str(shift))
    ell = t / 2
    stop = t + delta
    switch = stop - ell
    start = z0 + sign * R(".95") * h
    v0 = -sign * U
    phase = R(str(phase))
    angle = phase + R(0).union(stop) / (1 + (-E).union(E))
    speed = 1 / (1 - E * angle.cos())
    a = (1 - E * angle.cos()) / 2
    tube_z = (z0 - W).union(z0 + W)
    acc = -tube_z / (a * a + tube_z * tube_z) ** R("1.5") * (1 + (-DELTA).union(DELTA))

    def F(x):
        return x * x * stop / 4 - x**3 / 6

    def K(x):
        return x * switch - x * x / 2

    mean = jerk = force = R(0)
    for left, right in [(R(0), switch), (switch, stop)]:
        for j in range(steps):
            a0 = left + (right - left) * j / steps
            a1 = left + (right - left) * (j + 1) / steps
            u = a0.union(a1)
            sn, cs = (phase + u * speed).sin_cos()
            a = (1 - E * cs) / 2
            z = start + v0 * u + acc * u * u / 2
            v = v0 + acc * u
            den = a * a + z * z
            df = (3 * a * z * E * sn / (4 * a) + (2 * z * z - a * a) * v) / (den * den * den.sqrt())
            size = z / (den * den.sqrt())
            mean -= (a1 - a0) * size
            jerk += (F(a1) - F(a0)) * df
            force += abs(K(a1) - K(a0)) * DELTA * size
    value = R(".95") * h - U * switch + sign * ((stop / 2 - ell) * mean - jerk) - force
    return value / (h * norm(ell)) - R(".25") - sign * shift


def state(record):
    inputs = []
    for j, view in enumerate(record["frames"]):
        angle = R(str(view["angle"]))
        hand = view["hand"]
        assert hand in [-1, 1] and set(view["shift"]) <= {1, -1}
        e = E if j == 0 else R(0)
        phase = R(str(record["phase"])) if j == 0 else R(0)
        sn, cs = angle.sin_cos()
        s = 1 - e * phase.cos()
        radial = e * phase.sin() / s
        perp = hand * (1 - e**2).sqrt() / s
        pos = [s * cs, s * sn]
        vel = [radial * cs - perp * sn, radial * sn + perp * cs]
        for start, v in [(0, pos), (2, vel)]:
            for side in (1, -1):
                inputs.extend(
                    [(view["shift"][start + k] + side * vk) / 2 for k, vk in enumerate(v)]
                )
    assert len(record["noise"]) == 16 and set(record["noise"]) <= {1, -1}
    noisy = [v + R(".00001") * err for v, err in zip(inputs, record["noise"])]
    p, sg = wiring()
    return [[int(s) * row[j] for j, s in zip(p, sg)] for row in (inputs, noisy)]


def check():
    assert PREVIOUS.is_dir() and __debug__
    tube()
    record = json.loads((DATA / "adverse.json").read_text())
    models = json.loads((DATA / "models.json").read_text())
    for name in ("rank2", "compact"):
        m = models[name]
        for x in state(record):
            val = R(str(m["bias"])) + sum(
                sum(R(str(v)) * xi for v, xi in zip(row, x)) ** 2 for row in m.get("weights", [])
            )
            alt = R(str(m["bias"])) + sum(
                R(str(w)) * x[i] * x[j]
                for i, row in enumerate(m["matrix"])
                for j, w in enumerate(row)
            )
            if name == "rank2":
                assert (val > 0 and alt > 0) or (val < 0 and alt < 0)
            assert alt > 0 or alt < 0
            shift = m["thresholds"][int(alt > 0)]
            signed = margin(-1, record["phase"], ".0095", "-5e-9", shift)
            print(name, alt.str(9), signed.str(9))
            if name == "rank2" and alt > 0:
                assert signed < 0
            else:
                assert signed > 0
            yield name, alt, signed
    # Late failure on the limiting eccentricity panel.
    late = R("6.252782838537427")
    s = 1 - E * late.cos()
    assert (s - 1) ** 2 * (s + 2) / s + 2 * E * late.sin() > 0
    signed = margin(-1, float(late), ".00952", "-3e-10", models["compact"]["thresholds"][1])
    print("compact later", signed.lower().str(10), signed.upper().str(10))
    assert signed < 0


if __name__ == "__main__":
    (DATA / "adverse.json").write_text(json.dumps(pose(), indent=2) + "\n")
    rows = list(check())
    assert rows[0][1] < 0 < rows[1][1] and rows[1][2] < 0
