#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mode="$*"
case "$mode" in
    --quick) opts=();;
    "") opts=(--full);;
    *) echo 'Usage: bash replay.sh [--quick]' >&2;exit 2;;
esac
sha256sum -c plan.sha256
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
python3 earlier.py
python3 certificate.py > "$tmp/base.txt"
tail -3 "$tmp/base.txt"
for name in profiles corners targets; do
    python3 "$name.py" > "$tmp/$name.txt"
    cmp "data/$name.txt" "$tmp/$name.txt"
done
head -1 "$tmp/profiles.txt"
tail -3 "$tmp/corners.txt"
head -5 "$tmp/targets.txt"
python3 observe.py "$tmp/answers.json" --all "${opts[@]}"
cmp data/ladder.json "$tmp/answers.json"
python3 trial.py "$@" | tee "$tmp/reader.txt"
if [[ "$mode" != --quick ]];then
    cmp data/reader.txt "$tmp/reader.txt"
fi
echo 'GS63 checks passed.'
