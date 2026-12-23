#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "$*" in
  --quick|"") ;;
  *) echo 'Usage: bash replay.sh [--quick]' >&2; exit 2;;
esac
sha256sum --quiet -c plan.sha256
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
if [[ -f ../gs60/data/proof.txt ]]; then
    for file in certificate.py design.py inputs/cofactors.txt inputs/witness.json; do
        cmp "$file" "../gs60/$file"
    done
    cmp data/control.txt ../gs60/data/proof.txt
fi
python3 certificate.py > "$tmp/control.txt"
cmp data/control.txt "$tmp/control.txt"
head -3 "$tmp/control.txt"
python3 corners.py > "$tmp/corners.txt"
cmp data/corners.txt "$tmp/corners.txt"
tail -6 "$tmp/corners.txt"
python3 bounds.py > "$tmp/separation.txt"
cmp data/separation.txt "$tmp/separation.txt"
cat "$tmp/separation.txt"
if [[ "$#" == 0 ]]; then
    python3 build.py "$tmp/explore.html"
    cmp explore.html "$tmp/explore.html"
fi
echo 'GS61 checks passed.'
