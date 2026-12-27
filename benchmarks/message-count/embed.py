"""Refresh the self-contained replay from the recorded observations."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / f"data/{name}.json").read_text())


def table(name):
    with (ROOT / f"data/{name}.csv").open() as f:
        return list(csv.DictReader(f))


def make():
    settings = table("summary")
    displays = load("witnesses")
    params = load("gates")
    gate = params["runs"][params["choice"]]["integer"]
    assert gate == [0, -1, 1, 0, 0, 0, 0]
    for row, sample in zip(settings, displays, strict=True):
        assert row["time"] == sample["time"]
        row["readings"] = [[r["score"], r["negative"], r["positive"]] for r in sample["readings"]]
    counts = {}
    for entry in table("sample_sizes"):
        series = counts.setdefault(entry["time"], {})
        hits = series.setdefault(entry["orbits"], [0, 0])
        hits[0] += int(entry["messages"] == "3")
        hits[1] += 1
    path = ROOT / "explore.html"
    html = path.read_text()
    start = '<script type="application/json" id="data">'
    prefix, block = html.split(start)
    _, suffix = block.split("</script>", 1)
    payload = json.dumps(
        {"times": settings, "weights": gate, "counts": counts}, separators=(",", ":")
    )
    path.write_text(prefix + start + payload + "</script>" + suffix)


if __name__ == "__main__":
    make()
