"""The compact instrument. Input columns use the order and units in experiment.md."""

import argparse
import json
from fractions import Fraction
from math import pi

import numpy as np

from calibrate import integer_factors
from certify import partition, selected
from evaluate import verify
from world import DATA, wiring


def settings(time, original=False):
    if original or time == ".0094":
        clocks = {".0094": "1e-8", ".0095": "5e-9"}
        if time not in clocks:
            raise ValueError("No verified original setting at this time")
        return clocks[time], [0], selected()["thresholds"]
    choices = json.loads((DATA / "cuts.json").read_text())
    ok = [
        q for q in choices if Fraction(str(q["time"])) == Fraction(time) and q["empirical_min"] > 0
    ]
    if not ok:
        raise ValueError("Select a checked time")
    use = min(ok, key=lambda m: m["messages"])
    return str(use["clock"]), use["cuts"], use["thresholds"]


def example(label):
    # A fixed orientation of the pair proved in mirror.py. The other binary is circular.
    phase = pi - 1.937 if label == "apart" else pi + 1.937
    e = 0.0214
    d = 1 - e * np.cos(phase)
    radial = e * np.sin(phase) / d
    tan = np.sqrt(1 - e * e) / d
    base = np.array(
        [
            d / 2,
            0,
            -d / 2,
            0,
            radial / 2,
            tan / 2,
            -radial / 2,
            -tan / 2,
            0.5,
            0,
            -0.5,
            0,
            0,
            0.5,
            0,
            -0.5,
        ]
    )
    idx, sg = wiring()
    return [f"{v:.15g}" for v in base[idx] * sg]


def read(values, observed, time=".0095", original=False):
    verify()
    if len(values) != 16:
        raise ValueError("Supply exactly 16 readings")
    dt, cuts, thresholds = settings(time, original)
    partition(time, dt, cuts=cuts, thresholds=thresholds, slack="1e-6")
    W = integer_factors(selected())
    # Exact comparisons on the decimal inputs, even when close to a cut.
    x = [Fraction(k) for k in values]
    if any(abs(value) > Fraction("1.02") for value in x):
        raise ValueError("Out of range for the recorded frames")
    sums = [sum(int(c) * v for c, v in zip(row, x)) for row in W]
    score = sum(a * a for a in sums) - 2
    index = sum(score >= Fraction(str(q)) for q in cuts)
    shift = Fraction(str(thresholds[index]))
    delta = Fraction(observed) - shift
    if abs(delta) <= Fraction("1e-6"):
        answer = "inconsistent"
    else:
        answer = "above" if delta > 0 else "below"
    return {
        "clock": dt,
        "first": float(sums[0]),
        "second": float(sums[1]),
        "score": float(score),
        "message": index,
        "messages": len(thresholds),
        "threshold": thresholds[index],
        "decision": answer,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--time",
        choices=[".0094", ".0095", ".00952", ".009527", ".009528", ".00953"],
        default=".0095",
    )
    parser.add_argument(
        "--original", action="store_true", help="Use the original frozen setting at .0094 or .0095"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--example",
        choices=["apart", "together"],
        help="Use a .0095 pair with a common target excess of zero",
    )
    group.add_argument(
        "--channels", nargs=16, help="All measured channels in the demonstration wiring"
    )
    parser.add_argument(
        "--excess", help="Measured target minus the normalised centre, in units of h"
    )
    args = parser.parse_args()
    try:
        if args.example and (args.time != ".0095" or args.excess is not None):
            raise ValueError("Examples use time .0095 and excess zero")
        if args.channels and args.excess is None:
            raise ValueError("Specify --excess")
        values = example(args.example) if args.example else args.channels
        output = read(values, args.excess or "0", args.time, args.original)
    except (ZeroDivisionError, ValueError) as exc:
        parser.error(str(exc))
    print("Assumes the specified model, calibration, timing and channel errors.")
    print("Channels", " ".join(values))
    print(json.dumps(output, indent=2))
