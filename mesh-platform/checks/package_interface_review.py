"""Package the built static site for offline use, with or without extraction."""
import base64
import json
import mimetypes
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
out = Path(sys.argv[1]) if len(sys.argv) > 1 else root.parents[1] / '网格/L1-L4接口汇报网页-20261215'
out.mkdir(parents=True, exist_ok=True)
docs = sorted(f for f in dist.rglob('*') if f.is_file())
archive = out / '网格汇报网站离线版-20261215.zip'
with ZipFile(archive, 'w', ZIP_DEFLATED) as z:
    for f in docs:
        z.write(f, f.relative_to(dist))
def encoded(f):
    return base64.b64encode(f.read_bytes()).decode('ascii')
def mime(f):
    kind = mimetypes.guess_type(str(f))[0] or 'application/octet-stream'
    return kind + (';charset=utf-8' if kind.startswith('text/') else '')
def asset(f):
    return 'data:' + mime(f) + ';base64,' + encoded(f)
html = (dist / 'index.html').read_text()
html = re.sub(r'assets/favicon.svg\?v=\w+', lambda m: asset(dist/'assets/favicon.svg'), html)
html = re.sub(r'<link rel="stylesheet" href="([^"?]+)[^"]*">', lambda m: '<style>' + (dist/m[1]).read_text() + '</style>', html)
scripts = []
def inline(m):
    js = (dist / m[1]).read_text()
    js = re.sub(r'assets/reports/[^"?]+?\.svg(?:\?v=\w+)?', lambda x: asset(dist / x[0].split('?')[0]), js)
    scripts.append('<script>' + js.replace('</script', '<\\/script') + '</script>')
    return ''
html = re.sub(r'<script src="([^"?]+)[^"]*" defer></script>', inline, html)
files = {str(f.relative_to(dist)): [mime(f), encoded(f)] for f in docs if 'downloads' in f.relative_to(dist).parts}
# Create object URLs only for linked attachments. Reuse them across page changes.
loader = r"""<script>
(() => {
 const files = FILES;
 const urls = new Map();
 function mapFile(a) {
   const original = a.getAttribute('href');
   if (!original || !original.startsWith('downloads/')) return;
   const name = decodeURIComponent(original.split(/[?#]/)[0]);
   if(!files[name]) return;
   if(!urls.has(name)){
     const [type,b64] = files[name];
     const bytes = Uint8Array.from(atob(b64), ch => ch.charCodeAt(0));
     urls.set(name,URL.createObjectURL(new Blob([bytes],{type})));
   }
   if(a.hasAttribute('download') && !a.download) a.download = name.split('/').pop();
   a.href = urls.get(name) + (original.includes('#') ? original.slice(original.indexOf('#')) : '');
 }
 const scan = node => {
   if (node.nodeType !== 1) return;
   if(node.matches('a[href]')) mapFile(node);
   node.querySelectorAll('a[href^="downloads/"]').forEach(mapFile);
 };
 scan(document.body);
 new MutationObserver(changes => {
    for(const change of changes) change.addedNodes.forEach(scan);
 }).observe(document.body, {childList:true,subtree:true});
})();
</script>""".replace('FILES', json.dumps(files, separators=(',',':')))
standalone = out / 'L1-L4接口汇报-20261215.html'
standalone.write_text(html.replace('</body>', '\n'.join([loader, *scripts, '</body>'])))
for path in (standalone, archive):
    print(path, path.stat().st_size)
