"""Check a fitted schedule on continuous phases, eccentricities and perturbations."""

import json

from audit import save
from orbit import DATA, certify


def run():
    rows = []
    for m in json.loads((DATA / "policies.json").read_text()):
        entry = {
            "time": m["time"],
            "messages": m["learned"],
            "accepted": False,
            "leaves": "",
            "margin": "",
            "detail": "",
        }
        if m["learned"] != "refuse":
            try:
                n, _, _depth, v = certify.partition(
                    t=m["time"],
                    clock="3e-10",
                    cuts=m["cuts"],
                    thresholds=m["thresholds"],
                    slack="1e-8",
                )
                entry.update(accepted=True, leaves=n, margin=float(v.lower()))
            except ValueError as exc:
                entry.update(detail=str(exc))
        print(entry, flush=True)
        rows.append(entry)
    save("upper", rows)


if __name__ == "__main__":
    run()
