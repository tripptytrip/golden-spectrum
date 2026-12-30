#!/usr/bin/env bash
# Replay the 32 audits listed in LEAN.md, one directory at a time.
set -euo pipefail
usage() {
    echo "Usage: bash check-lean.sh --std | --all PATH_TO_LAKE_PROJECT" >&2
    exit 2
}

case "${1:-}" in
    --std) [[ $# == 1 ]] || usage ;;
    --all)
        [[ $# == 2 ]] || usage
        bridge=$(cd -- "$2" && pwd -P)
        ;;
    *) usage ;;
esac

cd -- "$(dirname -- "$0")"
unset PYTHONOPTIMIZE
export LEAN_NUM_THREADS="${LEAN_NUM_THREADS:-1}"
if [[ $1 == --all ]]; then
    expected=$(cut -d '"' -f2 gs57/lean/lakefile.toml | grep -E '^[a-f0-9]{40}$')
    actual=$(git -C "$bridge/.lake/packages/mathlib" rev-parse HEAD)
    if [[ $actual != "$expected" ]]; then
        echo "Expected mathlib $expected, found $actual" >&2
        exit 1
    fi
fi

checked=0
skipped=0
studies=(
    gs16 gs{57..75} gs{78..80}
    benchmarks/{blind-measurements,compose-measurements,delayed-value,joint-measurements}
    benchmarks/{learn-moves,learn-panels,learned-influence,learned-stopping,observation-value}
)
for study in "${studies[@]}"; do
    dir=$study/lean
    args=()
    if [[ -f "$dir/lakefile.toml" ]]; then
        if [[ $1 == --std ]]; then
            ((skipped += 1))
            continue
        fi
        grep -Fxq "rev = \"$expected\"" "$dir/lakefile.toml" || {
            echo "Unexpected mathlib revision in $dir/lakefile.toml" >&2
            exit 1
        }
        args=("$bridge")
    fi
    echo "Checking $dir"
    bash "$dir/check.sh" "${args[@]}"
    ((checked += 1))
done
echo "Lean audits passed in $checked directories. Skipped $skipped mathlib directories."
