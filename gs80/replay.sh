#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
case "$*" in
  --quick) mode=quick ;;
  "") mode=full ;;
  --train) mode=train ;;
  *) echo "Usage: bash replay.sh [--quick | --train]" >&2; exit 2 ;;
esac
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sha256sum --check --quiet plan.sha256 test-plan.sha256 frozen.sha256 decisions.sha256
if [[ "$mode" == train ]];then
    python3 train.py "$tmp" > "$tmp/fit.txt"
    for f in training.json weights.json fit.txt;do cmp "data/$f" "$tmp/$f";done
    cat "$tmp/fit.txt"
else
    cp data/weights.json "$tmp/"
fi
if [[ "$mode" == quick ]];then
    cp data/decisions.jsonl "$tmp/"
else
    python3 trial.py "$tmp/weights.json" "$tmp/decisions.jsonl"
    cmp data/decisions.jsonl "$tmp/decisions.jsonl"
fi
python3 audit.py "$tmp" "$tmp" > "$tmp/audit.txt"
python3 certify.py "$tmp" > "$tmp/certify.txt"
for f in triples.csv cells.json audit.txt certify.txt counterexamples.json;do cmp "data/$f" "$tmp/$f";done
cat "$tmp/audit.txt" "$tmp/certify.txt"
python3 build.py "$tmp" "$tmp/explore.html"
cmp explore.html "$tmp/explore.html"
if [[ "$mode" != quick ]];then
    python3 score.py "$tmp" "$tmp" > "$tmp/score.txt"
    python3 controls.py "$tmp" > "$tmp/controls.txt"
    for f in results.csv score.txt controls.txt;do cmp "data/$f" "$tmp/$f";done
    cat "$tmp/score.txt" "$tmp/controls.txt"
fi
echo "GS80 $mode replay passed."
