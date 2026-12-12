"""Export only aggregate statistics, review cases and catalog examples for the site."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASIS = {'wood_family': '木–木同类参考', 'demo_default': '演示预设', 'pending': '待评估'}
SURFACES = {'wood': '木质承重面', 'hard_surface': '普通硬底', 'marble': '大理石板', 'cork': '软木砖'}
REVIEW = {'plant stand': '花架', 'odor absorber': '除味器', 'fire extinguisher': '灭火器',
          'kettlebell': '壶铃', 'clothes dryer': '干衣机', 'glucose meter': '血糖仪',
          'coffee grinder': '咖啡研磨器'}


def snapshot(run, ledger):
    catalog = json.loads((HERE/'examples.json').read_text())
    summary = json.loads((run/'summary.json').read_text())
    tests = json.loads((run/'spot_checks.json').read_text())['tests']
    assignments = run/'assets.jsonl'
    if not (hashlib.sha256(ledger.read_bytes()).hexdigest() == summary['mass_ledger_sha256'] == catalog['ledger_sha256']
            and hashlib.sha256(assignments.read_bytes()).hexdigest() == summary['assignment_sha256']):
        raise ValueError('Mismatched mass or friction dataset')
    with ledger.open() as f:
        hashes = {a['id']: a['geometry_sha256'] for a in map(json.loads, f)}
    wanted = {a['id'] for c in catalog['categories'] for a in c['examples']}
    by_category = defaultdict(Counter)
    counts, pending, presets = Counter(), Counter(), Counter()
    samples = {t['id']: t for t in tests}
    reviews, examples = [], {}
    with assignments.open() as f:
        for row in map(json.loads, f):
            key, status = row['id'], row['status']
            if hashes.pop(key) != row['geometry_sha256'] or row['calibrated'] or (row['counterface'], row['condition']) != ('wood', 'dry'):
                raise ValueError(key)
            group = by_category[row['category']]
            counts[status] += 1
            group[status] += 1
            if status == 'pending':
                pending[row['reason']] += 1
                label = '待评估 · ' + row['reason']
            else:
                pair = f"{row['mu_static']:.2f} / {row['mu_kinetic']:.2f}"
                presets[BASIS[status], SURFACES[row['surface']], pair] += 1
                label = pair + ' · ' + BASIS[status]
            if key in wanted:
                examples[key] = label
            if key in samples:
                t = samples.pop(key)
                if t['sha256'] != row['geometry_sha256'] or any(t[k] != row[k] for k in ('category', 'status', 'mu_static', 'mu_kinetic')):
                    raise ValueError(key)
                group['passed' if t['passed'] else 'review'] += 1
                if not t['passed']:
                    low = t['below']
                    if 'tilt' in low['issues']:
                        issue = '倾倒'
                    elif 'outside_bottom' in low['issues']:
                        issue = '承重位置超出预期底区'
                    elif 'low_slope_motion' in low['issues']:
                        issue = f"低坡位移 {low['travel_mm']:.2f} mm，超过 4 mm 限值"
                    else:
                        raise ValueError(key)
                    reviews.append([row['category'], REVIEW[row['type']] + ' ' + key.rsplit('_', 1)[1], issue])
    if (hashes or samples or len(wanted) != len(examples) or wanted.intersection(t['id'] for t in tests)
            or counts != summary['counts'] or pending != summary['pending']
            or sum(counts.values()) != summary['count'] or summary['count'] != catalog['total']
            or summary['estimates'] != summary['count'] - counts['pending']
            or len(tests) != summary['sample'] or len(tests) - len(reviews) != summary['sample_passed']):
        raise ValueError('Check coverage, sample totals and overlap with catalog examples')
    with (run/'分大类汇总.csv').open(encoding='utf-8-sig') as f:
        totals = {r['大类']: r for r in csv.DictReader(f)}
    for c in catalog['categories']:
        r, g = totals[c['title']], by_category[c['id']]
        if (c['total'] != int(r['资产数']) or g['passed'] + g['review'] != 2
                or [g[k] for k in ('wood_family', 'demo_default', 'pending', 'passed', 'review')]
                != [int(r[k]) for k in ('同类参考', '演示预设', '待评估', '抽检通过', '演示前复核')]):
            raise ValueError(c['title'])
    result = {k: summary[k] for k in ('count', 'estimates', 'counts', 'sample', 'sample_passed',
                                     'mass_ledger_sha256', 'assignment_sha256')}
    result.update(pending=dict(pending.most_common()), presets=[[*k, v] for k, v in presets.most_common()],
                  categories=by_category, reviews=reviews, examples=examples)
    return result


if __name__ == '__main__':
    data = snapshot(Path(sys.argv[1]), Path(sys.argv[2]))
    (HERE/'friction.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
