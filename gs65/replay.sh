#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "$*" in
  --quick) observations=no;;
  --decode) observations=decode;;
  "") observations=yes;;
  *) echo 'Usage: bash replay.sh [--quick | --decode]' >&2; exit 2;;
esac
sha256sum -c plan.sha256
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
for name in checks panels; do
    python3 "$name.py" >"$tmp/$name.txt"
    cmp "data/$name.txt" "$tmp/$name.txt"
    tail -n 8 "$tmp/$name.txt"
done
python3 lean_model.py
python3 build.py "$tmp/explore.html"
cmp "$tmp/explore.html" explore.html
if [[ "$observations" != no ]]; then
    args=()
    if [[ "$observations" == yes ]]; then
        args+=(--full)
        cp data/observed.txt "$tmp/expected"
    else
        head -n -1 data/observed.txt >"$tmp/expected"
    fi
    python3 -u measured.py "${args[@]}" |tee "$tmp/report"
    cmp "$tmp/expected" "$tmp/report"
fi
echo 'GS65 checks passed.'
