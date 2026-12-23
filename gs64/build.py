"""Embed the actual digit strings, cofactor vectors and four earlier examples."""
from pathlib import Path
import json,sys
from panels64 import load
root=Path("inputs")
old={"545":(root/"digits.txt").read_text().splitlines()[545]}
for e in (831,832,833):
    old[str(e)]="".join(format(x,'x') for x in load(e))
source=dict(k=(root/"cofactors.txt").read_text().split(),
            prior=(root/"cofactors831.txt").read_text().split(),
            earlier=old,
            series=[(root/f"panel{i}.txt").read_text().splitlines() for i in range(9)])
assert all(len(x)==834 for x in source["series"])
html=Path("viewer.in").read_text()
assert html.count("__DATA__")==1
Path(sys.argv[1]).write_text(html.replace("__DATA__",json.dumps(source,separators=(',',':'))))
