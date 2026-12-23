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
for pair in corners64:corners alternate:alternate panels64:panels path:paths; do
    code=${pair%:*}
    output=${pair#*:}.txt
    python3 "$code.py" > "$tmp/$output"
    cmp "data/$output" "$tmp/$output"
done
head -1 "$tmp/corners.txt"
tail -2 "$tmp/alternate.txt"
head -5 "$tmp/panels.txt"
tail -1 "$tmp/panels.txt"
tail -2 "$tmp/paths.txt"
python3 build.py "$tmp/explore.html"
cmp explore.html "$tmp/explore.html"
if [[ "$observations" != no ]]; then
    for name in observed observed-paths;do
        args=()
        if [[ "$name" == observed-paths ]];then args+=(--paths);fi
        if [[ "$observations" == yes ]];then
            args+=(--full)
            cp "data/$name.txt" "$tmp/expected"
        else
            head -n -1 "data/$name.txt" > "$tmp/expected"
        fi
        python3 -u measured.py "${args[@]}" | tee "$tmp/report"
        cmp "$tmp/expected" "$tmp/report"
    done
fi
echo 'GS64 checks passed.'
