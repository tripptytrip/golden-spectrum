"""Recompute decisions, denominators and proofs. Optionally refit all models."""

import os

for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_name] = "1"

import argparse
import hashlib
import json
import subprocess
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import audit
import confirm
import cost
import evaluate
import follow
import gaps
import net
import partial
import product
import protocol
import transfer
import viewer

DATA = protocol.ROOT / "data"


def read(name):
    return json.loads((DATA / (name + ".json")).read_text())


def compare(name, data):
    expected = read(name)
    if expected != data:

        def first(x, y, path):
            if isinstance(x, dict) and isinstance(y, dict) and x.keys() == y.keys():
                for k in x:
                    first(x[k], y[k], path + "/" + k)
            elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
                for j, (a, b) in enumerate(zip(x, y, strict=True)):
                    first(a, b, path + "/" + str(j))
            elif x != y:
                raise AssertionError(f"{path} expected {str(x)[:200]} got {str(y)[:200]}")

        first(expected, data, name)
        raise AssertionError("data mismatch")
    print(name, "reproduced", flush=True)


def pack(folder):
    files = sorted(folder.glob("*.npz"))
    assert len(files) == 204
    weights = list(zip(*(protocol.load(p) for p in files), strict=True))
    np.savez_compressed(
        DATA / "policies.npz", *(np.stack(x) for x in weights), ids=[p.stem for p in files]
    )
    outcomes = sorted(folder.glob("outcome-*.npy"))
    assert len(outcomes) == 20
    np.savez_compressed(DATA / "outcomes.npz", **{p.stem: np.load(p) for p in outcomes})


def models(folder, full):
    with np.load(DATA / "policies.npz", allow_pickle=False) as net:
        ids = net["ids"]
        assert len(set(ids)) == 204
        weights = [net["arr_" + str(k)] for k in range(len(net.files) - 1)]
        for j, name in enumerate(ids):
            assert Path(name).name == name
            path = folder / (name + ".npz")
            p = [w[j] for w in weights]
            if full:
                for a, b in zip(p, protocol.load(path), strict=True):
                    np.testing.assert_array_equal(a, b)
            else:
                np.savez(path, *p)
    with np.load(DATA / "outcomes.npz", allow_pickle=False) as f:
        assert len(f.files) == 20
        for name in f.files:
            assert Path(name).name == name
            path = folder / (name + ".npy")
            if full:
                np.testing.assert_array_equal(np.load(path), f[name])
            else:
                np.save(path, f[name])


def gradients():
    rng = np.random.default_rng(8812)
    obs = rng.integers(5, size=(19, 7))
    y = 2 * rng.integers(2, size=19) - 1
    w = rng.normal(size=(7, 4, 3)) * 0.7
    seen = obs % 4
    grad1 = product.loss_grad(seen, y, w)[1]
    grad2 = gaps.gradient(obs, y, w)
    for a, f in [
        (grad1, lambda: product.output(seen, w)),
        (grad2, lambda: product.output(obs, gaps.augment(w))),
    ]:
        for ix in np.ndindex(w.shape):
            q = w[ix]
            w[ix] = q + 1e-5
            above = np.mean((f() - y) ** 2) / 2
            w[ix] = q - 1e-5
            below = np.mean((f() - y) ** 2) / 2
            w[ix] = q
            assert abs((above - below) / 2e-5 - a[ix]) < 1e-8
    x = net.features(obs).astype(float)
    p = [z.astype(float) for z in net.init(rng, 7, 8)]
    # Keep numerical perturbations away from points where ReLUs change sign.
    for b in p[1::2]:
        b += rng.normal(size=b.shape) * 0.1
    d = rng.normal(size=(len(x), 8))
    derivatives = net.gradient(d, net.forward(x, p)[1], p)
    for w, derivative in zip(p, derivatives, strict=True):
        for _ in range(8):
            ix = tuple(rng.integers(sz) for sz in w.shape)
            q = w[ix]
            w[ix] = q + 1e-6
            above = (net.forward(x, p)[0] * d).sum()
            w[ix] = q - 1e-6
            below = (net.forward(x, p)[0] * d).sum()
            w[ix] = q
            assert abs((above - below) / 2e-6 - derivative[ix]) < 1e-7
    print("Checked 216 numerical derivatives.")


def bundle(folder, args):
    root = protocol.ROOT
    for line in (root / "evidence.sha256").read_text().splitlines():
        sha, path = line.split("  ", 1)
        assert hashlib.sha256((root / path).read_bytes()).hexdigest() == sha, path
    gradients()
    assert viewer.html() == (root / "explore.html").read_text()
    if args.lean:
        subprocess.run(["bash", str(root / "lean/check.sh")], check=True)
    if args.paper:
        out = folder / "sequence.pdf"
        subprocess.run(["bash", str(root / "render.sh"), str(out)], check=True)
        assert out.read_bytes() == (root / "sequence.pdf").read_bytes()
    print("Bundle verified.", flush=True)


def run(folder, jobs, full):
    stored = None
    if full:
        for part in (protocol, partial, confirm):
            part.launch(folder, jobs)
        heads = cost.compare(jobs)
        compare("cost", heads)
    else:
        models(folder, False)
        heads = read("cost")
        stored = {r["layout"]: r["loss"] for r in read("transfer")}
    compare("head", {k: v for k, v in heads[0].items() if k not in ("ramp", "seed")})
    t = transfer.suite(folder, jobs, heads, stored)
    compare("transfer", t)
    if full:
        models(folder, True)
        print("All 204 value networks and 20 selected predictors match exactly.")
    a = audit.suite(folder, heads)
    compare("audit", a)
    assert sum(r["prefixes"] for r in a["certificates"]) == 3876
    assert a["twins"] == dict(disagree=4096, distinguishing_subsets=[0, 0, 0, 0, 2])
    for m in ("trained", "empirical"):
        for pop, n in [("held", 163840), ("full", 327680)]:
            assert sum(r["results"][m][pop]["exact_and_correct"] for r in t) == n
    assert sum(r["results"]["immediate"]["held"]["ordered"] for r in t) == 30061
    with redirect_stdout(StringIO()):
        primary = evaluate.study(folder)
    compare("results", primary)
    compare("follow", follow.suite(folder))
    confirm_rows = confirm.suite(folder)
    compare("confirm", confirm_rows)
    compare("gaps", gaps.suite(jobs, heads))
    for layout in range(3200, 3204):
        task, (x, g, c), held, _ = confirm.setting(layout, 7)
        actions, _ = evaluate.plan(x, g * (2 * c - 1), 0.05)
        pred, path = evaluate.execute(actions, held)
        y, h = task.truth(held)
        assert np.array_equal(y, pred) and np.array_equal(h, path)
    print("All decisions checked. 163,840 held-out cases. 3,876 prefix certificates.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--full", action="store_true", help="refit from scratch and compare every array"
    )
    cli.add_argument("--jobs", type=int, default=4)
    cli.add_argument("--lean", action="store_true")
    cli.add_argument("--paper", action="store_true")
    args = cli.parse_args()
    with TemporaryDirectory() as tmp:
        bundle(Path(tmp), args)
        run(Path(tmp), args.jobs, args.full)
