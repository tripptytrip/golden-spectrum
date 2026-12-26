"""Schedule a single earlier reading for the 256-state example in finite.md."""

import argparse
from decimal import Decimal, InvalidOperation
from math import hypot

from bounds import (
    R,
    U,
    delta,
    estimate_tube,
    f,
    h,
    inner,
    margin,
    outer,
    r,
    root,
    threshold,
)


def number(x):
    try:
        v = Decimal(x)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("Expected a decimal number") from exc
    if not v.is_finite():
        raise argparse.ArgumentTypeError("Expected a finite number")
    return v


def schedule(fraction, time=None, clock=Decimal(0), height=False):
    if not Decimal(0) <= fraction <= Decimal(".7"):
        raise ValueError("Use an error fraction in [0,0.70].")
    if height and fraction != Decimal(".25"):
        raise ValueError("The height-only comparison uses h/4.")
    if clock < 0 or (time is not None and time < 0):
        raise ValueError("Time and clock error must be nonnegative.")
    estimate_tube()
    eps = R(str(fraction)) * h
    if height:
        lo, hi = [((U**2 + 2 * B * (h - eps)).sqrt() - U) / B for B in (outer, inner)]
    else:
        lo, hi = root(outer, eps), root(inner, eps)
    print("Exact-clock time bounds", lo.str(13), hi.str(13))
    print("Required absolute measurement error at most", eps.str(13))
    if time is None:
        # Give the clock budget room by scheduling early, then verify directly.
        advance = max(2.0e-8, 6000 * float(clock))
        time = Decimal(f"{max(0.0, float(lo) - advance):.12f}")
    if clock > time:
        raise ValueError("Choose a time at least as large as the clock uncertainty.")
    t = R(str(time))
    if t >= hi:
        print("Impossible at this precision even if the clock is exact.")
        return None
    if not t < lo:
        print("Open interval between the two proved bounds. Withholding.")
        return None
    if time + clock > Decimal(".014"):
        raise ValueError("This clock range extends beyond the short-time bound.")
    if height:
        l = Decimal(0)
    else:
        # Floating-point proposal only. Recheck its actual margin below.
        tilt = (float(t) + float(U / outer)) / 2
        for _ in range(10):
            tilt = (float(t) + float(U / outer) - float(eps / outer) * tilt / hypot(1.0, tilt)) / 2
        l = min(time, Decimal(f"{tilt:.16g}"))
    ell = R(str(l))
    norm = (1 + ell * ell).sqrt()
    # Keep the scheduled threshold fixed even if the actual sample time moves.
    speed = f * (1 + delta)
    clock_cost = R(str(clock)) * (r + speed * (R(str(time + clock)) + ell)) / norm
    net = margin(t, ell, outer, eps) / norm - clock_cost
    if not net > 0:
        print("This schedule has insufficient certified clearance for the clock allowance.")
        return None
    central = threshold(t, ell)
    level = Decimal(f"{float(central):.17g}")
    certified = net - abs(central - R(str(level)))
    if not certified > 0:
        print("The threshold error uses up the remaining certified clearance. Withholding.")
        return None
    print("Scheduled time", time, "with clock error at most", clock)
    print("Use (height - ell * velocity) / sqrt(1 + ell^2) with ell =", l)
    print("Unit coefficients, rounded", 1.0 / float(norm), -float(ell / norm))
    print("Compare the single reading with", level)
    print("Additional clearance after all stated allowances, at least", certified.lower().str(10))
    return level, certified


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--fraction",
        type=number,
        default=Decimal(".25"),
        help="absolute reading error divided by the initial half-gap h",
    )
    cli.add_argument(
        "--time", type=number, help="requested observation time, in units with period 2 pi"
    )
    cli.add_argument(
        "--clock", type=number, default=Decimal(0), help="bound on absolute timing error"
    )
    cli.add_argument("--height-only", action="store_true")
    cli.add_argument("--reading", type=number, help="observed unit projection, including any error")
    args = cli.parse_args()
    if not __debug__:
        cli.error("Enable assertions.")
    try:
        result = schedule(args.fraction, args.time, args.clock, args.height_only)
    except ValueError as exc:
        cli.error(str(exc))
    if result and args.reading is not None:
        level, clearance = result
        diff = args.reading - level
        if abs(R(str(diff))) < clearance:
            print("Reading inside the excluded gap. Check the units, direction and assumptions.")
        else:
            print(
                "Initial height", "above" if diff > 0 else "below", "the central starting height."
            )
