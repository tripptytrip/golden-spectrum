"""Plan and interpret one unit projection in the unknown-model experiment."""

import argparse
from decimal import Decimal, InvalidOperation

from bounds import M, R, U, bracket, guarded_limits, h, margin, norm, verify, z0


def number(value):
    try:
        x = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("Use a finite decimal") from exc
    if not x.is_finite() or (x and not -100 <= x.adjusted() <= 6) or len(x.as_tuple().digits) > 32:
        raise argparse.ArgumentTypeError(
            "Use a finite decimal with at most 32 digits and exponent between -100 and 6"
        )
    return x


def fmt(x):
    return x.str(16)


def endpoints(d, k, family):
    if family == "either":
        rate = bracket(d, k, "rate")
        return rate.min(bracket(d, k, "position")), rate.min(bracket(d, k, "witness"))
    return bracket(d, k, family), bracket(d, k, "witness" if family == "position" else family)


def schedule(
    time=".0094",
    clock="0",
    centre_error=".05",
    error=".25",
    centre=None,
    family="either",
    reading=None,
    guard=False,
):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if family not in ("either", "rate", "flat", "position"):
        raise ValueError("Unknown background family")
    time, clock, centre_error, error = map(number, (time, clock, centre_error, error))
    if clock < 0 or time < clock or time + clock > Decimal(".014"):
        raise ValueError("The whole time interval must be within [0,0.014]")
    if not (0 <= centre_error <= Decimal(".25") and 0 <= error <= Decimal(".25")):
        raise ValueError("Both error fractions must be in [0,0.25]")
    d, k, t, delta = (R(str(a)) for a in (centre_error, error, time, clock))
    if t + delta > R(".014"):
        raise ValueError("Time outside the early interval")
    C = z0 if centre is None else R(str(number(centre)))
    if not abs(C - z0) <= (R(".25") + d) * h:
        raise ValueError("Centre reading inconsistent with the initial prior")
    verify()
    guarded_limits()
    ell = t / 2
    n = norm(ell)
    threshold = (C / n).str(26, radius=False)
    cost = (U + M * (t + delta + ell)) * delta / n + abs(C / n - R(threshold))
    lo, hi = endpoints(d, k, family)
    kinds = ("rate", "position") if family == "either" else (family,)
    base = margin(t, d, k, kinds[0])
    for kind in kinds[1:]:
        base = base.min(margin(t, d, k, kind))
    safety = base / n - cost
    band = h * R(".012") if guard else R(0)
    expanded = margin(t, d, k, "flat") - R(".09") * t**3 / 12
    wider = safety.min(expanded / n - cost) if guard else safety
    issue = safety > band and (not guard or wider + band > 0)
    status = "ready" if issue else "withhold"
    difference = None
    if reading is not None and issue:
        difference = R(str(number(reading))) - R(threshold)
        if not abs(difference) > band:
            status = "decline"
        elif abs(difference) < wider:
            status = "inconsistent"
        elif difference > 0:
            status = "above"
        elif difference < 0:
            status = "below"
        else:
            status = "decline"
    return {
        "earliest": lo,
        "latest": hi,
        "ordinary": safety / h,
        "wider": wider / h,
        "band": band / h,
        "status": status,
        "threshold": threshold,
        "tilt": ell,
        "difference": difference,
        "centre": C,
        "centre_limit": d * h,
        "sensor_limit": k * h,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--time", default=".0094", help="scheduled time in model units")
    parser.add_argument("--clock", default="0", help="maximum absolute timing error")
    parser.add_argument(
        "--centre-error", default=".05", help="error fraction of h, e.g. .25 with no calibration"
    )
    parser.add_argument("--error", default=".25", help="target reading error fraction of h")
    parser.add_argument("--centre", help="reported centre, defaults to 1/sqrt(8)")
    parser.add_argument("--reading", help="observed, normalised scalar")
    parser.add_argument(
        "--family", choices=("either", "rate", "flat", "position"), default="either"
    )
    parser.add_argument(
        "--guard", action="store_true", help="also protect up to rate .09, declining within .012 h"
    )
    args = parser.parse_args()
    try:
        plan = schedule(**vars(args))
    except (ValueError, argparse.ArgumentTypeError) as exc:
        parser.error(str(exc))
    print("Ordinary family", args.family, "with exact timing and worst-case centre report")
    print("Guaranteed strictly before", fmt(plan["earliest"]))
    print("Ambiguity possible from", fmt(plan["latest"]))
    print("Scheduled time", args.time, "with absolute clock tolerance", args.clock)
    print(
        "Assumed centre report",
        fmt(plan["centre"]),
        "with maximum error",
        args.centre_error,
        "times h",
    )
    print("Maximum sensor error", args.error, "times h. Half-gap h", fmt(h))
    print("Use (height - l * velocity) / sqrt(1+l^2), l = time / 2 =", fmt(plan["tilt"]))
    print("Fixed comparator", plan["threshold"])
    print("Lower bound in units of h", fmt(plan["ordinary"]))
    if args.guard:
        print(
            "Extra rate allowance .09 with lower bound",
            fmt(plan["wider"]),
            "and refusal radius .012 h",
        )
    print("Decision", plan["status"].upper())


if __name__ == "__main__":
    main()
