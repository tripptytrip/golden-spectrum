"""Refresh the small offline viewer from recorded repeat positions."""

import json
from pathlib import Path

from summary import rows


def render():
    data = [
        [
            int(q["centre"]),
            q["radius"],
            int(q["periods"]),
            int(q["first"]),
            list(map(int, q["signed_steps"].split())),
        ]
        for q in rows("orders")
        if q["panel"] == "new"
    ]
    path = Path(__file__).with_name("explore.html")
    a, body = path.read_text().split("/*rows*/")
    _, b = body.split("/*end*/")
    path.write_text(a + "/*rows*/" + json.dumps(data, separators=(",", ":")) + "/*end*/" + b)


if __name__ == "__main__":
    render()
