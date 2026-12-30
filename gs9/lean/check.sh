#!/usr/bin/env bash
# Use this Lake project or pass a project with the same Mathlib revision.
set -euo pipefail
cd -- "$(dirname -- "$0")"
if ! command -v lean >/dev/null && [ -f "$HOME/.elan/env" ]; then
    source "$HOME/.elan/env"
fi
bridge=${1:-.}
if [[ ! -d "$bridge" || ( "$bridge" == "." && ! -f lake-manifest.json ) ]]; then
    echo "Run lake update and lake exe cache get here, then bash check.sh ." >&2
    exit 1
fi
base=$(cd "$bridge" && lake env printenv LEAN_PATH)
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
mkdir "$out/Golden"
export LEAN_PATH="$out:$base"
lean --version
for f in Arithmetic Return Local
do
    echo "Checking Golden.$f"
    lean -DwarningAsError=true -o "$out/Golden/$f.olean" "Golden/$f.lean"
done
for f in Geometry Unique Power Primitive Transfer Parity Hierarchy Infinite Compose Signature Split Agreement Lift Divisor Example Four Towers
do
    echo "Checking $f"
    lean -DwarningAsError=true -o "$out/$f.olean" "$f.lean"
done
lean -DwarningAsError=true Audit.lean | tee "$out/audit"
python3 - "$out/audit" <<'PY'
import re, sys
from pathlib import Path
expected = re.findall(r'^#print axioms (\S+)', Path('Audit.lean').read_text(), re.M)
audit = Path(sys.argv[1]).read_text()
standard = {'propext', 'Classical.choice', 'Quot.sound'}
for name in expected:
    item = re.search("'" + re.escape(name) + r"' depends on axioms:\s*\[([^\]]+)\]", audit)
    if not item:
        if f"'{name}' does not depend on any axioms" in audit:
            continue
        raise SystemExit('Missing audit entry for ' + name)
    extra = {k.strip() for k in item.group(1).split(',')} - standard
    if extra:
        raise SystemExit(f'Unexpected axioms for {name} {sorted(extra)}')
if not expected:
    raise SystemExit('Empty audit')
print('All', len(expected), 'declarations passed the dependency audit.')
PY
