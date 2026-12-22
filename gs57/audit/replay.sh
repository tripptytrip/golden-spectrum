#!/usr/bin/env bash
# Use the pinned MIT solution export. Supply its compressed path to work offline.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
if ! command -v lean >/dev/null && test -f "$HOME/.elan/env"; then
    source "$HOME/.elan/env"
fi
bin=$(cd "$here/../lean" && lean --print-prefix)/bin
"$bin/lean" --version
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
if [ "$#" -gt 0 ]; then
    src=$1
else
    src="$work/solution.ndjson.zst"
    curl --fail --location --retry 3 --output "$src" \
        'https://math.mit.edu/~drew/erh/exports/ExtendedRiemannHypothesis.solution.ndjson.zst'
fi
zstd -dc -- "$src" > "$work/solution.ndjson"
cd "$work"
echo '496f3f5c8d6c1e6eabbbbdccc66b1eeece90d519477a00db25fe74515adb46ea  solution.ndjson' | sha256sum -c -
cp "$here/nanoda.json" .
"$bin/nanoda_bin" nanoda.json 2>&1 | tee nanoda.txt
grep -Fq 'theorem OAI.NumberTheory.ERH.extended_riemann_hypothesis.' nanoda.txt
grep -Fq 'Checked 137358 declarations with no errors' nanoda.txt
"$bin/con-leche" --verified --jobs=5 solution.ndjson 2>&1 | tee con-leche.txt
grep -Fq 'accepted' con-leche.txt
echo 'Both checkers passed on the pinned export.'
