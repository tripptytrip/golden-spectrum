"""Choose a calibration before observing a target, or use the exact circular result."""

import argparse

import numpy as np

from design import forecast
from model import STOPS, inputs


def observe(args, w, threshold, gain, ref):
    print("Target observable   {:.12g} z  {:+.12g} v".format(*tuple(w)))
    if ref is not None:
        print("Measure the same projection on reference label", ref)
    print("Classify as positive when the target projection exceeds")
    if ref is not None:
        print(f"   {threshold:.12g}  {gain:+.12g} times the reference projection")
    else:
        print(f"   {threshold:.12g}")
    if args.target is not None:
        if ref is not None and args.reference is None:
            raise ValueError("The selected rule requires a separate reference projection.")
        v = w @ args.target - threshold - gain * (args.reference or 0.0)
        print("Decision", "positive" if v > 0 else "negative" if v < 0 else "tie", "score", v)


def theorem(args):
    n = args.ring
    delta = args.ppm * 1.0e-6
    s = np.sin(np.pi / n)
    if n < 256 or n % 4 or not 12 * delta <= s <= 13 * delta or args.radius > delta / 100:
        raise ValueError(
            "The circular result requires N divisible by four, N >= 256, 12δ <= sin(π/N) <= 13δ and r <= δ/100."
        )
    root = np.sqrt(8.0)
    t = root * 2 * np.pi
    w = np.array([np.cos(t), -np.sin(t) / root])
    norm = np.linalg.norm(w)
    lam = 5 / (5 + np.cos(np.pi / n) / root)
    low = args.radius * (s / norm - 0.012 * delta) / 4
    print("Circular binary, one period, centre (0, 5√8 r), half-spacing offset.")
    print("Positive labels have positive starting height.")
    print(
        "Under the error assumptions of theorem.md, a sufficient bound per reading is %.10g"
        % (low * (1 - 1.0e-8))
    )
    observe(args, w / norm, -lam * args.radius * s / norm, lam, n // 4 - 1)


def general(args):
    if args.panel:
        g, _rr, n, d = inputs(args.panel)
        if not 0 <= args.index < len(g):
            raise ValueError("Centre index is out of range.")
        grid = g[args.index : args.index + 1].copy()
    else:
        grid = np.array([args.centre], float)
        n, d = args.n, args.offset
    e = grid[0, 0]
    if (
        not (args.ppm * 1.0e-6 * (1 - e) / 4 <= e <= 0.55)
        or not np.isfinite([*grid[0], d]).all()
        or n < 32
        or n & (n - 1)
    ):
        raise ValueError(
            "Use a finite centre, eccentricity sufficient for the negative orbit variant and at most .55, and a power of two N >= 32."
        )
    cfg = (grid, np.array([args.radius]), n, d)
    row = next(forecast(cfg, [args.ppm], jobs=4))[1][STOPS.index(args.periods)]
    print("Empirical forecast. An untested change in force can defeat the decision.")
    print("Positive labels", row["start"], "through", row["start"] + n // 2 - 1, "on", n, "starts")
    print("Nominal radius", row["nominal"])
    if row["nominal"] <= 0:
        print("Withhold. No nominal separating line for this split.")
        return
    noise = row["nominal"] / 4 if args.noise is None else args.noise
    print("Error budget per reading", noise)
    print("Common line across eleven models", row["common"])
    print("Separate line per model, worst margin", row["best_per_model"])
    print("Combined test with quarter-period sensitivity")
    print("  Without a reference", max(row["steady"], 0.0))
    print("  With a projected reference", max(row["timed_margin"], 0.0))
    if row["steady"] > noise:
        observe(args, np.array([row["pz"], row["pv"]]), row["scut"], 0.0, None)
    elif row["timed_margin"] > noise:
        observe(args, np.array([row["nz"], row["nv"]]), 2 * row["timed_cut"], 1.0, row["timed_ref"])
    else:
        print("Withhold. The tested rules do not meet the requested budget.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--ring", type=int, help="Apply theorem.md to a circular ring with this many labels"
    )
    mode.add_argument("--panel", choices=["pilot", "stress", "new", "wide"])
    mode.add_argument("--centre", type=float, nargs=4, metavar=("ECC", "PHASE", "Z", "V"))
    cli.add_argument("--n", type=int, default=256)
    cli.add_argument("--offset", type=float, default=0.31)
    cli.add_argument("--index", type=int, default=0)
    cli.add_argument("--radius", type=float, required=True)
    cli.add_argument("--ppm", type=float, default=1000)
    cli.add_argument("--periods", type=int, choices=STOPS, default=1)
    cli.add_argument("--noise", type=float)
    cli.add_argument("--target", type=float, nargs=2, metavar=("Z", "V"))
    cli.add_argument(
        "--reference",
        type=float,
        help="Observed scalar on the unit projection printed by this command",
    )
    a = cli.parse_args()
    if (
        not (0 < a.ppm <= 1000 and a.radius > 0)
        or (a.noise is not None and a.noise < 0)
        or not np.isfinite([a.radius, a.noise or 0, a.reference or 0, *(a.target or [])]).all()
    ):
        cli.error(
            "Use a positive finite radius, 0 < ppm <= 1000, nonnegative noise and finite readings."
        )
    if a.ring is not None and (a.noise is not None or a.periods != 1):
        cli.error("The theorem uses one period and supplies its own sufficient error budget.")
    try:
        if a.ring is not None:
            theorem(a)
        else:
            general(a)
    except ValueError as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
