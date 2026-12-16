"""Local snapshot verification. Only aggregate counts and rendered views leave the workspace."""
import csv
import json
import shutil
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
runs = here.parents[2] / 'scene_runs'
r6 = runs / 'volume_mesh_R6_20261215'
release = r6 / 'release'
r7 = runs / 'volume_mesh_R7_20261216'
log = runs / 'logistics_round4_20261214'
soft = runs / 'whole_soft_round5_20261214'

def rows(path):
    with path.open() as f:
        return list(map(json.loads, f))

def index(path):
    data = rows(path)
    result = {r['id']: r for r in data}
    assert len(data) == len(result)
    return result

def load(path):
    return json.loads(path.read_text())

def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

catalog = index(release / 'delivery.jsonl')
accepted = index(release / 'volume_index.jsonl')
review = index(release / 'review.jsonl')
motion = {k for k, r in catalog.items() if r['route'] == 'defer_motion'}
waiting = {k for k, r in catalog.items() if r['route'] == 'await_bound_obj'}
left = catalog.keys() - accepted.keys() - review.keys() - motion - waiting
assert list(map(len, (catalog, accepted, review, motion, waiting, left))) == [58849,11985,5255,13995,470,27144]
assert len(catalog) == sum(map(len, (accepted, review, motion, waiting, left)))
assert Counter(r['library'] for r in catalog.values()) == {'home':37783, 'logistics':21066}
assert Counter(r['library'] for r in accepted.values() if not r['deformable']) == {'home':9411,'logistics':2092}
home = index(runs / 'full_library_mass_20261211/assets.jsonl')
logistics = index(log / 'all_assets.jsonl')
assert home.keys() | logistics.keys() == catalog.keys()
old = index(runs / 'logistics_round3_20261213/all_assets.jsonl')
assert len(old) == 12579 and logistics.keys() - old.keys() == index(log/'assets.jsonl').keys()
assert len(logistics) - len(old) == 8487
assert sum(bool(r['质量_kg']) for r in table(log/'物流物性合并表.csv')) == 9056
assert len(table(log/'物流摩擦合并表.csv')) == 1942
assert sum(bool(r['静摩擦'] and r['动摩擦']) for r in table(runs/'friction_round3_20261213/全库摩擦赋予.csv')) == 18759
samples = load(log/'spot_checks.json')['tests']
assert len(samples)==13 and all(r['passed'] for r in samples)
pallet = next(r for r in samples if r['id']=='prompt_palletized-consumables_922')
assert [round(pallet[test][key],2) for test,key in [('below','travel_mm'),('above','travel_mm'),('tow','mean_tow_N')]] == [1.30,295.75,58.83]
assert accepted[pallet['id']]['source_sha256']==pallet['sha256']
before = {r['id'] for r in load(runs/'whole_soft_round4_20261213/home_meshes.json')}
after = {r['id'] for r in load(soft/'home_meshes.json')}
assert len(before) == 278 and before < after and len(after) == 482
assert after == {k for k,r in accepted.items() if r['deformable']}
checked = table(soft/'逐件处理.csv')
assert len(checked)==364 and {r['资产编号'] for r in checked if r['处理']=='通过'} == after - before
assert Counter(r['分组'] for r in checked if r['处理']=='通过') == {'完整外表面':160,'薄壳重建':35,'局部修复':9}
tests = load(soft/'spot.json')
assert len(tests)==19 and all(t['passed'] for t in tests)
batches = ['volume_mesh_20261214','volume_mesh_R2_20261214','volume_mesh_R3_20261214','volume_mesh_R4_20261214','volume_mesh_R5_20261215/release','volume_mesh_R6_20261215/release']
prev = after
for name, delta in zip(batches,[64,604,1191,1246,4301,4097]):
    current = index(runs/name/'volume_index.jsonl').keys()
    assert prev <= current and len(current-prev)==delta
    prev = current
assert Counter(r['结果'] for r in table(release/'本轮明细.csv'))=={'geometry_pass':4097,'held':2612,'review':3291}
assert len(index(r6/'candidates.jsonl')) == 7174
probes = index(release/'probes.jsonl')
assert len(probes) == 7176 and sum(r['container'] for r in probes.values()) == 1656
flags=[r for r in probes.values() if r['indices']]
assert len(flags)==799 and sum(r['id'] in review for r in flags)==467
queue=index(r7/'queue.jsonl')
later = load(r7 / 'later_categories.json')
screen = load(r7 / 'extra_screen.json')
reserve = set((r7 / 'reserve.ids').read_text().splitlines())
pool = queue.keys() | later.keys() | screen.keys() | reserve
assert [len(later), len(screen), len(reserve), len(pool)] == [4687, 680, 48, 15415]
assert pool <= left
assert queue.keys() <= left and Counter(r['library'] for r in queue.values())=={'home':7682,'logistics':2318}
assert len({r['kind'] for r in queue.values()})==195 and len(list((r7/'groups').glob('*.ids')))==79
assert len(index(r7/'work/000/checked.jsonl'))==48
for key, name in [('prompt_storage-auxiliary-containers_251','crate'),('prompt_balcony-and-garden_488','can'),('prompt_palletized-consumables_004','roll'),(pallet['id'],'pallet'),('prompt_palletized-consumables_016','film')]:
    rec=accepted[key]
    shutil.copyfile(r6/'views'/(rec['mesh_sha256']+'.webp'),here/'media'/(name+'.webp'))
    print(name,rec['cells'])
for key,name,decision in [('prompt_kitchen-appliances-and-utensils_241','toaster',motion),('prompt_pallet-types_476','edge',review)]:
    assert key in decision
    rec=index(release/'visual_screen.jsonl')[key]
    shutil.copyfile(r6/'views'/(rec['mesh_sha256']+'.webp'),here/'media'/(name+'.webp'))
for i,name in [(5,'sponge'),(56,'pillow'),(565,'block')]:
    assert next(r for r in checked if int(r['序号'])==i)['资产编号'] in after-before
    shutil.copyfile(soft/'models'/f'{i}.webp',here/'media'/(name+'.webp'))
print('Snapshot verified')
