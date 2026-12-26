"""Rerun limiting scenarios with an adaptive method in eccentric anomaly."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from design import read_rows, sign_vector
from model import ALL, DATA, inputs, radius
from score import LAWS, Observer, arc, envelope


def orbit(cfg, plan, law):
    g, _rr, n, off = cfg
    delta = plan["ppm"] * 1.0e-6
    e, M, z, v = g[plan["centre"]]
    times = plan["periods"]
    if law in ALL:
        pars = ALL[law]
        a, b, c, d, k, p, q, j = np.array([*pars, *([0.0] * (8 - len(pars)))]) * delta
        e += k * (1 - e)
        jumps = np.zeros(1)
    else:
        assert law in ("plain sequence", "guard sequence")
        jumps = sign_vector(plan[law.split()[0] + "_bits"], times) * delta
        a = b = c = d = k = p = q = j = 0.0

    def ecc(m):
        return brentq(lambda x: x - e * np.sin(x) - m, m - 1.0, m + 1.0, xtol=1.0e-15)

    angles = (np.arange(n) + off) * 2 * np.pi / n
    initial = np.r_[z + plan["radius"] * np.cos(angles), v + plan["radius"] * np.sin(angles)]
    edges = [ecc(m) for m in np.linspace(M, M + 2 * np.pi * times, len(jumps) + 1)]
    for t, du in enumerate(jumps):

        def rhs(E, state, du=du):
            x = state[:n]
            m = E - e * np.sin(E)
            speed = 1.0 - e * np.cos(E)
            square = x * x + (speed * 0.5) ** 2
            s = x * x / square
            change = (
                du
                + (1.0 - s) * a
                + s * b
                + c * np.cos(m)
                + d * np.sin(m)
                + p * np.cos(2 * m)
                + q * np.sin(2 * m)
                + j * (1.0 - 8.0 * s * (1.0 - s))
            )
            return np.r_[speed * state[n:], -speed * x * (1.0 + change) / square**1.5]

        result = solve_ivp(
            rhs,
            (edges[t], edges[t + 1]),
            initial,
            method="DOP853",
            rtol=8.0e-14,
            atol=2.0e-15,
            t_eval=[edges[t + 1]],
            max_step=0.025,
        )
        assert result.success
        initial = result.y[:, -1]
    return initial.reshape(2, n).T.copy()


def cases():
    out = []
    for tag in ("new", "wide"):
        for ppm in (1000, 100):
            designs = read_rows(DATA / f"{tag}-{ppm}-plans.csv")
            scores = read_rows(DATA / f"{tag}-{ppm}-scores.csv")
            near = []
            loss = []
            for j, (p, b) in enumerate(zip(designs, scores, strict=True)):
                if b["survivor"] >= 0 and b["survivor"] != p["start"] and ppm == 1000:
                    out.append((tag, j, "base", p, b))
                if p["nominal"] == 0:
                    continue
                target = p["nominal"] / 4
                if p["guard"] >= 0 and b["guard_all"] <= target:
                    out.append((tag, j, "guard", p, b))
                if p["guard"] >= 0 and b["guard_all"] > target:
                    near.append((b["guard_all"] / target, j))
                if p["plain"] >= 0 and b["intrinsic_all"] <= target:
                    loss.append((b["intrinsic_all"] / target, j))
            for _, j in sorted(near)[:3]:
                out.append((tag, j, "guard", designs[j], scores[j]))
            for _, j in sorted(loss)[:3]:
                out.append((tag, j, "intrinsic", designs[j], scores[j]))
    return out


def check(item):
    tag, j, kind, p, b = item
    law = LAWS[b[kind + "_worst"]] if kind != "base" else "base"
    z = orbit(inputs(tag), p, law)
    if kind == "base":
        found = arc(Observer(), z)
        assert found == (b["code"], b["survivor"])
        assert radius(z, p["start"])[0] == 0
        return kind, law, 0.0
    v = radius(z, p["start"])[0] if kind == "intrinsic" else envelope(p, z[None, :])["guard"][0]
    target = p["nominal"] / 4
    change = abs(v - b[kind + "_all"]) / target
    assert (v > target) == (b[kind + "_all"] > target) and change < 0.002, (
        tag,
        j,
        kind,
        law,
        v,
        b[kind + "_all"],
        target,
    )
    return kind, law, change


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as pool:
        result = list(pool.map(check, cases()))
    print(len(result), "limiting cases", Counter(x for x, _, _ in result))
    print("by force", Counter(y for _, y, _ in result))
    print("max change in units of allowed noise", max(z for _, _, z in result))
