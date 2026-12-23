"""Optional check by Rowan using Wren's earlier GS59 decoder and direct FLINT determinants."""
from hashlib import sha256
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import json
import sys
from flint import fmpz_mat, nmod_mat

base=Path(__file__).resolve().parent
path=Path(sys.argv[1]) if len(sys.argv)>1 else base.parent/'wren/gs59-decoder/decoder.py'
spec=spec_from_file_location('wren_decoder',path)
decoder=module_from_spec(spec)
spec.loader.exec_module(decoder)
print('GS59 decoder SHA256',sha256(path.read_bytes()).hexdigest())

def measure(name):
    tab=json.loads((base/'data'/name).read_text())
    r=decoder.decode(tab['answers'],tab['reference'])
    assert r['d']==401
    values=[]
    for panel in tab['panels']:
        M=decoder.panel_matrix(r,panel).tolist()
        assert len(M)==401
        det=abs(int(fmpz_mat(M).det()))
        q,s=divmod(det,2**400)
        assert s==0 and q>0
        e=0
        while q%3==0:
            q//=3
            e+=1
        rank=nmod_mat(M,3).rank()
        assert q==1 and rank==401-int(e>0)
        values.append(e)
    print(name,'panels',len(values),'first depths',values[:6])
    return values

if __name__=='__main__':
    pair=measure('observations.json')
    full=measure('ladder.json')
    # Open only the panel ordering after both recoveries.
    def key(j):
        return sha256(f'gs59/401/target list/{j}'.encode('ascii')).digest()
    assert pair==[832+i for i in sorted(range(2),key=key)]
    assert full==sorted(range(834),key=key)
    print('All direct sign determinants and ranks agree in panel order.')
