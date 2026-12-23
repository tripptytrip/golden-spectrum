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
python3 build.py "$tmp/explore.html"
cmp explore.html "$tmp/explore.html"
head -7 "$tmp/proof.txt"
tail -2 "$tmp/proof.txt"
python3 observe.py "$tmp/endpoints.json" "${opts[@]}" | tee "$tmp/direct.txt"
cmp data/observations.json "$tmp/endpoints.json"
python3 observe.py "$tmp/ladder.json" --all "${opts[@]}" | tee "$tmp/ladder-direct.txt"
cmp data/ladder.json "$tmp/ladder.json"
if [[ "$#" == 0 ]]; then
    cmp data/direct.txt "$tmp/direct.txt"
    cmp data/ladder-direct.txt "$tmp/ladder-direct.txt"
fi
mkdir "$tmp/blind"
cp recover.py joint.py "$tmp/blind/"
(cd "$tmp/blind" && python3 joint.py ../ladder.json all.json)
python3 score.py "$tmp/ladder.json" "$tmp/blind/all.json" | tee "$tmp/ladder-results.txt"
cmp data/ladder-results.txt "$tmp/ladder-results.txt"
if [[ "$#" == 0 ]]; then
    (cd "$tmp/blind" && python3 -I recover.py ../endpoints.json pair.json)
    python3 score.py "$tmp/endpoints.json" "$tmp/blind/pair.json" | tee "$tmp/results.txt"
    cmp data/results.txt "$tmp/results.txt"
fi
if [[ -f ../gs60/data/observations.json ]]; then
    python3 compare.py | tee "$tmp/compare.txt"
    cmp data/compare.txt "$tmp/compare.txt"
fi
echo 'GS62 checks passed.'
