"""LOOK 2 (nothing registered yet): every prime up to 30,000 whose answers vary.  How many parity relations hold on
its yes-inputs, and when exactly one holds, is its mask the non-square pattern?  Grouped by dial size."""
import csv
import collections
import rebuild as R
import look_parity as L
rows = [r for r in csv.DictReader(open("census-to-30000.csv")) if r["kind"] in "CU"]; tab = collections.defaultdict(lambda: [0, 0, 0, 0]); bad = []
for r in rows:
    p = int(r["prime"]); masks, _ = L.parity_masks(R.answers(p, L.st)); non = sum((1 << j) for j, q in enumerate(R.Q[:9]) if L.leg(p, q) == -1); key = r["dials"] or "none"
    t = tab[key]; t[0] += 1
    if len(masks) == 0: t[1] += 1
    elif len(masks) == 1:
        t[2] += 1; t[3] += masks[0] == non
        if masks[0] != non: bad.append((p, key, masks[0], non))
    # with several relations: is the non-square pattern one of them?
    else:
        t[2] += 0; tab[key + " (several relations)"][0] += 1; tab[key + " (several relations)"][3] += non in masks
print(f"{len(rows)} primes up to 30,000 with varying answers")
print("dial size: primes | no parity relation | exactly one | of those, mask = non-square pattern")
for k in sorted(tab, key=lambda s: (len(s), s)):
    t = tab[k]
    print(f"  {k:>24}: {t[0]:4d} | {t[1]:4d} | {t[2]:4d} | {t[3]:4d}" + ("   (count where the non-square pattern is among the relations)" if "several" in k else ""))
print("disagreements:", bad[:10])
