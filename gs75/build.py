from pathlib import Path
import json,sys
html=Path("viewer.in").read_text(encoding="utf-8")
for key,name in [("DATA","drops"),("POLICY","policy"),("HARD","hard")]:
    content=json.loads(Path(sys.argv[1],name+".json").read_text(encoding="utf-8"))
    html=html.replace("__"+key+"__",json.dumps(content,separators=(",",":")))
Path(sys.argv[2]).write_text(html,encoding="utf-8")
