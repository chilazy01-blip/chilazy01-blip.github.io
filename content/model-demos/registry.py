"""Register self-contained display pages and build the static model-demo catalog."""
import argparse
import hashlib
import html
import json
import os
import re
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRIES = HERE/'entries'
PUBLIC = HERE.parents[1]/'public/models'
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
RESIZE = """<script>
if (parent !== window) {
  const update = () => parent.postMessage({type:'model-demo-height',height:Math.ceil(document.body.getBoundingClientRect().height)},'*');
  new ResizeObserver(update).observe(document.body);
  addEventListener('load',update);
}
</script>"""


def identifier(value):
    if not isinstance(value,str) or not ID.fullmatch(value):
        raise ValueError('Use a lowercase model id such as bed-001')
    return value


def text_field(value):
    if not isinstance(value,str) or not value.strip():
        raise ValueError('Title and summary must contain text')
    return value.strip()


def dump(value):
    return json.dumps(value,ensure_ascii=False,indent=2)+'\n'


def save(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(data)
    os.chmod(tmp.name,0o644)
    os.replace(tmp.name,path)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def classification(entry):
    keys = ('category', 'category_label', 'asset_type')
    if not any(entry.get(k) for k in keys):
        return {}
    values = {k: text_field(entry.get(k)) for k in keys}
    if not re.fullmatch(r'family-asset-[0-9]+/[a-z0-9]+(?:-[a-z0-9]+)*', values['category']):
        raise ValueError('Use the original library family/category path')
    return values


def register(args):
    key = identifier(args.id)
    record = dict(id=key,title=text_field(args.title),summary=text_field(args.summary))
    descriptor = ENTRIES/key/'demo.json'
    previous = json.loads(descriptor.read_text()) if descriptor.exists() else {}
    record.update(classification(vars(args)) or classification(previous))
    assets = {'viewer':(Path(args.viewer),'html')}
    if args.video:
        assets['video'] = (Path(args.video),'mp4')
    if args.simulation_anchor:
        record['simulation_anchor'] = identifier(args.simulation_anchor)
    prepared = {}
    for kind,(path,ext) in assets.items():
        data = path.read_bytes()
        if kind=='viewer' and '</body>' not in data.decode('utf-8').lower():
            raise ValueError('Viewer must be a self-contained UTF-8 HTML document with a body')
        if kind=='video' and data[4:8]!=b'ftyp':
            raise ValueError('Expected an MP4 preview')
        filename = f'{kind}-{digest(data)[:16]}.{ext}'
        record[kind] = filename
        prepared[filename] = data
    folder = ENTRIES/key
    folder.mkdir(parents=True,exist_ok=True)
    for filename,data in prepared.items():
        save(folder/filename,data)
    # Publish the descriptor last. An existing registration stays readable until then.
    save(folder/'demo.json',dump(record).encode())
    print(f'Registered {key} at models/?model={key}')


def build():
    models=[]
    assets={}
    for descriptor in sorted(ENTRIES.glob('*/demo.json')):
        entry=json.loads(descriptor.read_text())
        key=identifier(entry['id'])
        if key!=descriptor.parent.name:
            raise ValueError(f'Mismatched folder and model id: {key}')
        model=dict(id=key,title=text_field(entry['title']),summary=text_field(entry['summary']))
        model.update(classification(entry))
        if entry.get('simulation_anchor'):
            model['simulation_anchor']=identifier(entry['simulation_anchor'])
        for kind,ext in [('viewer','html'),('video','mp4')]:
            if kind=='video' and kind not in entry:
                continue
            filename=entry[kind]
            if not re.fullmatch(rf'{kind}-[0-9a-f]{{16}}\.{ext}',filename):
                raise ValueError(f'Unexpected {kind} filename for {key}')
            data=(descriptor.parent/filename).read_bytes()
            if filename != f'{kind}-{digest(data)[:16]}.{ext}':
                raise ValueError(f'{key}: {kind} file differs from the registered content')
            if kind=='viewer':
                page=data.decode('utf-8')
                data=re.sub(r'</body>',lambda _:RESIZE+'</body>',page,count=1,flags=re.I).encode()
            artifact=f'{key}/{kind}-{digest(data)[:16]}.{ext}'
            assets[artifact]=data
            model[kind]=artifact
        models.append(model)
    if not models:
        raise ValueError('No registered models')
    labels = {}
    for m in models:
        if 'category' in m and labels.setdefault(m['category'],m['category_label']) != m['category_label']:
            raise ValueError(f"Inconsistent category label: {m['category']}")
    catalog=dict(schema_version=1,models=models)
    template=(HERE/'gallery.html').read_text()
    inline=json.dumps(catalog,ensure_ascii=False).replace('<','\\u003c')
    options=''.join(f'<option value="{m["id"]}">{html.escape(m["title"])}</option>' for m in models)
    assets.update({'index.html':template.replace('{{catalog}}',inline).replace('{{options}}',options).encode(),
                   'catalog.json':dump(catalog).encode()})
    PUBLIC.mkdir(parents=True,exist_ok=True)
    for name,data in assets.items():
        target=PUBLIC/name
        target.parent.mkdir(exist_ok=True)
        if not target.exists() or target.read_bytes()!=data:
            save(target,data)
    # This directory is generated exclusively from the registered entries.
    for target in sorted(PUBLIC.rglob('*'),reverse=True):
        if target.is_file() and target.relative_to(PUBLIC).as_posix() not in assets:
            target.unlink()
        elif target.is_dir() and not any(target.iterdir()):
            target.rmdir()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest='command',required=True)
    subs.add_parser('build')
    add=subs.add_parser('register')
    add.add_argument('--id',required=True)
    add.add_argument('--title',required=True)
    add.add_argument('--summary',required=True)
    add.add_argument('--category',help='Library path, for example family-asset-2/storage-and-entry')
    add.add_argument('--category-label',help='Display name for the library directory')
    add.add_argument('--asset-type',help='Object type within the category')
    add.add_argument('--viewer',required=True,help='Self-contained display HTML file')
    add.add_argument('--video',help='Optional MP4 preview')
    add.add_argument('--simulation-anchor',help='Optional viewer fragment that starts the simulation')
    args=parser.parse_args()
    if args.command=='build':
        build()
    else:
        register(args)
