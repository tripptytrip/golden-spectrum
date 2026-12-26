"""Read frozen proposals, render withheld laws and nonlinear time histories, then score."""

from concurrent.futures import ThreadPoolExecutor

import numpy as np

from design import Rule, arguments, read_rows, record, sign_vector
from model import (
    ALL,
    DATA,
    INTERIOR,
    KNOWN,
    histories,
    inputs,
    keys,
    pooled,
    radius,
    simulate,
    split,
)

# isort: split
from compare import Observer
from survival import opened

GROUPS = {
    "known": slice(0, len(KNOWN)),
    "interior": slice(len(KNOWN), len(KNOWN) + len(INTERIOR)),
    "extra": slice(len(KNOWN) + len(INTERIOR), len(ALL)),
    "time": slice(len(ALL), len(ALL) + 2),
}
LAWS = list(ALL) + ["plain sequence", "guard sequence"]


def envelope(row, z):
    """The full state calculation, also available to independent checks."""
    yes, no = split(z.shape[1], row["start"])
    y = z @ np.array([row["nz"], row["nv"]])
    q = z @ np.array([row["pz"], row["pv"]])
    nominal = Rule(0, row["ncut"]).score(y, yes, no)
    common = Rule(0, row["pcut"]).score(q, yes, no)
    steady = Rule(0, row["scut"]).score(q, yes, no)
    out = {"fixed": nominal, "common": common}
    for name in ("raw", "one", "five", "timed", "control", "free"):
        out[name] = Rule.read(row, name).score(
            y, yes, no, z.reshape(len(z), -1) if name == "raw" else None
        )
    out["plain"] = common if row["plain"] == 0 else out["one"]
    out["guard"] = steady if row["guard"] == 0 else out["timed"]
    return out


def test(row, z, nominal_code):
    code, survivor = nominal_code
    out = {name: row[name] for name in ("centre", "radius", "periods", "ppm", "start")}
    out.update(code=code, survivor=survivor)
    ref = radius(z[0], row["start"])[0]
    out["reference"] = ref
    assert (row["nominal"] > 0) == (ref > 0), (out, row["nominal"])
    if row["nominal"] <= 0:
        return out
    yes, no = split(z.shape[1], row["start"])
    values = envelope(row, z)
    margins = []
    for cloud in z:
        value, axis = radius(cloud, row["start"])
        if value > 0:
            v = (cloud - cloud[0]) @ axis
            assert abs((min(v[yes]) - max(v[no])) * 0.5 - value) < 2.0e-10
        margins.append(value)
    true = np.array(margins)
    values["intrinsic"] = true
    y = z @ np.array([row["nz"], row["nv"]])
    values["parallel"] = (y[:, yes].min(axis=1) - y[:, no].max(axis=1)) * 0.5
    for key in ("plain", "guard", "intrinsic", "parallel"):
        a = values[key]
        out[key + "_worst"] = int(a.argmin())
        for title, rng in GROUPS.items():
            out[key + "_" + title] = a[rng].min()
        out[key + "_smooth"] = a[: len(ALL)].min()
        out[key + "_all"] = a.min()
        assert (a <= true + 2.0e-10).all()
    for key in ("plain", "guard"):
        for i, case in enumerate(("plain", "guard")):
            out[key + "_" + case] = values[key][len(ALL) + i]
        out[key + "_base"] = values[key][0]
        out[key + "_failures"] = int(np.sum(values[key] <= 0.25 * row["nominal"]))
    for key in ("fixed", "common", "raw", "one", "five", "timed", "control", "free"):
        out[key + "_all"] = values[key].min()
        out[key + "_smooth"] = values[key][: len(ALL)].min()
        out[key + "_known"] = values[key][: len(KNOWN)].min()
    out["five_corner"] = values["five"][:5].min()
    out["five_periodic"] = values["five"][5:9].min()
    out["five_ecc"] = values["five"][9:11].min()
    out["five_interior"] = values["five"][GROUPS["interior"]].min()
    out["five_extra"] = values["five"][GROUPS["extra"]].min()
    out["intrinsic_full"] = pooled(z, row["start"])[0]
    return out


def arc(reader, z):
    code, info = reader.kind(z)
    c = opened(info[0]) if code == 2 else None
    if c is None:
        return code, -1
    m = len(z) // 2
    selected = np.zeros(len(z), bool)
    selected[c[:m]] = True
    start = np.flatnonzero(selected & ~np.roll(selected, 1))
    assert len(start) == 1
    return code, int(start[0] % m)


def panel(tag, ppm, jobs, obs, previous=None, steps=2048):
    cfg = inputs(tag)
    rows = read_rows(DATA / f"{tag}-{ppm}-plans.csv")
    for row, key in zip(rows, keys(cfg), strict=True):
        assert row["ppm"] == ppm and all(row[k] == v for k, v in key.items())
    delta = ppm * 1.0e-6
    z = simulate(cfg, ALL, delta, steps, jobs)
    if previous is None:
        with ThreadPoolExecutor(jobs) as workers:
            previous = list(workers.map(lambda cloud: arc(obs, cloud), z[:, 0]))
    extra = []
    for key in ("plain", "guard"):
        errors = np.zeros((len(rows), 32))
        for i, r in enumerate(rows):
            if r["nominal"] > 0:
                errors[i, : 4 * r["periods"]] = delta * sign_vector(r[key + "_bits"], r["periods"])
        extra.append(histories(cfg, errors, steps, jobs))
    scores = []
    for j, (r, cloud, ar) in enumerate(zip(rows, z, previous, strict=True)):
        zs = np.concatenate((cloud, np.stack([q[j] for q in extra])))
        scores.append(test(r, zs, ar))
    return scores, previous


if __name__ == "__main__":
    args = arguments()
    obs = Observer()
    for tag in args.panels:
        prev = None
        for ppm in args.levels:
            data, prev = panel(tag, ppm, args.jobs, obs, prev)
            record(DATA / f"{tag}-{ppm}-scores.csv", data, args.write)
