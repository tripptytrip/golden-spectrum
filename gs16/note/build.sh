#!/usr/bin/env bash
# Usage from gs16: bash note/build.sh [destination]
set -euo pipefail
dest=${1:-.}
mkdir -p "$dest"
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
export SOURCE_DATE_EPOCH=1797811200 FORCE_SOURCE_DATE=1
for pass in 1 2
do
    pdflatex -interaction=nonstopmode -halt-on-error -output-directory="$temp" note/optimal.tex > "$temp/pass-$pass.txt" || { tail -32 "$temp/pass-$pass.txt"; exit 1; }
done
if grep -E 'Overfull|LaTeX Warning' "$temp/pass-2.txt"; then exit 1; fi
cp "$temp/optimal.pdf" "$dest/optimal.pdf"
