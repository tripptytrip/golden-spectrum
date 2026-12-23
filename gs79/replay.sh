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
sha256sum --check --quiet plan.sha256 test-plan.sha256 frozen.sha256 proposals.sha256 extension.sha256
if [[ "$mode" == train ]]; then
  python3 train.py "$tmp" > "$tmp/fit.txt"
  for f in training.json weights.json fit.txt;do cmp "data/$f" "$tmp/$f";done
  cat "$tmp/fit.txt"
else
  cp data/weights.json "$tmp/"
fi
if [[ "$mode" == quick ]];then
  cp data/low.jsonl "$tmp/"
else
  python3 experiment.py prepare "$tmp"
  cmp data/low.jsonl "$tmp/low.jsonl"
fi
mkdir "$tmp/reader"
cp select_group.py "$tmp/weights.json" "$tmp/reader/"
(cd "$tmp/reader";python3 select_group.py weights.json) < "$tmp/low.jsonl" > "$tmp/proposals.jsonl"
cmp data/proposals.jsonl "$tmp/proposals.jsonl"
echo "517 proposals reproduced using only signed singles and pairs."
python3 audit.py "$tmp" "$tmp" > "$tmp/audit.txt"
python3 certificate.py "$tmp" "$tmp" > "$tmp/certificate.txt"
python3 build.py "$tmp" "$tmp/explore.html"
for f in audit.txt audit-groups.json groups.csv certificate.txt worlds.json;do cmp "data/$f" "$tmp/$f";done
cmp explore.html "$tmp/explore.html"
cat "$tmp/audit.txt"
tail -2 "$tmp/certificate.txt"
if [[ "$mode" != quick ]];then
  python3 live.py "$tmp" > "$tmp/live.txt"
  python3 experiment.py score "$tmp" > "$tmp/score.txt"
  python3 census.py "$tmp/weights.json" > "$tmp/census.txt"
  python3 retry.py "$tmp" "$tmp" > "$tmp/retry.txt"
  for f in live.txt score.txt results.csv census.txt retry.txt retry.csv;do cmp "data/$f" "$tmp/$f";done
  cat "$tmp/live.txt" "$tmp/census.txt" "$tmp/score.txt" "$tmp/retry.txt"
fi
echo "GS79 $mode replay passed."
