#!/usr/bin/env python3
"""Check deployable files, content provenance and offline dependencies."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, parse_qs
import json
import hashlib
import re

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'dist'
data = json.loads((ROOT / 'content/report.json').read_text())
sources = json.loads((OUT / 'downloads/source-index.json').read_text())
manifest = json.loads((OUT / 'manifest.json').read_text())
errors = []
assert len(data['projects']) == 5
assert len(data['layers']) == 9
assert len(data['phases']) == 7
assert all(x['state'] == '计划中' for x in data['phases'])
assert len(sources['files']) == 53
briefing = json.loads((ROOT / 'content/briefing.json').read_text())
assert len(briefing['slides']) == 7
assert len(briefing['foundationResearch']['rows']) == 5
assert len(next(s for s in briefing['slides'] if s['id']=='smesh')['graph']['nodes']) == 8
assert sum(s['minutes'] for s in briefing['slides']) == 13
assert briefing['discussionMinutes'] == 2
assert len({s['id'] for s in briefing['slides']}) == 7
assert [s['id'] for s in briefing['slides'] if s['kind'] == 'reference'] == ['gmsh', 'smesh', 'prime']
reference_ids = {s['id'] for s in briefing['sources']}
assert [r['id'] for r in briefing['layerCorrespondence']['rows']] == ['L'+str(i) for i in range(1,10)]
assert set(briefing['layerCorrespondence']['refs']) <= reference_ids
for slide in briefing['slides']:
    assert slide['takeaway'] and slide['example'] and slide['implication'], slide['id']
    assert all(r in reference_ids for r in slide['refs']), slide['id']
    if slide['kind'] == 'reference':
        assert 2 <= len(slide['summary']) <= 3, slide['id']
    for node in slide.get('graph', {}).get('nodes', []):
        assert node['x'] >= 0 and node['x'] + node['w'] <= slide['graph'].get('width', 1000), node
        assert node['y'] >= 0 and node['y'] + 68 <= slide['graph']['height'], node
    if 'graph' in slide:
        g = slide['graph']
        ids = {n['id'] for n in g['nodes']}
        assert len(g['reading']) == 3 and g['guide'], slide['id']
        assert all(edge['label'] for edge in g['edges']), slide['id']
        for reading in g['reading']:
            assert reading['text'] and set(reading['nodes']) <= ids, slide['id']
            assert all(0 <= e < len(g['edges']) for e in reading['edges']), slide['id']
guide = (OUT / 'downloads/briefing-guide-20261201.md').read_text()
assert guide == (ROOT / 'content/briefing-guide.md').read_text()
assert guide.count('```') % 2 == 0
assert (OUT / 'downloads/research-scope-20261201.md').read_bytes() == (ROOT / 'content/research-scope.md').read_bytes()
assert '王沈杰' in guide and '13 分钟' in guide
proof = json.loads((OUT / 'downloads/predicate-evidence-20261201.json').read_text())
assert proof == json.loads((ROOT / 'content/predicate-evidence.json').read_text())
assert len(proof['cases']) == 4 and proof['all_adaptive_signs_match_integer_oracle']
for case in proof['cases']:
    a,b,c = case['points']
    exact = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    assert exact == case['exact_integer_determinant']
    assert (exact>0)-(exact<0) == case['adaptive_sign']
assert proof['cases'][0]['c_fast_determinant'] == 0
assert proof['cases'][0]['exact_integer_determinant'] == proof['cases'][0]['c_adaptive_determinant'] == 1
assert (OUT / 'downloads/predicate-counterexample.py').read_bytes() == (ROOT / 'checks/research/predicate_counterexample.py').read_bytes()
assert len(manifest['reports']) == 4
current = json.loads((ROOT / 'content/briefings/2026-12-04.json').read_text())
assert current['id'] in [r['id'] for r in manifest['reports']]
assert manifest['reports'][0]['id'] == '2026-12-08'
assert [s['id'] for s in current['slides']] == ['overview', 'cgal', 'geogram', 'occt', 'smlib', 'integration', 'l3-scope', 'data-delivery', 'data-geometry-mesh', 'data-octree', 'interface-summary', 'interfaces', 'validation']
current_refs = {s['id'] for s in current['sources']}
assert len(current_refs) == len(current['sources']) == 68
assert all(set(s['refs']) <= current_refs for s in current['slides'])
assert all(s['notes'] and s['evidenceNote'] and s['implication'] for s in current['slides'])
assert [len(s['rows']) for s in current['slides'] if 'rows' in s] == [4, 4]
for slide in current['slides'][1:5]:
    assert [r[0] for r in slide['meanings']] == ['词语说明', '怎样访问' if slide['id']=='cgal' else '怎样操作', '用于我们哪里']
    assert not re.search(r'\bD\d\d\b', slide['implication']), 'Primary delivery must use readable names'
example = next(s for s in current['slides'] if s['id']=='interfaces')['apiExample']
assert [r[0] for r in example['steps']] == ['输入','后端调用','输出','谁来使用']
assert example['id']=='L3-09' and 'project_on_face' in example['call']
catalog = json.loads((ROOT / 'content/foundation-assets' / current['catalogFile']).read_text())
summary = next(s for s in current['slides'] if s['id']=='interface-summary')['apiSummary']
assert [r['group'] for r in summary] == ['L1','L2','L3','L4','OCT']
assert all(r['count']==sum(a['group']==r['group'] for a in catalog['interfaces']) for r in summary)
assert sum(r['count'] for r in summary)==58
assert all(r['detail'] for r in summary)
assert len(catalog['data']) == 27 and len(catalog['interfaces']) == 58 and len(catalog['options']) == 16
assert len({a['id'] for a in catalog['interfaces']}) == 58
assert len({a['name'] for a in catalog['interfaces']}) == 58
assert all(set(a['data_ids']) <= {d['id'] for d in catalog['data']} for a in catalog['interfaces'])
for s in current['sources']:
    assert set(s) == {'id', 'title', 'url'}, 'Only public citation metadata is distributed'
    url = urlsplit(s['url'])
    if not url.scheme:
        assert (OUT / unquote(url.path)).is_file(), s
for d in current['downloads']:
    assert (OUT / d['url']).is_file(), d
runtime_text = (OUT / 'assets/data.js').read_text()
runtime = json.loads(runtime_text.removeprefix('window.MESH_DATA = ').strip().removesuffix(';'))
for d in runtime['briefings'][current['id']]['downloads']:
    url = urlsplit(d['url'])
    assert parse_qs(url.query).get('v') == [hashlib.sha256((OUT / url.path).read_bytes()).hexdigest()[:12]], 'Downloads need content versions'
assert (OUT / 'downloads/foundation-guide-20261204.md').read_bytes() == (ROOT / 'content/foundation-assets/foundation-guide-20261204.md').read_bytes()
assert (OUT / 'downloads/foundation-catalog-20261204.json').read_bytes() == (ROOT / 'content/foundation-assets/foundation-catalog-20261204.json').read_bytes()
assert (OUT / 'downloads/foundation-guide-v2-20261204.md').read_bytes() == (ROOT / 'content/foundation-assets/foundation-guide-v2-20261204.md').read_bytes()
source_files = {(x['key'], x['path']): x for x in sources['files']}
workflow = json.loads((ROOT / 'content/briefings/2026-12-08.json').read_text())
workflow_catalog = json.loads((ROOT / 'content/foundation-assets' / workflow['catalogFile']).read_text())
assert workflow['edition'] == 'two-figures-one-table-v5'
assert [s['id'] for s in workflow['slides']] == ['l1','l2','l3','l4']
assert len(workflow_catalog['interfaces']) == 56 and len(workflow_catalog['data']) == 30
assert len(workflow_catalog['native']) == 98
assert not any(a['group'] == 'OCT' for a in workflow_catalog['interfaces'])
assert '八叉树' not in json.dumps(workflow['slides'], ensure_ascii=False)
known_apis = {a['name'] for a in workflow_catalog['interfaces']}
known_data = {d['id'] for d in workflow_catalog['data']}
used_apis,used_data,rows = set(),set(),[]
for slide in workflow['slides']:
    assert len(slide['figures']) == 2 and slide['deliveries']
    assert slide['notes'] and slide['takeaway'] and slide['intro']
    for fig in slide['figures']:
        local = OUT / urlsplit(fig['asset']).path
        assert local.is_file() and hashlib.sha256(local.read_bytes()).hexdigest() == fig['sha256']
        assert len(fig['reading']) >= 2
        if fig['reused']:
            assert local.read_bytes() == (OUT / 'downloads/research-20261206/figures' / fig['name']).read_bytes()
    for row in slide['deliveries']:
        rows.append(row['id'])
        assert row['name'] and row['value'] and row['points']
        assert len({p['id'] for p in row['points']}) == len(row['points'])
        for point in row['points']:
            assert len(point['text']) >= 30 and point['apis'] and point['data_ids']
            assert set(point['apis']) <= known_apis and set(point['data_ids']) <= known_data
            used_apis.update(point['apis']);used_data.update(point['data_ids'])
assert len(rows) == len(set(rows)) == 30
assert used_apis == known_apis and used_data == known_data
assert len(workflow['audit']['requirements']) == 8
assert workflow['audit']['runtime_integration_completed'] is False
assert all(set(r['rows']) <= set(rows) for r in workflow['audit']['requirements'])
assert sum(f['reused'] for s in workflow['slides'] for f in s['figures']) == 7
assert all(set(a['reader']) == {'purpose','input','output'} for a in workflow_catalog['interfaces'])
assert all(set(d['reader']) == {'description','usage'} for d in workflow_catalog['data'])
for category in ('data', 'interfaces', 'native'):
    assert all(record['flow_steps'] for record in workflow_catalog[category])
for p in data['projects']:
    ids = [n[0] for n in p['graph']['nodes']]
    assert len(ids) == len(set(ids)), p['id']
    assert all(e[0] in ids and e[1] in ids for e in p['graph']['edges']), p['id']
    for _, key, path, line in p['evidence']:
        assert (key, path) in source_files, (p['id'], path)
        assert line >= 1
for record in manifest['files']:
    path = OUT / record['path']
    assert path.is_file(), path
    assert hashlib.sha256(path.read_bytes()).hexdigest() == record['sha256'], path
class Scan(HTMLParser):
    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        for name in ('href', 'src'):
            if name not in attr:
                continue
            url = urlsplit(attr[name])
            if not url.scheme and url.path:
                assert (OUT / unquote(url.path)).is_file(), attr[name]
            if tag in ('script', 'link') and name in ('src', 'href'):
                assert not url.scheme, 'Site assets must work offline'
                if url.path.startswith('assets/'):
                    expected = hashlib.sha256((OUT / unquote(url.path)).read_bytes()).hexdigest()[:12]
                    assert parse_qs(url.query).get('v') == [expected], 'Asset URL must change with its content'
Scan().feed((OUT / 'index.html').read_text())
for p in OUT.rglob('*'):
    if p.suffix in ('.html', '.css', '.js', '.json', '.md', '.py'):
        text = p.read_text()
        for secret in ('/data1/', '/data/wsj/', '/home/wsj/', '/tmp/', 'file://'):
            assert secret not in text, (p.name, secret)
        assert not re.search(r'gh[pousr]_[A-Za-z0-9_]{20,}', text), p.name
assert '## 7 与九层架构的对应' in (OUT / 'downloads/architecture-review.md').read_text()
result = {'passed': True, 'projects': 5, 'layers': 9, 'source_files': 53, 'public_files': sum(1 for p in OUT.rglob('*') if p.is_file()), 'checks': ['asset hashes', 'relative assets', 'offline dependencies', 'source citations', 'graph references', 'plan statuses', 'public path hygiene']}
(ROOT / 'checks/static-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False))
