"""Make a self-contained replay. Recompute true gains in the viewer only for diagnosis."""

import json

from experiment import DATA, ROOT


def source():
    payload = {}
    for name in ("old", "new", "low", "neutral"):
        g = json.loads((DATA / (name + ".json")).read_text())
        payload[name] = [
            dict(
                w=r["wiring"],
                z=r["start"],
                moves=[m[0] for m in r["fits"][-1]["scores"]["pooled"]["moves"]],
                last=r["fits"][-1]["scores"]["pooled"]["last"],
            )
            for r in g["rows"]
        ]
    summary = json.loads((DATA / "summary.json").read_text())
    payload["evidence"] = summary["partial"]
    return (
        (ROOT / "viewer.txt")
        .read_text()
        .replace("@DATA@", json.dumps(payload, separators=(",", ":")))
    )


if __name__ == "__main__":
    (ROOT / "explore.html").write_text(source())
