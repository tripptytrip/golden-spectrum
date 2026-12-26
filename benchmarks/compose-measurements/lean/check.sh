#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if ! command -v lean >/dev/null && [ -f "$HOME/.elan/env" ]; then
    source "$HOME/.elan/env"
fi
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
export LEAN_PATH="$out"
lean --version
for name in Certificate Weights Graph Width; do
    lean -DwarningAsError=true -o "$out/$name.olean" "$name.lean" | tee -a "$out/axioms"
done
python3 - "$out/axioms" <<'PY'
import re,sys
from pathlib import Path
names=[n for path in Path('.').glob('*.lean') for n in re.findall(r'^#print axioms (\S+)',path.read_text(),re.M)]
checks=Path(sys.argv[1]).read_text()
assert len(names)==12 and len(set(names))==12
for name in names:
    line=re.search(r"'"+re.escape(name)+r"' depends on axioms: \[([^]]+)\]",checks)
    if not line:
        if f"'{name}' does not depend on any axioms" in checks:
            continue
        raise ValueError(name)
    extra=set(line[1].split(', '))-{'propext','Classical.choice','Quot.sound'}
    if extra: raise ValueError((name,extra))
print('Checked dependencies for all',len(names),'declarations.')
PY
