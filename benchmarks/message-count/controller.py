"""Use a checked policy on a recorded schedule, with exact comparisons on decimal inputs."""

import argparse
import json
from fractions import Fraction
from functools import lru_cache

import lower
import noisy
from orbit import DATA, MODEL, calibrate
from tight import cover


@lru_cache
def rows(name):
    return {item["time"]: item for item in json.loads((DATA / (name + ".json")).read_text())}


def policy(time, clean):
    t = Fraction(time)
    key = next((v for v in rows("policies") if Fraction(v) == t), None)
    if key is None:
        raise ValueError("Choose a scheduled time in data/summary.csv")
    m = rows("policies")[key]
    if m["learned"] == "refuse":
        return None
    if clean and key in rows("precision") and rows("precision")[key]["noise"] == "0":
        return rows("precision")[key]
    if key == ".00966":
        return json.loads((DATA / "stress.json").read_text())
    return m


@lru_cache
def check(time, clean=False):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    m = policy(time, clean)
    key = next(k for k in rows("lower") if Fraction(k) == Fraction(time))
    if not clean and key in rows("noisy"):
        w = rows("noisy")[key]
        assert noisy.check(key, w["count"], w["nodes"], w["steps"])
    else:
        w = rows("lower")[key]
        assert lower.check(key, w["count"], w["phases"], w["steps"]) is not None
    if w["count"] == "impossible":
        assert m is None
        return None
    assert m and len(m["thresholds"]) == w["count"] == m["learned"]
    return cover(m, noise="0" if clean else ".00001")


def channel_score(values):
    if len(values) != 16:
        raise ValueError("Expected 16 channel readings")
    channels = [Fraction(v) for v in values]
    factors = calibrate.integer_factors(MODEL)
    return sum(sum(int(x) * y for x, y in zip(w, channels)) ** 2 for w in factors) - 2


def choose(score, m):
    """The encoder cannot see the target."""
    return sum(Fraction(score) >= Fraction(str(c)) for c in m["cuts"])


def answer(code, reading, m):
    """The decoder sees only the message and target excess at the scheduled time."""
    q = Fraction(str(m["thresholds"][code]))
    delta = Fraction(reading) - q
    if not delta:
        return "inconsistent"
    return "above" if delta > 0 else "below"


def read(time, clean=False, score=None, excess=None):
    certificate = check(time, clean)
    if not certificate:
        return {
            "time": time,
            "decision": "refuse",
            "reason": "Opposite starts can coincide for the same binary",
        }
    m = policy(time, clean)
    size = certificate["messages"]
    result = {
        "time": time,
        "channel_error": "0" if clean else ".00001",
        "messages": size,
        "bits": (size - 1).bit_length(),
        "clock": "3e-10",
    }
    if score is None:
        if excess is not None:
            raise ValueError("Enter a score or channels")
        return dict(**result, cuts=m["cuts"], thresholds=m["thresholds"])
    if not Fraction("-.044") <= Fraction(score) <= Fraction(".045"):
        raise ValueError("Score outside a conservative physical range")
    code = choose(score, m)
    result.update(message=code, threshold=m["thresholds"][code])
    if excess is not None:
        result.update(decision=answer(code, excess, m))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--time", required=True)
    parser.add_argument("--clean", action="store_true")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--score")
    inputs.add_argument("--channels", nargs=16)
    parser.add_argument("--excess")
    args = parser.parse_args()
    try:
        score = channel_score(args.channels) if args.channels else args.score
        print(json.dumps(read(args.time, args.clean, score, args.excess), indent=2))
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
