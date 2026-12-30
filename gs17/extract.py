"""Read the local Geometry Atlas without writing to it. Requires pyarrow."""
import hashlib
import json
import sys
from pathlib import Path
import pyarrow.parquet as pq

base = Path(sys.argv[1]).resolve() / 'data'
files = {}


def read(name):
    p = base / name
    files['data/'+name] = hashlib.sha256(p.read_bytes()).hexdigest()
    if name.endswith('.json'):
        return json.loads(p.read_text())
    return pq.read_table(p).to_pylist()


def one(name, **selector):
    [match] = [r for r in read(name) if all(r[k] == v for k, v in selector.items())]
    return match


geometry = 'AG(2,3)'
plane = one('combinatorics/geometries.parquet', geometry=geometry)
del plane['seconds']
incidences = read('combinatorics/incidences.parquet')
blocks = {i: sorted(r['point'] for r in incidences if r['geometry'] == geometry and r['block'] == i)
          for i in range(plane['b'])}
assert sum(map(len, blocks.values())) == sum(r['geometry'] == geometry for r in incidences)
ids = ('3d-0001', '3d-0002', '3d-0003', '4d-0002')
links = read('shapes/relations.json')
pics = read('shapes/pictures.json')
graphs = {}
for key in ids:
    row = one('shapes/shapes.parquet', shape=key)
    edges = pics[key]['edges']
    assert len(edges) == 2*row['edges'] and edges == links['pictures'][key]['edges']
    graphs[row['name']] = dict(shape=key, vertices=row['vertices'], symmetry=row['symmetry_order'],
                               edges=list(zip(edges[::2], edges[1::2])))
relations = [r for r in links['relations'] if r['kind'] == 'inside' and
             (r['a'], r['b']) in [('3d-0001', '3d-0003'), ('2d-0002', '3d-0002')]]
assert len(relations) == 2
out = dict(plane=plane, blocks=blocks,
           steiner=one('combinatorics/steiner_triple_systems.parquet', points=9),
           q_check=one('special/geometry_join.parquet', geometry=geometry),
           quasigroups=one('algebras/steiner_quasigroups.parquet', points=9),
           graphs=graphs, relations=relations, source_sha256=files)
print(json.dumps(out, sort_keys=True, indent=2))
