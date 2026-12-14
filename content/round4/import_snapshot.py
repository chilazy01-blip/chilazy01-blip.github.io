"""Validate the published snapshot against local results, without exporting source models."""
import csv,hashlib,json,statistics
from pathlib import Path
from collections import Counter
here=Path(__file__).resolve().parent
base=here.parents[2]/'scene_runs'
evidence={}
def path(name):
 p=base/name
 evidence[p.parent.name+'/'+p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
 return p
def table(name):
 with path(name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def data(name):return json.loads(path(name).read_text())
L='logistics_round3_20261213/'
F='friction_round3_20261213/'
S='whole_soft_round4_20261213/'
h=table('shared_mesh_audit_20261212/分大类汇总.csv')
assert [sum(int(r[k]) for r in h) for k in ('原GLB','主OBJ','主文件达标','缺主文件','主文件超目标')]==[37783,37189,36942,594,247]
a=data(F+'summary.json')
assert hashlib.sha256(path('full_library_mass_20261211/assets.jsonl').read_bytes()).hexdigest()==a['mass_ledger_sha256']
assert a['estimates']==18759 and a['counts']['wood_family']==853
assert len({x['资产编号'] for x in table(F+'全库摩擦赋予.csv') if x['静摩擦']})==18759
old=json.loads((here.parent/'library-physics/friction.json').read_text())
assert old['estimates']==17385 and old['count']==a['count']
samples=table(F+'历次核验明细.csv')
assert len({x['资产编号'] for x in samples})==98
assert [(len(rows),sum(x['结论']=='三项通过' for x in rows)) for rows in [[x for x in samples if x['批次'].startswith(n)] for n in ('首轮','第二轮','第三轮按类','第三轮定向')]]==[(42,35),(26,23),(20,19),(10,2)]
purifiers=table(F+'净水器复核.csv')
assert len(purifiers)==12 and sum(x['三项仿真']=='通过' for x in purifiers)==2
inventory=data(L+'inventory.json')
log=table(L+'物流物性合并表.csv');fr=table(L+'物流摩擦合并表.csv')
assert len({r['编号'] for r in log})==inventory['present']==12579 and inventory['plan']==22556
assert sum(r['计算状态']=='工况估值' for r in log)==5356
assert sum(r['工况']=='固定场景候选' for r in log)==6821 and sum(r['工况']=='待辨识' for r in log)==402
assert len(fr)==916 and Counter(r['低速干木面抽检'] for r in fr)=={'未抽检':905,'三项通过':11}
soft=data(S+'SUMMARY.json')
assert len({x['id'] for x in data(S+'home_meshes.json')})==soft['total']==278
assert sum(x['accepted'] for x in data(S+'local_checks.json'))==129
assert sum(x['passed'] for x in data(S+'spot.json'))==18
assert {k:int(v) for k,v in table('whole_soft_review_20261213/分类汇总.csv')[-1].items() if k in ['总数','可试制','边界待处理','暂缓','排除']}=={'总数':617,'可试制':129,'边界待处理':364,'暂缓':93,'排除':31}
b=table('restitution_round2_20261213/分件汇总.csv')
passed=Counter(x['资产编号'] for x in b if x['资产编号']!='cube' and x['局部子步七相位通过']=='True')
assert len(b)==66 and sum(v==2 for v in passed.values())==31
runs=table('damping_pilot_20261213/阻尼试算.csv')
energy=[round(100*statistics.median(float(x['三周期剩余机械能占比']) for x in runs if int(float(x['刚度比例阻尼系数_微秒']))==beta),1) for beta in (0,85,170,340)]
assert energy==[100,45.8,25.4,8] and data('damping_pilot_20261213/ACCEPTANCE.json')['runs']==152
snapshot=dict(date='2026-12-13',home=dict(items=37783,mass=37783,main_obj=37189,within_face_target=36942,friction=18759,prior_friction=17385,spot=88,passed=77),logistics=dict(time=inventory['end'],items=12579,planned=22556,mass=5356,friction=916,spot=11,passed=11),whole_soft=soft,release_energy_percent=energy,drop=dict(sample=32,passed=31),sha256=evidence)
(here/'media'/'summary.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+'\n')
# Keep the earlier report frozen while the shared catalog follows the latest checks.
from collections import defaultdict
counts=defaultdict(Counter)
checked={x['资产编号']:x for x in samples if x['批次'].endswith('按类抽检')}
assert len(checked)==88 and set(old['examples']).isdisjoint(x['资产编号'] for x in samples)
seen=set()
with path(F+'assets.jsonl').open() as stream:
 for x in map(json.loads,stream):
  key=x['id']
  assert key not in seen
  seen.add(key)
  tally=counts[x['category']]
  tally['total']+=1
  tally['pending']+=int(x['status']=='pending')
  if key in checked:
   tally['tested']+=1
   tally['passed']+=int(checked[key]['结论']=='三项通过')
  if key in old['examples']:
   label='待评估 · '+x['reason'] if x['status']=='pending' else '%.2f / %.2f · '%(x['mu_static'],x['mu_kinetic'])+{'wood_family':'木–木同类参考','demo_default':'演示预设'}[x['status']]
   assert label==old['examples'][key]
assert len(seen)==37783 and set(old['examples'])<=seen and len(counts)==21
assert sum(g['total']-g['pending'] for g in counts.values())==18759
assert sum(g['passed'] for g in counts.values())==77
(here/'categories.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2)+'\n')
