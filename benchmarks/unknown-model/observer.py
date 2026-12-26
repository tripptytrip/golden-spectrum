"""One target measurement and an optional binary expansion bit."""

import argparse

from bounds import R, U, h, norm, z0
from eccentric import BIT_SETTINGS, SETTINGS, partition, tube
from planner import number


def recommend(time, direction="unknown", centre=None, reading=None):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if direction not in ("unknown", "apart", "together"):
        raise ValueError("Unknown binary direction")
    reported = z0 if centre is None else R(str(number(centre)))
    if not abs(reported - z0) <= R(".30") * h:
        raise ValueError("Centre reading inconsistent with the initial prior")
    moment = number(time)
    matches = [row for row in SETTINGS + BIT_SETTINGS if number(row[0]) == moment]
    if not matches:
        raise ValueError("Select a verified schedule")
    time, shift, slack, clock, *bits = matches[0]
    if bits and direction == "unknown":
        return {"status": "one more bit required", "time": time, "rate_error": bits[0]}
    if not bits:
        direction = "unknown"
    tube()
    t = R(time)
    ell = t / 2
    n = norm(ell)
    leaves, _depth, lower = partition(".0214", shift, slack, t, bits[0] if bits else None)
    threshold = reported / n + R(shift) * h * (-1 if direction == "apart" else 1)
    text = threshold.str(25, radius=False)
    timing = (U + R("2.002") * (t + ell + R(clock))) * R(clock) / n
    margin = lower * h - timing - abs(threshold - R(text))
    assert margin > 0
    status = "ready"
    if reading is not None:
        diff = R(str(number(reading))) - R(text)
        if diff >= margin:
            status = "above"
        elif diff <= -margin:
            status = "below"
        else:
            status = "inconsistent"
    return {
        "time": time,
        "clock": clock,
        "rate_error": bits[0] if bits else "unused",
        "direction": direction,
        "tilt": ell.str(13, radius=False),
        "threshold": text,
        "remaining": margin.str(8),
        "boxes": leaves,
        "status": status,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--time",
        default=".0094",
        help="one of " + ", ".join(row[0] for row in SETTINGS + BIT_SETTINGS),
    )
    parser.add_argument("--direction", choices=("unknown", "apart", "together"), default="unknown")
    parser.add_argument(
        "--centre", help="reported height of the initial centre (defaults to 1/sqrt(8))"
    )
    parser.add_argument("--reading", help="observed normalised scalar")
    try:
        result = recommend(**vars(parser.parse_args()))
    except (ValueError, argparse.ArgumentTypeError) as exc:
        parser.error(str(exc))
    print("Assumes eccentricity at most 0.0214, centre error h/20 and target error h/4.")
    print("Use (height - tilt * velocity) / sqrt(1 + tilt^2). Positive excess means above.")
    for key, value in result.items():
        print(key, value)
