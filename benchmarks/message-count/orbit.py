"""Only the data generator and physical checks need access to the previous study."""

# The sibling benchmark paths must be set up before its imports.
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SOURCE = ROOT.parent / "discover-bit"
sys.path.insert(0, str(SOURCE))

# isort: split
import calibrate
import certify
import numpy as np
import world
from evaluate import verify
from net import score

verify()
MODEL = certify.selected()
__all__ = ["DATA", "MODEL", "calibrate", "certify", "score", "training", "world"]


def training():
    """Generate labelled episodes, never computing cut points or message counts."""
    seed = 27001201
    n = 16384
    length = 8
    rng = np.random.default_rng(seed)
    times = np.array([0.0094, 0.00943, 0.00945, 0.00947, 0.00949, 0.0095, 0.009505, 0.00951])
    x, e, phase = world.cases(n * length, seed + 1)
    edge = world.cases(n * length, seed + 2, edge=True)
    use = rng.random(n * length) < 0.6
    for dest, src in zip((x, e, phase), edge):
        dest[use] = src[use]
    key = score(x, MODEL).reshape(n, length)
    ordering = key.argsort(1)
    t = rng.choice(times, (n, 1, 1))
    side = np.array([-1.0, 1.0])[:, None, None]
    z = world.readings(
        e.reshape(n, length),
        phase.reshape(n, length),
        side,
        0.95 * world.H * side,
        -world.U * side,
        t.transpose(1, 0, 2),
    )
    ordered = np.take_along_axis(z, ordering[None], axis=2)
    # Two more exposures on each side with easier bounded target errors.
    extras = rng.uniform(0.0, 0.12, (2, n, length, 2))
    readings = ordered[..., None] + side[..., None] * np.concatenate(
        (np.zeros_like(extras[..., :1]), extras), axis=-1
    )
    # Common calibration change, shared by the whole episode.
    scale = np.exp(rng.uniform(-0.65, 0.65, (1, n, 1, 1)))
    offset = rng.uniform(-0.08, 0.08, (1, n, 1, 1))
    return ((readings * scale + offset) / 0.1).transpose(1, 2, 0, 3), t.ravel()
