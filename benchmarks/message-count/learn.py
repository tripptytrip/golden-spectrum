"""Apply the frozen recurrent gate over ordered observations with interval-valued scores."""

import hashlib
import json
from pathlib import Path

import numpy as np

from gate import features

HERE = Path(__file__).resolve().parent


def gate_weights():
    checkpoint = HERE / "data/gates.json"
    expected = (HERE / "frozen.sha256").read_text().split()[0]
    if hashlib.sha256(checkpoint.read_bytes()).hexdigest() != expected:
        raise ValueError("Checkpoint mismatch")
    data = json.loads(checkpoint.read_text())
    candidate = data["runs"][data["choice"]]
    return np.array(candidate["weights"]), np.array(candidate["integer"])


def sensor_view(low, high, observed):
    order = np.argsort(low, kind="stable")
    return low[order], high[order], features(observed[order] / 0.1), order


def scan(view, w):
    """Return the gate's actual cuts. None indicates a conflict at a single score."""
    low, high, rows, order = view
    start = -np.inf
    boundaries = []
    indices = []
    knots = np.unique(np.r_[low, high])
    # The training recurrence can be vectorised up to its first reset.
    while True:
        use = high >= start
        n = np.cumsum(use)
        min_values = np.minimum.accumulate(np.where(use[:, None], rows[:, :2], np.inf), axis=0)
        max_values = np.maximum.accumulate(np.where(use[:, None], rows[:, 2:4], -np.inf), axis=0)
        avg = np.cumsum(use[:, None] * rows[:, 4:], axis=0) / np.maximum(1, n[:, None])
        current = np.column_stack((min_values, max_values, avg))
        # On a reset, the still-active score intervals form a single input group.
        # Test only after seeing all rows entering at a given endpoint.
        incoming = np.r_[low[1:] > low[:-1], True] & (low >= start)
        when = np.flatnonzero(incoming & (n > 1))
        gate = current[when] @ w[:6] + w[6]
        fires = when[gate >= 0]
        if not len(fires):
            return boundaries, indices
        j = fires[0]
        t = low[j]
        k = np.searchsorted(knots, t)
        if k == 0 or t <= start or not (use & (low < t)).any():
            return None, indices
        cut = (knots[k - 1] + t) / 2
        if cut <= start:
            return None, indices
        indices.append(int(order[j]))
        boundaries.append(float(cut))
        start = cut


def decide(low, high, observed):
    """Apply the rounded checkpoint to labelled calibration arrays. Never certify from samples."""
    low, high, observed = (np.asarray(x, dtype=float) for x in (low, high, observed))
    if low.ndim != 1 or high.shape != low.shape or not low.size or (low > high).any():
        raise ValueError("Provide a nonempty interval per setting")
    if observed.ndim != 3 or observed.shape[:2] != (len(low), 2) or not observed.shape[2]:
        raise ValueError("Expected settings by two classes by repetitions")
    if not all(np.isfinite(x).all() for x in (low, high, observed)):
        raise ValueError("Non-finite observation")
    _, gate = gate_weights()
    view = sensor_view(low, high, observed)
    if np.any(view[2] @ gate[:6] + gate[6] >= 0):
        return "refuse"
    cuts, _ = scan(view, gate)
    return "refuse" if cuts is None else 1 + len(cuts)
