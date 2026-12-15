#!/usr/bin/env python3
"""Build the self-contained mesh-platform progress site."""
from pathlib import Path
import json
import shutil
import hashlib
import argparse
import re
import zipfile

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[1]
OUT = ROOT / 'dist'
DATA = json.loads((ROOT / 'content/report.json').read_text())
SOURCE_INDEX = WORKSPACE / '网格/开源网格项目架构对照-来源索引-20261128.json'
REVIEW = WORKSPACE / '网格/开源网格项目架构对照-20261128.md'

def build():
    for name in ('assets', 'downloads'):
        (OUT / name).mkdir(parents=True, exist_ok=True)
    # Keep dated research in one portable source archive; restore web downloads.
    bundle = ROOT / 'content/foundation-assets/layer-research-20261206.zip'
    if bundle.exists():
        target = ROOT / 'content/foundation-assets/research-20261206'
        with zipfile.ZipFile(bundle) as archive:
            for entry in archive.infolist():
                parts = Path(entry.filename).parts[1:]
                if not parts or '..' in parts:
                    continue
                relative = Path(*parts)
                allowed = (len(parts) == 1 and relative.suffix in ('.md', '.pdf', '.html', '.csv')) or (len(parts) == 1 and relative.name in ('source-index.json', '文件校验.json', 'verification.json')) or (parts[0] == 'figures' and relative.suffix == '.svg')
                if not allowed or entry.is_dir():
                    continue
                destination = target / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(archive.read(entry))
    sources_path = ROOT / 'content/source-index.json'
    review_path = ROOT / 'content/architecture-review.md'
    if not sources_path.exists():
        shutil.copyfile(SOURCE_INDEX, sources_path)
    if not review_path.exists():
        content = REVIEW.read_text()
        content = content.replace('(AI原生网格生成架构.md)', '(../index.html#plan)')
        content = content.replace('(AI原生网格平台-执行计划.md)', '(../index.html#plan)')
        content = content.replace('(开源网格项目架构对照-来源索引-20261128.json)', '(source-index.json)')
        review_path.write_text(content)
    sources = json.loads(sources_path.read_text())
    assert len(sources['files']) == 53
    data = dict(DATA)
    data['sources'] = sources
    briefing = json.loads((ROOT / 'content/briefing.json').read_text())
    briefing['predicateEvidence'] = json.loads((ROOT / 'content/predicate-evidence.json').read_text())
    briefing['guideVersion'] = hashlib.sha256((ROOT / 'content/briefing-guide.md').read_bytes()).hexdigest()[:12]
    data['briefing'] = briefing
    data['reportIndex'] = [{
        'id': DATA['site']['reportId'], 'date': DATA['site']['reportDate'],
        'title': DATA['site']['reportTitle'], 'kind': 'architecture',
        'summary': '对照五个开源项目的模块、数据、执行与验收机制，明确九层平台构想的实现边界。'
    }]
    data['reportMap'] = {DATA['site']['reportId']: {'kind': 'architecture', 'title': DATA['site']['reportTitle'], 'date': DATA['site']['reportDate']}}
    data['reportIndex'].append({key: briefing[key] for key in ('id', 'date', 'title', 'kind', 'summary')})
    data['reportMap'][briefing['id']] = briefing
    data['briefings'] = {briefing['id']: briefing}
    for path in sorted((ROOT / 'content/briefings').glob('*.json')):
        report = json.loads(path.read_text())
        assert report['kind'] == 'briefing' and report['slides']
        assert report['id'] not in data['reportMap'], 'Report IDs must be unique'
        guide = ROOT / 'content/foundation-assets' / Path(report['guideURL']).name
        assert guide.is_file(), guide
        report['guideVersion'] = hashlib.sha256(guide.read_bytes()).hexdigest()[:12]
        for item in report.get('downloads', []):
            asset = ROOT / 'content/foundation-assets' / Path(item['url']).relative_to('downloads')
            assert asset.is_file(), asset
            item['url'] += '?v=' + hashlib.sha256(asset.read_bytes()).hexdigest()[:12]
        if report.get('catalogFile'):
            report['catalog'] = json.loads((ROOT / 'content/foundation-assets' / report['catalogFile']).read_text())
            catalog = report['catalog']
            assert len({d['id'] for d in catalog['data']}) == len(catalog['data'])
            assert len({a['id'] for a in catalog['interfaces']}) == len(catalog['interfaces'])
            assert all(set(a['data_ids']) <= {d['id'] for d in catalog['data']} for a in catalog['interfaces'])
        for slide in report['slides']:
            if slide.get('diagramAsset'):
                diagram = ROOT / 'src' / slide['diagramAsset']
                assert diagram.is_file(), diagram
                slide['diagramSVG'] = diagram.read_text()
        data['briefings'][report['id']] = report
        data['reportMap'][report['id']] = report
        data['reportIndex'].append({**{key: report[key] for key in ('id', 'date', 'title', 'kind', 'summary')}, 'shortTitle': report.get('shortTitle', '')})
    for path in sorted((ROOT / 'content/updates').glob('*.json')):
        report = json.loads(path.read_text())
        for key in ('id', 'date', 'title', 'summary', 'updates'):
            assert key in report, (path, key)
        assert report['id'] not in data['reportMap'], 'Report IDs must be unique'
        assert report.get('kind', 'progress') == 'progress'
        report['kind'] = 'progress'
        data['reportIndex'].append({key: report[key] for key in ('id', 'date', 'title', 'summary', 'kind')})
        data['reportMap'][report['id']] = report
    data['reportIndex'].sort(key=lambda r: r['date'], reverse=True)
    (OUT / 'assets/data.js').write_text('window.MESH_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    for name in ('index.html',):
        shutil.copyfile(ROOT / 'src' / name, OUT / name)
    for name in ('style.css', 'app.js', 'briefing.js', 'briefing.css', 'foundation-v2.js', 'foundation-v2.css', 'workflow-report.js', 'workflow-report.css', 'readable-report.js', 'readable-report.css', 'layer-report.js', 'layer-report.css', 'interface-review.css', 'interface-review.js', 'favicon.svg'):
        shutil.copyfile(ROOT / 'src' / name, OUT / 'assets' / name)
    if (ROOT / 'src/report-assets').is_dir():
        shutil.copytree(ROOT / 'src/report-assets', OUT / 'assets/reports', dirs_exist_ok=True)
    if (ROOT / 'content/foundation-assets').is_dir():
        shutil.copytree(ROOT / 'content/foundation-assets', OUT / 'downloads', dirs_exist_ok=True)
    # Changed files get new URLs even when a browser retains older asset responses.
    def version_asset(match):
        path = match.group('path')
        version = hashlib.sha256((OUT / path).read_bytes()).hexdigest()[:12]
        return match.group('prefix') + path + '?v=' + version + '"'
    index = (OUT / 'index.html').read_text()
    index = re.sub(r'(?P<prefix>(?:href|src)=")(?P<path>assets/[^"?]+)"', version_asset, index)
    (OUT / 'index.html').write_text(index)
    shutil.copyfile(sources_path, OUT / 'downloads/source-index.json')
    shutil.copyfile(review_path, OUT / 'downloads/architecture-review.md')
    shutil.copyfile(ROOT / 'content/briefing-guide.md', OUT / 'downloads/briefing-guide-20261201.md')
    shutil.copyfile(ROOT / 'content/research-scope.md', OUT / 'downloads/research-scope-20261201.md')
    shutil.copyfile(ROOT / 'content/predicate-evidence.json', OUT / 'downloads/predicate-evidence-20261201.json')
    shutil.copyfile(ROOT / 'checks/research/predicate_counterexample.py', OUT / 'downloads/predicate-counterexample.py')
    (OUT / 'downloads/briefing-sources-20261201.json').write_text(json.dumps(briefing['sources'], ensure_ascii=False, indent=2) + '\n')
    (OUT / '.nojekyll').write_text('')
    files = [{'path': str(p.relative_to(OUT)), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(OUT.rglob('*')) if p.is_file() and p.name != 'manifest.json']
    (OUT / 'manifest.json').write_text(json.dumps({'site': DATA['site'], 'reports': data['reportIndex'], 'files': files}, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'output': str(OUT), 'reports': len(data['reportIndex']), 'projects': len(DATA['projects']), 'source_files': len(sources['files']), 'bytes': sum(x['bytes'] for x in files)}, ensure_ascii=False))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Build the mesh-platform progress website')
    parser.add_argument('--publish-directory', type=Path, help='Copy the built static site into a publication directory')
    args = parser.parse_args()
    build()
    if args.publish_directory:
        target = args.publish_directory.resolve()
        if target == ROOT or target == OUT or ROOT.is_relative_to(target):
            raise ValueError('Publication directory must not contain the source project')
        shutil.copytree(OUT, target, dirs_exist_ok=True)
        print(json.dumps({'published_directory': str(target)}, ensure_ascii=False))
