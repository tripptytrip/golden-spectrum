"""Rebuild the offline replay from the frozen weights with the standard library."""

import json

from theory import ROOT, read


def payload():
    masks = [{} for _ in range(20)]
    for name in ("credit", "matched", "replication"):
        for f in read(name):
            if f["n"] != 100:
                continue
            row = masks[f["seed"]]
            assert row.setdefault("order", f["wiring"]) == f["wiring"]
            row[f.get("method", name) + str(f["step"])] = "".join(
                "1" if x > 0 else "0" for x in f["logits"]
            )
    d = read("reader")
    return dict(masks=masks, readers=[f["weights"] for f in d["fits"]], chosen=d["selected"])


def source():
    return (
        (ROOT / "viewer.txt")
        .read_text()
        .replace("@DATA@", json.dumps(payload(), separators=(",", ":")))
    )


if __name__ == "__main__":
    (ROOT / "explore.html").write_text(source())
