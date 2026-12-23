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
sha256sum -c plan.sha256 repeat.sha256 probes.sha256
if (( full ));then
  for name in observe four audit;do
    g++ -O3 -std=c++20 "$name.cpp" -o "$tmp/$name"
  done
fi
for mode in first repeat;do
  dst="$tmp/$mode"
  mkdir -p "$dst"
  if [[ "$mode" == first ]];then src=data;opts=();else src=data/repeat;opts=(--repeat);fi
  if (( full ));then
    python3 model.py | "$tmp/observe" "${opts[@]}" > "$dst/raw.txt" 2>"$dst/selection.txt"
    cmp "$src/raw.txt" "$dst/raw.txt"
    cmp "$src/selection.txt" "$dst/selection.txt"
    echo "$mode sample reproduced."
    python3 audit.py "$src" | "$tmp/audit" >"$dst/audit.txt"
    cmp "$src/audit.txt" "$dst/audit.txt"
    echo "Scalar recurrences agree over two intervals."
  fi
  python3 views.py "$src" "$dst"
  if (( full ));then
    ln -s "$tmp/four" "$dst/four"
    python3 infer.py "$dst" golden silver plastic tribonacci two ten threehalves > "$dst/log"
    cmp "$src/reads.json" "$dst/reads.json"
    echo "Grid and point readers reproduced."
  fi
  python3 score.py "$src" "$dst" > "$dst/results.txt"
  for part in results.txt prediction.txt frame.json;do cmp "$src/$part" "$dst/$part";done
  cat "$dst/results.txt"
done
if (( full ));then
  python3 probes.py "$tmp/probes.txt" --generate > "$tmp/probes-report.txt"
  cmp data/probes.txt "$tmp/probes.txt"
else
  python3 probes.py data/probes.txt > "$tmp/probes-report.txt"
fi
cmp data/probes-report.txt "$tmp/probes-report.txt"
cat "$tmp/probes-report.txt"
python3 build.py "$tmp/offline"
cmp explore.html "$tmp/offline"
echo "GS71 checks passed."
