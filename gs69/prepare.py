"""Construct the blind challenge from the published GS62 comparisons."""
from pathlib import Path
import json,sys


def equality(words):
    # A restricted growth string is the partition into equal responses.
    result=[]
    for col in zip(*words,strict=True):
        names=list(dict.fromkeys(col))
        assert 2<=len(names)<=3 and set(names)<=set("012")
        result.append(''.join(str(names.index(x)) for x in col))
    return result


def strip(src):
    groups=equality(src['answers'])
    panels=list(map(sorted,src['panels']))
    assert len(groups)==4533 and len(groups[0])==402
    assert len(panels)==834 and all(len(p)==len(set(p))==401 for p in panels)
    return dict(groups=groups,panels=panels)


if __name__=='__main__':
    doc=json.loads(Path(sys.argv[1]).read_text())
    Path(sys.argv[2]).write_text(json.dumps(strip(doc),separators=(',',':'))+'\n')
