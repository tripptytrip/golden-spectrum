#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
case "$*" in
  --quick) full=0;;
  "") full=1;;
  *) echo "Usage: bash replay.sh [--quick]" >&2;exit 2;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check plan.sha256
if (( full ));then
    g++ -std=c++20 -O3 -Wall -Wextra sweep.cpp -o "$tmp/sweep"
    "$tmp/sweep" "$tmp/old" "$tmp/labels" > "$tmp/sweep.txt"
    python3 prepare.py "$tmp"
    for f in bits.txt key.txt sweep.txt;do cmp "data/$f" "$tmp/$f";done
    python3 small.py --find > "$tmp/small.txt"
    cmp data/small.txt "$tmp/small.txt"
    python3 binary.py "$tmp/binary.txt" --find
    cmp data/binary.txt "$tmp/binary.txt"
fi
python3 reader.py data/bits.txt "$tmp/read.txt"
cmp data/read.txt "$tmp/read.txt"
python3 score.py "$tmp/read.txt" > "$tmp/score.txt"
cmp data/score.txt "$tmp/score.txt"
cat "$tmp/score.txt"
sed -n '/^\\begin{verbatim}$/,/^\\end{verbatim}$/p' binary.tex | sed '1d;$d' > "$tmp/paper.txt"
cmp data/small.txt "$tmp/paper.txt"
python3 small.py
python3 binary.py data/binary.txt
python3 audit.py > "$tmp/audit.txt"
cmp data/audit.txt "$tmp/audit.txt"
cat "$tmp/audit.txt"
python3 orbits.py > "$tmp/orbits.txt"
cmp data/orbits.txt "$tmp/orbits.txt"
python3 build.py "$tmp/view"
cmp explore.html "$tmp/view"
echo 'GS73 checks passed.'
