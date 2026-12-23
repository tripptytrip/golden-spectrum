#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "$*" in
  --quick) opts=();;
  "") opts=(--full);;
  *) echo 'Usage: bash replay.sh [--quick]' >&2; exit 2;;
esac
sha256sum -c plan.sha256
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
python3 certificate.py > "$tmp/proof.txt"
cmp data/proof.txt "$tmp/proof.txt"
tail -1 "$tmp/proof.txt"
python3 observe.py "$tmp/table.json" "${opts[@]}" | tee "$tmp/direct.txt"
cmp data/observations.json "$tmp/table.json"
if [[ "$#" == 0 ]]; then cmp data/direct.txt "$tmp/direct.txt"; fi
python3 neighbours.py "$tmp/neighbours.hex" > "$tmp/neighbours.txt"
cmp data/neighbours.hex "$tmp/neighbours.hex"
cmp data/neighbours.txt "$tmp/neighbours.txt"
head -2 "$tmp/neighbours.txt"
python3 build.py "$tmp/explore.html"
cmp explore.html "$tmp/explore.html"
python3 family.py "$tmp/family.json" --generate "${opts[@]}" | tee "$tmp/family-direct.txt"
cmp data/family.json "$tmp/family.json"
if [[ "$#" == 0 ]]; then cmp data/family-direct.txt "$tmp/family-direct.txt"; fi
python3 family.py "$tmp/family.json" | tee "$tmp/family.txt"
cmp data/family.txt "$tmp/family.txt"
mkdir "$tmp/blind"
cp recover.py "$tmp/blind/"
(cd "$tmp/blind" && python3 -I recover.py ../table.json result.json)
python3 score.py "$tmp/table.json" "$tmp/blind/result.json" | tee "$tmp/results.txt"
cmp data/results.txt "$tmp/results.txt"
if [[ "$#" == 0 ]]; then
    python3 onepanel.py "$tmp/table.json" "$tmp/one.json"
    (cd "$tmp/blind" && python3 -I recover.py ../one.json one.json)
    python3 onepanel.py --check "$tmp/blind/one.json"
fi
if [[ -f ../gs59/data/extra401.json ]]; then python3 compare.py ../gs59; fi
echo 'GS60 checks passed.'
