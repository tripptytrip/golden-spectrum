#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export SOURCE_DATE_EPOCH=1798243200 TZ=UTC
for pass in 1 2; do
    pdflatex -halt-on-error -interaction=nonstopmode -output-directory="$tmp" influence.tex > "$tmp/console" || { tail -40 "$tmp/console"; exit 1; }
done
if grep -E 'Overfull|LaTeX Warning|Package .* Warning' "$tmp/influence.log"; then exit 1; fi
cp "$tmp/influence.pdf" "${1:-influence.pdf}"
