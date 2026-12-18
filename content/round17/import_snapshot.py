"""Recheck cumulative releases locally. Only aggregates and rendered sections are published."""
import csv, json, os, sys, shutil
from pathlib import Path
from collections import Counter

here = Path(__file__).resolve().parent
root = here.parents[2] / 'scene_runs'
media = here / 'media'
def read(p):
    rows = list(map(json.loads, p.open()))
    result = {t['id']: t for t in rows}
    assert len(result) == len(rows)
    return result
def folder(i):
    d, = root.glob('volume_mesh_R' + str(i) + '_2*')
    return d
v = {}
rows = []
for i in (6,7,8,9,10,11,12,13,14,'14_review',15,16,17):
    prev = v
    release = folder(i) / 'release'
    v = read(release / 'volume_index.jsonl')
    assert prev.keys() <= v.keys()
    if i == 6:
        original = read(release / 'delivery.jsonl')
        old = v
    if i == 8:
        interim = v
    if i == 13:
        before_review = v
    inc = v.keys() - prev.keys()
    soft = sum(t['deformable'] for t in v.values())
    bylib = Counter(v[k]['library'] for k in inc)
    rows.append([str(i).replace('14_review','14 补充'),len(v),len(v)-soft,soft,*([len(inc),bylib['home'],bylib['logistics'],bylib['factory']] if i!=6 else ['']*4)])
all_assets = read(release/'delivery.jsonl')
assert original.keys() <= all_assets.keys()
assert (len(original),len(all_assets),len(original.keys() & v.keys())) == (58849,81767,14723)
assert [t[4] for t in rows[1:]] == [2474,13,4,9,11,15,15,14,4,41,180,104]
assert [len(t) for t in (old,interim,before_review,v)] == [11985,14472,14526,14869]
assert Counter(v[k]['library'] for k in v.keys()-old.keys()) == dict(home=1809,logistics=944,factory=131)
assert Counter(all_assets[k]['library'] for k in all_assets.keys()-original.keys()) == dict(logistics=950,factory=21968)
pool = read(folder(14)/'未收录候选.jsonl').keys() | read(folder(14)/'release/new_meshes.jsonl').keys()
assert len(pool)==6617 and pool-(v.keys()-before_review.keys())==read(folder(17)/'未收录候选.jsonl').keys()
# Match the initial logistics cohorts to the current release, without adding them twice.
scale = read(folder(8)/'release/source_unit_index.jsonl')
review = read(folder(8)/'release/logistics_review.jsonl')
clues = read(folder(8)/'logistics/normalized_checks.jsonl')
assert (len(scale),len(review),len(clues)) == (4152,1191,78)
assert not scale.keys() & review.keys() and clues.keys() <= scale.keys()
for batch, count in [(scale,223),(review,4)]:
    accepted = batch.keys() & v.keys()
    assert len(accepted)==count
    assert all(batch[k]['source_sha256']==v[k]['source_sha256'] for k in accepted)
assert clues.keys() & v.keys() == {'prompt_floor-and-access_783'}
assert not v['prompt_floor-and-access_783']['deformable']
for name in ['main','variants']:
    data = json.loads((folder(11)/(name+'.json')).read_text())
    assert data['checked']==22918 and not data['errors']
with (media/'rounds.csv').open('w',encoding='utf-8-sig') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['轮次','累计正式','累计普通体','累计整件软体','本轮新增','家居新增','物流新增','工厂新增'])
    out.writerows(rows)
print(rows,flush=True)
# Use a scratch directory so historical runs stay unchanged.
import tempfile
with tempfile.TemporaryDirectory() as scratch:
    os.chdir(scratch)
    helper = folder(8) / 'audit'
    sys.path.insert(0,str(helper))
    os.symlink(helper/'raster.so','raster.so')
    import inspect_meshes as renderer
    for name, key in [('pallet','pallets_255'),('shelf','racking-systems_011'),('ring','building-structure_1286'),('wall','building-structure_705'),('pad','bedroom-living-accessories_528'),('foam','deep-cleaning-equipment_1054'),('tile','floor-and-access_702')]:
        x=v['prompt_'+key]
        assert x['id'] not in interim
        renderer.one((release,x))
        shutil.copyfile(renderer.out/(x['mesh_sha256']+'.webp'),media/(name+'.webp'))
        print(name,x['cells'],x['library'],flush=True)
