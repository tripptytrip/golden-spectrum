"""Held-out challenge for frozen sensors. Only this side uses the hidden wiring."""

import csv
import hashlib
import json

import numpy as np

from net import score
from world import DATA, NOISE, ROOT, H, R, T, cases, readings, wiring


def verify():
    for line in (ROOT / "frozen.sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest


def save(name, rows):
    with (DATA / (name + ".csv")).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def challenge(e, p, t, clock, full=False):
    labels = np.arange(256) if full else np.array([63, 64, 191, 192])
    lab, centre, skew = (
        q.reshape(-1, 1) for q in np.meshgrid(labels, [-1, 1], [-1, 1], indexing="ij")
    )
    theta = (lab + 0.5) * 2 * np.pi / 256
    start = R * np.cos(theta)
    signs = np.sign(start)
    x0 = start + 0.05 * centre * H
    vel = R * np.sin(theta)
    z = readings(e, p, signs, x0, vel, t, clock * skew, steps=12)
    return z, signs, lab, centre, skew


def bits(x, model, noise):
    if "radial" in model:
        u = model["radial"]
        return u >= 0, u >= 0, abs(u) <= model["cap"]
    signal = score(x, model)
    clean = signal >= 0
    dirty = score(x + noise, model) >= 0
    A = np.array(model["matrix"])
    w = np.array(model["linear"])
    # Outer bound on possible sign changes. The final term bounds the quadratic remainder.
    cap = NOISE * np.sum(abs(2 * x @ A + w), axis=1) + NOISE**2 * np.sum(abs(A))
    maybe = abs(signal) <= cap
    assert not np.any((dirty != clean) & ~maybe)
    return clean, dirty, maybe


def result(z, y, b, g, may, thresholds):
    q = np.asarray(thresholds)
    signed = y * (z - q[b.astype(int)])
    worst = np.where(may, np.minimum(y * (z - q[0]), y * (z - q[1])), signed)
    return {
        "count": z.size,
        "wrong": int((signed <= 0).sum()),
        "orbits_wrong": int(np.any(signed <= 0, axis=0).sum()),
        "sample_noise_wrong": int((y * (z - q[g.astype(int)]) <= 0).sum()),
        "box_unresolved": int((worst <= 0).sum()),
        "worst_clean_h": f"{signed.min():.10f}",
        "worst_box_h": f"{worst.min():.10f}",
    }


def test():
    models = json.loads((DATA / "models.json").read_text())
    output = []
    example = []
    for panel, n, seed, edge, full in [
        ("uniform", 8192, 26001258, False, False),
        ("limit", 4096, 26001259, True, False),
        ("census", 256, 26001258, False, True),
    ]:
        # The census reuses the first 256 complete settings of the uniform panel.
        vals = cases(8192 if full else n, seed, edge=edge)
        x, e, p = [a[:n] for a in vals]
        growth = e * np.sin(p) / (2 * (1 - e * np.cos(p)))
        noise = np.random.default_rng(seed + 50000).uniform(-NOISE, NOISE, x.shape)
        for t, clock, old_shift, rate_cap in [
            (T, 5e-9, 0.014, 0.0002),
            (0.0094, 1e-8, 0.012, 0.001),
            (0.00952, 3e-10, 0.0145, 0.00002),
        ]:
            if full and t != T:
                continue
            z, y, label, centre, skew = challenge(e, p, t, clock, full)
            models["old_bit"] = {
                "radial": growth,
                "thresholds": [old_shift, -old_shift],
                "cap": rate_cap,
            }
            for name, model in models.items():
                b, g, may = bits(x, model, noise)
                row = result(z, y, b, g, may, model["thresholds"])
                mismatch = b != (growth >= 0)
                if name == "old_bit":
                    row["sample_noise_wrong"] = ""
                output.append(
                    dict(
                        panel=panel,
                        time=t,
                        rule=name,
                        orbits=n,
                        bit_diff=int(mismatch.sum()),
                        max_abs_rate_diff=f"{np.max(abs(growth[mismatch]), initial=0.0):.10f}",
                        **row,
                    )
                )
                if name in ("rank2", "compact", "quadratic"):
                    gap = y * (z - np.array(model["thresholds"])[b.astype(int)])
                    i, j = np.unravel_index(np.argmin(gap), gap.shape)
                    example.append(
                        {
                            "panel": panel,
                            "time": t,
                            "rule": name,
                            "index": int(j),
                            "label": int(label[i, 0]),
                            "centre_sign": int(centre[i, 0]),
                            "clock_sign": int(skew[i, 0]),
                            "e": e[j],
                            "phase": p[j],
                            "rate": growth[j],
                            "bit": int(b[j]),
                            "shift": model["thresholds"][int(b[j])],
                            "measured_h": z[i, j],
                            "margin_h": gap[i, j],
                        }
                    )
            for row in output[-len(models) :]:
                print(
                    panel,
                    t,
                    *[
                        row[k]
                        for k in ("rule", "wrong", "box_unresolved", "bit_diff", "worst_clean_h")
                    ],
                )
    save("scores", output)
    save("hardest", example)


def expand(data):
    M = np.zeros((16, 16))
    i, j = np.triu_indices(16)
    M[i, j] = M[j, i] = [{"0": 0, "+": 1, "-": -1}[c] for c in data["triangle"]]
    return {
        "matrix": M.tolist(),
        "bias": data["bias"],
        "linear": [0.0] * 16,
        "thresholds": data["thresholds"],
    }


def repeated():
    from certify import decode, partition

    rows = []
    for d in json.loads((DATA / "sizes.json").read_text()):
        m = expand(d)
        try:
            decode(m, d["wire"])
        except AssertionError:
            same = False
        else:
            same = True
        ok = False
        if same:
            try:
                partition(thresholds=m["thresholds"])
            except ValueError:
                pass
            else:
                ok = True
        x, e, p = cases(1024, 26001260 + d["trial"], wire=d["wire"])
        z, y, *_ = challenge(e, p, T, 5e-9)
        b = score(x, m) >= 0
        bad = y * (z - np.array(m["thresholds"])[b.astype(int)]) <= 0
        rows.append(
            {
                "trial": d["trial"],
                "n": d["n"],
                "converged": d["converged"],
                "identity": same,
                "certified": ok,
                "tests": z.size,
                "wrong": int(bad.sum()),
            }
        )
    save("sizes_test", rows)
    for n in sorted({r["n"] for r in rows}):
        sub = [r for r in rows if r["n"] == n]
        print(
            n,
            *[
                sum(a[k] for a in sub)
                for k in ("converged", "identity", "certified", "tests", "wrong")
            ],
        )


def ablate():
    x, e, p = cases(8192, 26001258)
    z, y, *_ = challenge(e, p, T, 5e-9)
    m = json.loads((DATA / "models.json").read_text())["compact"]
    rows = []
    rng = np.random.default_rng(26001261)
    for i in range(16):
        corrupted = x.copy()
        corrupted[:, i] = rng.permutation(corrupted[:, i])
        bit = score(corrupted, m) >= 0
        bad = y * (z - np.array(m["thresholds"])[bit.astype(int)]) <= 0
        rows.append(
            {"channel": i + 1, "used": wiring()[0][i] < 8, "tests": z.size, "wrong": int(bad.sum())}
        )
    save("ablation", rows)


if __name__ == "__main__":
    verify()
    test()
    repeated()
    ablate()
