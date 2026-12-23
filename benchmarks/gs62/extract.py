"""Rebuild the portable fixtures from the Golden Spectrum v0.7.0 archive."""
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from hashlib import sha256
import sys

base=Path(__file__).resolve().parent
out=base/'inputs'
out.mkdir(exist_ok=True)
source=Path(sys.argv[1]) if len(sys.argv)>1 else base.parent.parent
def read(study):
    root=source/study
    for line in (root/'SHA256SUMS').read_text().splitlines():
        tag,name=line.split('  ',1)
        assert sha256((root/name).read_bytes()).hexdigest()==tag,name
    spec=spec_from_file_location(study,root/'design.py')
    mod=module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod,root/'inputs'
def save(name,rows):
    (out/name).write_text(''.join(f'{a:0100x}\n' for a in rows))
gs62,path=read('gs62')
cases=gs62.catalogue(path)
assert len(cases)==834 and all(v[0]==0 and v[:397]==cases[0][:397] for v in cases)
save('fixed.hex',cases[0][1:397])
save('four.hex',[r for panel in cases for r in panel[-4:]])
(out/'k.txt').write_bytes((path/'cofactors.txt').read_bytes())
gs60,path=read('gs60')
save('old.hex',gs60.panels(path)[-1][1:])
print('Copied 396 fixed rows, 834 sets of four, the cofactor vector and the GS60 comparison.')
