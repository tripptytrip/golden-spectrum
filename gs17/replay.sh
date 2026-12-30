#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
src=$PWD
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
for opt in "$@"; do
    case "$opt" in
        --atlas)
            atlas=${ATLAS_DIR:-"$src/../../geometry-atlas"}
            py=${ATLAS_PYTHON:-"$atlas/.venv/bin/python"}
            "$py" -IB "$src/extract.py" "$atlas" > atlas.json
            cmp "$src/atlas.json" atlas.json
            echo 'The local Atlas extract and all eight source file hashes match.'
            ;;
        --paper)
            cp -r "$src/note" .
            cp "$src/correspondence.csv" .
            bash note/build.sh
            if cmp -s geometry.pdf "$src/geometry.pdf"; then
                echo 'Reproduced the illustrated paper byte for byte.'
            else
                echo 'Rebuilt the paper. PDF bytes differ from the original.'
            fi
            ;;
        --witness)
            python3 -IB "$src/../gs16/witness.py"
            for name in words primes distances; do
                cmp "$name.csv" "$src/../gs16/$name.csv"
            done
            ;;
        *) echo "Unknown option $opt" >&2; exit 1;;
    esac
done
python3 -IB "$src/compare.py" > checks.txt
cmp checks.txt "$src/checks.txt"
for f in correspondence unit-edges matchings changes diagonals separation; do
    cmp "$f.csv" "$src/$f.csv"
done
cat checks.txt
python3 -IB "$src/enumerator.py"
