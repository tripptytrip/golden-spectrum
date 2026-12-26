"""Generate forecasts from the equations. This module needs no measurement files."""

import argparse
import csv

import numpy as np

from physical import ROOT, inputs, margin, physics, rays, variation

DATA = ROOT / "data"
STOPS = physics.simulate.STOPS


def scales(n):
    return [1 << q for q in range(n.bit_length() - 2)]


def boundary_indices(n, k, c, p):
    """The two arcs P(k) and P(k+m), with centres c and p in grid units."""
    m = n // 2
    a = int(c - (k - 1) / 2)
    b = int(p - (k + m - 1) / 2)
    u, v, w, t = b, a, a + k, b + k + m
    assert u < v < w < t < u + n and (a + (k - 1) / 2 == c) and (b + (k + m - 1) / 2 == p)
    return np.unique(np.array([u, v - 1, w, t - 1]) % n), np.unique(
        np.array([u - 1, v, w - 1, t]) % n
    )


def ends(n, h, c, p):
    return [boundary_indices(n, k, c, p) for k in sorted({h, n // 2 - h})]


def diameters(b, peak, n, spread):
    x = np.r_[b, b - 1, peak - spread : peak + spread + 1]
    return np.r_[x, x + n // 2] % n


def catalogue(n, a):
    """Plan all virtual directions before evaluating their trajectories."""
    b = int(np.ceil(a - n // 4))
    peak = round(a)
    e = np.floor(a) + 0.5
    groups = {}
    for h in scales(n):
        c = round(a) if h == 1 else e
        groups[h] = [(c + j, ends(n, h, c + j, c + j)) for j in (0, -1, 1)]
    groups[0] = [(u, ends(n, 1, e + u / 2, e + v / 2)) for u in (-1, 1) for v in (-1, 1)]
    return b, peak, e, groups


def samples(n, a):
    b, peak, _, groups = catalogue(n, a)
    needed = [diameters(b, peak, n, 1)]
    for trials in groups.values():
        for _, pair in trials:
            for x, y in pair:
                needed.extend([x, y])
    return np.unique(np.concatenate(needed))


def options(z, b):
    """Three possible restrictions of a consecutive half on the sampled diameters."""
    p = len(z) // 2
    out = []
    for step in (0, -1, 1):
        indices = np.arange(p)
        indices[1] = p + 1 if step == 0 else 1
        if step > 0:
            indices[0] = p
        if step > 0:
            indices[1] = p + 1
        val, w = margin(z, indices, (indices + p) % (2 * p))
        out.append((val, b + step, w))
    return max(out, key=lambda entry: entry[0]), sum(item[0] > 0 for item in out)


def odd(series, degree, r, axis, b):
    odd = sum(r**j * series[:, j] for j in range(1, degree + 1, 2))
    signs = odd @ axis
    step = int(signs[0] < 0) - int(signs[1] > 0)
    return float(np.linalg.norm(odd, axis=1).min()), b + step


def parabola(A, C, delta, n, h):
    """Predicted radius of the limiting parent in the projected parabola."""
    t = h * np.pi / n
    eta = delta if h % 2 == 0 else np.pi / n - delta
    S = (np.cos(t) - np.sin(t)) * (np.cos(eta) - np.sin(eta))
    return (
        C * np.sin(t) * np.sin(eta) * (np.cos(t + eta) + np.sin(t + eta)) / np.hypot(1.0, C * S / A)
    )


def per_ring(n, offset, a, raw, series, r, ids, states):
    b, peak, e, groups = catalogue(n, a)
    m = n // 2
    index = np.full(n, -1, dtype=int)
    index[ids] = np.arange(len(ids))

    def take(items):
        loc = index[items]
        assert np.all(loc >= 0)
        return loc

    U, S, V = np.linalg.svd(raw[2:6].reshape(2, 2))
    tangent = V[0]
    tensor = raw[6:][np.indices((2,) * 3).sum(axis=0)]
    K = abs(r * np.einsum("i,j,k,ijk", tangent, tangent, tangent, tensor))
    A = r * S[0]
    C = r * K / (2 * S[0])
    delta = abs(a - round(a)) * 2 * np.pi / n
    proposed = {
        "angles": len(ids),
        "fast": a,
        "sigma": S[0],
        "bend": K,
        "offset_design": (a + offset + 0.5) % 1,
        "tangent_phase": b % m,
        "projected": A * np.sin(delta),
        "projected_best": A * np.sin(np.pi / n),
    }
    for degree, key in [(1, "linear"), (3, "cubic"), (5, "fifth")]:
        bound, phase = odd(series, degree, r, U[:, 0], b)
        proposed[key] = bound
        proposed[key + "_phase"] = phase % m
    # Both endpoints along each of two weak directions, expanded about the same centre.
    approx = np.concatenate([sum(q**j * series[:, j] for j in range(6)) for q in (r, -r)])
    for key, spread in [("hybrid", 0), ("six", 0), ("ten", 1)]:
        z = states[take(diameters(b, peak, n, spread))].copy()
        if key == "hybrid":
            z[[0, 1, 3, 4]] = approx
        (value, phase, axis), number = options(z, b)
        proposed[key] = value
        proposed[key + "_phase"] = phase % m
        proposed[key + "_positive"] = number
        if key == "ten":
            sign = 1 if phase % n < m else -1
            proposed["w0"], proposed["w1"] = axis * sign
    moved = []
    for h in scales(n):
        scores = []
        for c, pairs in groups[h]:
            val = min(margin(states, take(x), take(y))[0] for x, y in pairs)
            scores.append((val, c))
        v, c = max(scores, key=lambda u: u[0])
        moved.append(
            {
                "h": h,
                "phase": int(c - (h - 1) / 2) % h if v > 0 else -1,
                "estimate": v,
                "positive": sum(t[0] > 0 for t in scores),
                "parabolic": parabola(A, C, delta, n, h),
            }
        )
    # Special final question. Test the two possible assignments on each arm.
    val = 0.0
    dest = 0
    if all(row["estimate"] > 0 for row in moved[1:]):
        for j, (_, pairs) in enumerate(groups[0]):
            bound = min(margin(states, take(x), take(y))[0] for x, y in pairs)
            if bound > val:
                val = bound
                dest = m if j in (0, 3) else m // 2
        if val:
            val = min(val, proposed["ten"], min(row["estimate"] for row in moved[1:]))
    proposed.update(last_width=dest, last_phase=int(e + 0.5) % dest if dest else -1, last=val)
    return proposed, moved


def forecasts(grid, rr, n, offset, jobs, steps=2048):
    raw = physics.cubic(grid, steps=steps, jobs=jobs)
    J = raw[:, :, 2:6].reshape(-1, 4, 2, 2)
    _, _, vh = np.linalg.svd(J)
    a = np.arctan2(vh[:, :, 0, 1], vh[:, :, 0, 0]) * n / (2 * np.pi) - offset
    b = np.ceil(a - n // 4)
    near = (b[:, :, None] + np.array([0, -1]) + offset) * (2 * np.pi / n)
    series = variation(grid, near, steps, jobs)
    # The nominal and first-order coefficients have an independent implementation.
    assert np.allclose(series[:, :, :, 0], raw[:, :, None, :2], atol=1e-12, rtol=1e-12)
    check = J @ np.stack([np.cos(near), np.sin(near)], axis=2)
    assert np.allclose(check, series[:, :, :, 1].swapaxes(-1, -2), atol=2e-8, rtol=5.0e-9)
    subsets = [samples(n, value) for value in a.ravel()]
    width = max(map(len, subsets))
    ids = np.array([np.pad(v, (0, width - len(v)), mode="edge") for v in subsets]).reshape(
        len(grid), 4, width
    )
    y = rays(grid, (ids + offset) * (2 * np.pi / n), rr, steps, jobs)
    half, move = [], []
    for i, k, j in np.ndindex(len(grid), len(rr), 4):
        meta = {"centre": i, "radius": rr[k], "periods": STOPS[j]}
        keep = len(subsets[4 * i + j])
        row, layers = per_ring(
            n, offset, a[i, j], raw[i, j], series[i, j], rr[k], ids[i, j, :keep], y[i, j, k, :keep]
        )
        half.append({**meta, **row})
        move.extend({**meta, **item} for item in layers)
    return half, move


def store_rows(path, rows, write):
    if write:
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    else:
        with path.open() as f:
            for j, (x, y) in enumerate(zip(rows, csv.DictReader(f), strict=True)):
                assert x.keys() == y.keys()
                for k, val in x.items():
                    if isinstance(val, (float, np.floating)):
                        assert abs(float(y[k]) - val) <= 1.0e-12 + 1.0e-7 * abs(val), (
                            path,
                            j,
                            k,
                            y[k],
                            val,
                        )
                    else:
                        assert y[k] == str(val), (path, j, k, val, y[k])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jobs", type=int, default=12)
    cli.add_argument("--write", action="store_true")
    cli.add_argument(
        "--panels",
        nargs="+",
        default=["development", "fresh", "wide", "check", "challenge"],
        choices=["development", "fresh", "wide", "check", "challenge"],
    )
    args = cli.parse_args()
    if not __debug__ or args.jobs <= 0:
        cli.error("Use a positive job count with assertions enabled.")
    DATA.mkdir(exist_ok=True)
    for tag in args.panels:
        half, move = forecasts(*inputs(tag), jobs=args.jobs)
        store_rows(DATA / f"{tag}-halves.csv", half, args.write)
        store_rows(DATA / f"{tag}-layers.csv", move, args.write)
        print(tag, len(half), "settings", len(move), "layer predictions", flush=True)
