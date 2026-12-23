#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "$*" in
  --quick) full=0;;
  "") full=1;;
  *) echo "Usage: bash replay.sh [--quick]" >&2;exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check plan.sha256 extension.sha256
if (( full ));then
    g++ -std=c++20 -O3 -Wall -Wextra sweep.cpp -o "$tmp/sweep"
    "$tmp/sweep" > "$tmp/sweep.txt"
    cmp data/sweep.txt "$tmp/sweep.txt"
    mkdir "$tmp/extra"
    python3 faces.py "$tmp" > "$tmp/face-summary.txt"
    python3 faces.py "$tmp/extra" --extra > "$tmp/extra/face-summary.txt"
    for f in {,extra/}{faces.txt,face-summary.txt,examples.json};do cmp "data/$f" "$tmp/$f";done
    python3 audit.py --full > "$tmp/audit.txt"
    cmp data/audit.txt "$tmp/audit.txt"
    tail -1 "$tmp/audit.txt"
else
    python3 audit.py > "$tmp/audit.txt"
    head -n -1 data/audit.txt > "$tmp/wanted"
    cmp "$tmp/wanted" "$tmp/audit.txt"
fi
python3 check.py > "$tmp/check.txt"
cmp data/check.txt "$tmp/check.txt"
cat "$tmp/check.txt"
python3 single.py > "$tmp/single.txt"
python3 catalogue.py "$tmp" > "$tmp/catalogue.txt"
for f in single.txt catalogue.txt cycles.txt;do cmp "data/$f" "$tmp/$f";done
cat "$tmp/catalogue.txt"
python3 build.py "$tmp/view"
cmp explore.html "$tmp/view"
echo 'GS72 checks passed.'
