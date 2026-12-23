"""Two recorded cycles from the previous cooler study, with one timing variable.
Optional regeneration from the GS31 and GS32 exports supplied as arguments."""
import csv,sys
from pathlib import Path

def prepare(gs31,gs32,out):
    def selected(t):
        return t["cycle"] in ("611","733") and t["model"]=="restricted"
    with gs31.open() as f:
        data={t["cycle"]:[t[k] for k in ("phase","held_bar","cooler","measured")]
              for t in csv.DictReader(f) if selected(t)}
    with gs32.open() as f:
        table=csv.reader(f)
        next(table)
        for idx,name,*raw in table:
            if idx in data and name=="TS4":
                t=list(map(int,raw))
                assert len(t)==60
                data[idx].append(f"{(sum(t[-10:])-sum(t[:10]))/1e9:.4f}")
    with out.open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(["cycle","phase","bar","cooler","six_bits","TS4_change_C"])
        for i in ["611","733"]:writer.writerow([i]+data[i])

if __name__=="__main__":prepare(*map(Path,sys.argv[1:]))
